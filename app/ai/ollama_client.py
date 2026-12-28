"""Small Ollama HTTP client. It is deliberately free of Qt dependencies."""

from http.client import HTTPException
import json
import logging
from time import monotonic
from collections.abc import Callable, Iterator
from typing import Any
from urllib.error import HTTPError
from urllib import request

from .models import Suggestion
from .prompts import DEFAULT_AI_ROLE, DEFAULT_COMPLETION_TEMPLATE, completion_prompt, spellcheck_prompt
from .validation import parse_suggestions
from .context_budget import ContextBudget, ContextBudgetError, MAX_CONTEXT_TOKENS
from .embeddings import (EmbeddingError, EmbeddingIdentity, MAX_EMBEDDING_BATCH,
                         MAX_EMBEDDING_INPUT_BYTES, MAX_EMBEDDING_BATCH_BYTES, normalized_vector)

logger = logging.getLogger("utexteditor.ai")
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
MAX_ERROR_BODY_BYTES = 64 * 1024
READ_CHUNK_BYTES = 64 * 1024


class OllamaError(RuntimeError):
    pass


class _ResponseProtocolError(ValueError):
    """Fixed, non-sensitive descriptions of invalid provider responses."""


class _RejectRedirects(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open_ollama_request(req: request.Request, *, timeout: float):
    """Send directly to the reviewed endpoint; do not inherit proxy settings or redirects."""
    return request.build_opener(request.ProxyHandler({}), _RejectRedirects()).open(req, timeout=timeout)


def _bounded_chunks(response, deadline: float, limit: int) -> Iterator[bytes]:
    """Enforce a body budget between reads; the socket still owns an in-flight read."""
    remaining = limit
    while True:
        if monotonic() >= deadline:
            raise TimeoutError("Ollama response exceeded the configured time limit.")
        chunk = response.read1(min(READ_CHUNK_BYTES, remaining + 1))
        if monotonic() >= deadline:
            raise TimeoutError("Ollama response exceeded the configured time limit.")
        if not chunk:
            return
        remaining -= len(chunk)
        if remaining < 0:
            raise _ResponseProtocolError("Ollama response exceeded its size limit.")
        yield chunk


def _ndjson_frames(chunks: Iterator[bytes]) -> Iterator[bytes]:
    pending = bytearray()
    for chunk in chunks:
        offset = 0
        while (end := chunk.find(b"\n", offset)) >= 0:
            pending.extend(chunk[offset:end])
            yield bytes(pending)
            pending.clear()
            offset = end + 1
        pending.extend(chunk[offset:])
    if pending:
        yield bytes(pending)


class OllamaClient:
    def __init__(
        self,
        host: str = "http://localhost:11434",
        model: str = "gemma4:12b",
        timeout: float = 30.0,
        interaction_observer: Callable[[str, str, dict[str, Any]], None] | None = None,
        *,
        context_length: int = 0,
    ) -> None:
        if type(context_length) is not int or not 0 <= context_length <= MAX_CONTEXT_TOKENS:
            raise ValueError(f"Context length must be 0 (server default) or up to {MAX_CONTEXT_TOKENS} tokens.")
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.interaction_observer = interaction_observer
        self.context_length = context_length

    def _observe(self, event: str, path: str, details: dict[str, Any]) -> None:
        if self.interaction_observer is None:
            return
        try:
            self.interaction_observer(event, path, details)
        except RuntimeError as exc:
            message = str(exc)
            if "Signal source has been deleted" in message:
                return
            raise

    def _post(
        self,
        path: str,
        payload: dict,
        *,
        observe: bool = True,
        timeout: float | None = None,
    ) -> dict:
        if observe:
            self._observe("Request", path, payload)
        body = json.dumps(payload).encode("utf-8")
        req = request.Request(f"{self.host}{path}", data=body, headers={"Content-Type": "application/json"})
        start = monotonic()
        timeout = self.timeout if timeout is None else timeout
        deadline = start + timeout
        try:
            with _open_ollama_request(req, timeout=timeout) as response:
                raw = b"".join(_bounded_chunks(response, deadline, MAX_RESPONSE_BYTES))
                result = json.loads(raw.decode("utf-8"))
        except HTTPError as exc:
            message = self._http_error_message(exc, path, payload, deadline)
            duration = monotonic() - start
            if observe:
                self._observe("Error", path, {"message": message, "duration": duration})
            logger.error("Ollama request failed %s %s (%.3fs): HTTP %s", path, self.model, duration, exc.code)
            raise OllamaError(message) from exc
        except (OSError, HTTPException, ValueError, RecursionError) as exc:
            duration = monotonic() - start
            message = self._transport_error_message(exc)
            if observe:
                self._observe("Error", path, {"message": message, "duration": duration})
            logger.error("Ollama request failed %s %s (%.3fs): %s", path, self.model, duration, message)
            raise OllamaError(message) from exc
        duration = monotonic() - start
        if not isinstance(result, dict):
            if observe:
                self._observe("Error", path, {"message": "Ollama returned an invalid response", "duration": duration})
            logger.error("Ollama returned invalid response for %s %s (%.3fs)", path, self.model, duration)
            raise OllamaError("Ollama returned an invalid response")
        if observe:
            self._observe("Response", path, result)
        logger.info("Ollama %s %s completed in %.3fs", path, self.model, duration)
        return result

    @staticmethod
    def _transport_error_message(error: Exception) -> str:
        if isinstance(error, TimeoutError):
            return "Ollama exceeded the configured time limit."
        if isinstance(error, _ResponseProtocolError):
            return str(error)
        if isinstance(error, (OSError, HTTPException)):
            return "Could not read the Ollama response. Check the connection and endpoint."
        return "Ollama returned an invalid response."

    def _http_error_message(self, error: HTTPError, path: str, payload: dict, deadline: float) -> str:
        """Classify failures without echoing a body that may contain manuscript text."""
        with error:
            if 300 <= error.code < 400:
                return "Ollama returned a redirect. Configure the final Ollama URL directly."
            try:
                body = b"".join(_bounded_chunks(error, deadline, MAX_ERROR_BODY_BYTES)).decode("utf-8", errors="replace").lower()
            except (OSError, HTTPException, ValueError):
                body = ""
        if "model" in body and "not found" in body:
            return (f"Ollama model '{self.model}' was not found. Pull it with `ollama pull {self.model}` "
                    "or choose another model in AI Settings.")
        if error.code in {400, 413, 422} and payload.get("options", {}).get("num_ctx"):
            return ("Ollama rejected the explicitly configured context request. "
                    "Check server/model support for num_ctx and available memory; "
                    "the request was not retried with a smaller window.")
        if error.code in {400, 413} and payload.get("truncate") is False and "context" in body:
            return ("The complete request exceeds or cannot use the model context window. "
                    "Increase Ollama's context length or reduce project reference material; "
                    "no context was intentionally omitted.")
        return f"Ollama returned HTTP {error.code} while contacting {path}."

    def _embedding_timeout(self, deadline: float) -> float:
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise EmbeddingError("Embedding request exceeded its time budget.")
        return min(self.timeout, remaining)

    def embedding_identity(self) -> EmbeddingIdentity:
        """Resolve a local model digest; do not pull models or trust mutable tags."""
        return self._embedding_identity(None)

    def embedding_identity_bounded(self, *, deadline: float) -> EmbeddingIdentity:
        """Resolve identity using one monotonic budget for both inventory and metadata."""
        return self._embedding_identity(deadline)

    def _embedding_identity(self, deadline: float | None) -> EmbeddingIdentity:
        try:
            req = request.Request(f"{self.host}/api/tags")
            timeout = self.timeout if deadline is None else self._embedding_timeout(deadline)
            request_deadline = monotonic() + timeout
            with _open_ollama_request(req, timeout=timeout) as response:
                data = json.loads(b"".join(_bounded_chunks(response, request_deadline, MAX_RESPONSE_BYTES)))
            models = data.get("models") if isinstance(data, dict) else None
            if not isinstance(models, list):
                raise EmbeddingError("Embedding model inventory is malformed.")
            name = self.model if ":" in self.model else self.model + ":latest"
            model = next((item for item in models if isinstance(item, dict)
                          and item.get("name") in {self.model, name}), None)
            if model is None:
                raise EmbeddingError("The selected embedding model is not installed; no download was attempted.")
            kwargs = {} if deadline is None else {"timeout": self._embedding_timeout(deadline)}
            metadata = self._post("/api/show", {"model": self.model}, **kwargs)
            if deadline is not None:
                self._embedding_timeout(deadline)
            capabilities = metadata.get("capabilities")
            if not isinstance(capabilities, list) or "embedding" not in capabilities:
                raise EmbeddingError("The selected model does not declare embedding support.")
            info = metadata.get("model_info", {})
            architecture = info.get("general.architecture")
            return EmbeddingIdentity(self.host, model["name"], model.get("digest"),
                                     info.get(f"{architecture}.embedding_length"))
        except HTTPError as exc:
            exc.close()
            raise EmbeddingError("Could not verify embedding model identity.") from exc
        except (OSError, HTTPException, ValueError, TypeError, AttributeError, OllamaError, RecursionError) as exc:
            raise EmbeddingError("Could not verify embedding model identity.") from exc

    def embed(self, texts: tuple[str, ...], identity: EmbeddingIdentity
              ) -> tuple[tuple[float, ...], ...]:
        return self._embed(texts, identity, None)

    def embed_bounded(self, texts: tuple[str, ...], identity: EmbeddingIdentity, *, deadline: float
                      ) -> tuple[tuple[float, ...], ...]:
        """Use a shared deadline for the batch and identity checks before and after it."""
        return self._embed(texts, identity, deadline)

    def _embed(self, texts: tuple[str, ...], identity: EmbeddingIdentity, deadline: float | None
               ) -> tuple[tuple[float, ...], ...]:
        if (not isinstance(texts, tuple) or not 1 <= len(texts) <= MAX_EMBEDDING_BATCH
                or any(not isinstance(text, str) or not 1 <= len(text) <= MAX_EMBEDDING_INPUT_BYTES
                       for text in texts)):
            raise EmbeddingError("Embedding batch exceeds its input limits.")
        try:
            sizes = tuple(len(text.encode("utf-8")) for text in texts)
        except UnicodeEncodeError as exc:
            raise EmbeddingError("Embedding batch contains invalid Unicode text.") from exc
        if max(sizes) > MAX_EMBEDDING_INPUT_BYTES or sum(sizes) > MAX_EMBEDDING_BATCH_BYTES:
            raise EmbeddingError("Embedding batch exceeds its input limits.")
        def current_identity() -> EmbeddingIdentity:
            if deadline is None:
                return self.embedding_identity()
            return self.embedding_identity_bounded(deadline=deadline)

        if current_identity() != identity:
            raise EmbeddingError("Embedding model changed before the batch.")
        try:
            kwargs = {} if deadline is None else {"timeout": self._embedding_timeout(deadline)}
            result = self._post(
                "/api/embed", {"model": identity.model, "input": list(texts), "truncate": False}, **kwargs,
            )
        except OllamaError as exc:
            raise EmbeddingError("Embedding request failed; no model or destination was changed.") from exc
        values = result.get("embeddings")
        if (result.get("model") not in {self.model, identity.model}
                or not isinstance(values, list) or len(values) != len(texts)):
            raise EmbeddingError("Embedding response is incomplete or belongs to another model.")
        vectors = tuple(normalized_vector(value, identity.dimensions) for value in values)
        if current_identity() != identity:
            raise EmbeddingError("Embedding model changed during the batch.")
        return vectors

    def check_connection(self) -> bool:
        try:
            payload = {"model": self.model, "prompt": "", "stream": False, "options": {"num_predict": 1}}
            if self.context_length:
                self._check_context_capacity()
                payload["options"]["num_ctx"] = self.context_length
                payload["truncate"] = False
                payload["shift"] = False
            self._post("/api/generate", payload)
            return True
        except OllamaError:
            return False

    def complete(
        self,
        context: str,
        language: str,
        *,
        role: str = DEFAULT_AI_ROLE,
        template: str = DEFAULT_COMPLETION_TEMPLATE,
        maximum_tokens: int = 100,
        temperature: float = 0.2,
    ) -> str:
        response = self._post(
            "/api/chat",
            self._chat_payload(
                completion_prompt(context, language, template),
                role=role, maximum_tokens=maximum_tokens, temperature=temperature,
            ),
        )
        message = response.get("message")
        result = message.get("content") if isinstance(message, dict) else None
        if not isinstance(result, str):
            raise OllamaError("Ollama returned no completion")
        # Leading whitespace is meaningful for inline completions: removing it
        # would join a word at the cursor to the first suggested word.
        return result

    def generate(
        self,
        prompt: str,
        *,
        role: str = DEFAULT_AI_ROLE,
        maximum_tokens: int = 300,
        temperature: float = 0.2,
        timeout: float | None = None,
    ) -> str:
        return self._generate(
            prompt,
            role=role,
            maximum_tokens=maximum_tokens,
            temperature=temperature,
            observe=True,
            timeout=timeout,
            json_mode=False,
        )

    def generate_stream(self, prompt: str, *, on_chunk: Callable[[str], None],
                        is_cancelled: Callable[[], bool], role: str = DEFAULT_AI_ROLE,
                        maximum_tokens: int = 300, temperature: float = 0.2,
                        require_full_context: bool = False) -> str:
        """Read bounded NDJSON generation output, emitting provisional text in the caller's thread."""
        if is_cancelled():
            return ""
        path = "/api/chat"
        payload = self._chat_payload(
            prompt, role=role, maximum_tokens=maximum_tokens, temperature=temperature, stream=True,
        )
        if require_full_context:
            payload["truncate"] = False
            payload["shift"] = False
        if is_cancelled():
            return ""
        self._observe("Request", path, payload)
        req = request.Request(f"{self.host}{path}", data=json.dumps(payload).encode("utf-8"),
                              headers={"Content-Type": "application/json"})
        start = monotonic()
        deadline = start + self.timeout
        try:
            with _open_ollama_request(req, timeout=self.timeout) as response:
                result = self._read_generation_stream(response, deadline, is_cancelled, on_chunk)
                if result is not None:
                    self._observe("Response", path, {"message": {"content": result}, "done": True})
                    return result
        except HTTPError as exc:
            if is_cancelled():
                exc.close()
            else:
                message = self._http_error_message(exc, path, payload, deadline)
                self._observe("Error", path, {"message": message, "duration": monotonic() - start})
                raise OllamaError(message) from exc
        except (OSError, HTTPException, ValueError, RecursionError) as exc:
            if not is_cancelled():
                message = self._transport_error_message(exc)
                self._observe("Error", path, {"message": message, "duration": monotonic() - start})
                raise OllamaError(message) from exc
        self._observe("Cancelled", path, {"duration": monotonic() - start})
        return ""

    @staticmethod
    def _read_generation_stream(response, deadline: float, is_cancelled: Callable[[], bool],
                                on_chunk: Callable[[str], None]) -> str | None:
        parts: list[str] = []
        for line in _ndjson_frames(OllamaClient._active_chunks(response, deadline, is_cancelled)):
            if is_cancelled():
                break
            content, done = OllamaClient._parse_generation_frame(line)
            if content:
                parts.append(content)
                on_chunk(content)
            if is_cancelled():
                break
            if done:
                return "".join(parts)
        if not is_cancelled():
            raise _ResponseProtocolError("Ollama stream ended before completion")
        return None

    @staticmethod
    def _active_chunks(response, deadline: float, is_cancelled: Callable[[], bool]) -> Iterator[bytes]:
        if is_cancelled():
            return
        for chunk in _bounded_chunks(response, deadline, MAX_RESPONSE_BYTES):
            if is_cancelled():
                return
            yield chunk
            if is_cancelled():
                return

    @staticmethod
    def _parse_generation_frame(line: bytes) -> tuple[str, bool]:
        value = json.loads(line.decode("utf-8"))
        if not isinstance(value, dict) or not isinstance(value.get("done"), bool):
            raise _ResponseProtocolError("Ollama returned an invalid streaming response")
        message = value.get("message", {})
        content = message.get("content", "") if isinstance(message, dict) else None
        if not isinstance(content, str) or value.get("error"):
            raise _ResponseProtocolError("Ollama returned an invalid streaming response")
        return content, value["done"]

    def generate_private(
        self,
        prompt: str,
        *,
        role: str = DEFAULT_AI_ROLE,
        maximum_tokens: int = 300,
        temperature: float = 0.2,
        timeout: float | None = None,
        json_mode: bool = False,
        require_full_context: bool = False,
    ) -> str:
        """Generate a local AI response while keeping the interaction visible in diagnostics."""
        # Private here means the request is internal to the app workflow, not that it
        # should be hidden from the debug UI. The debug dialog is intentionally a full
        # trace of Ollama traffic for troubleshooting.
        return self._generate(
            prompt,
            role=role,
            maximum_tokens=maximum_tokens,
            temperature=temperature,
            observe=True,
            timeout=timeout,
            json_mode=json_mode,
            require_full_context=require_full_context,
        )

    def _chat_payload(
        self, prompt: str, *, role: str, maximum_tokens: int, temperature: float,
        stream: bool = False,
    ) -> dict[str, Any]:
        """Keep the shared generation protocol in the Ollama boundary."""
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": role},
                {"role": "user", "content": prompt},
            ],
            "stream": stream,
            "think": False,
            "options": {"num_predict": maximum_tokens, "temperature": temperature},
        }
        if self.context_length:
            try:
                ContextBudget(self.context_length, maximum_tokens).require_fit(role, prompt)
            except ContextBudgetError as exc:
                raise OllamaError(str(exc)) from exc
            self._check_context_capacity()
            payload["options"]["num_ctx"] = self.context_length
            payload["truncate"] = False
            payload["shift"] = False
        return payload

    def _check_context_capacity(self) -> None:
        """Check advertised architecture capacity, never infer it from a model tag.

        Recheck per configured request so a replaced model tag cannot reuse stale
        metadata. This does not prove the runtime allocated the requested window.
        Call only in workers, just like generation itself.
        """
        result = self._post("/api/show", {"model": self.model})
        info = result.get("model_info")
        architecture = info.get("general.architecture") if isinstance(info, dict) else None
        capacity = info.get(f"{architecture}.context_length") if isinstance(architecture, str) else None
        if type(capacity) is not int or capacity <= 0:
            raise OllamaError(
                "Ollama did not report model context capacity. The explicit context window "
                "cannot be checked; use a supported server/model or select server default."
            )
        if self.context_length > capacity:
            raise OllamaError(
                f"Requested context window ({self.context_length} tokens) exceeds the model's "
                f"reported capacity ({capacity} tokens). No generation was sent."
            )

    def _generate(
        self,
        prompt: str,
        *,
        role: str,
        maximum_tokens: int,
        temperature: float,
        observe: bool,
        timeout: float | None,
        json_mode: bool,
        require_full_context: bool = False,
    ) -> str:
        payload = self._chat_payload(
            prompt, role=role, maximum_tokens=maximum_tokens, temperature=temperature,
        )
        if require_full_context:
            payload["truncate"] = False
            payload["shift"] = False
        if json_mode:
            payload["format"] = "json"
        response = self._post(
            "/api/chat",
            payload,
            observe=observe,
            timeout=timeout,
        )
        message = response.get("message")
        result = message.get("content") if isinstance(message, dict) else None
        if not isinstance(result, str):
            raise OllamaError("Ollama returned no generated text")
        return result

    def check_spelling(self, text: str, language: str) -> list[Suggestion]:
        payload = self._chat_payload(
            spellcheck_prompt(text, language),
            role=("You are a strict spellcheck engine. Return only valid JSON that matches the user's requested schema. "
                  "Never return markdown fences or an empty JSON object."),
            maximum_tokens=256, temperature=0.0,
        )
        payload["format"] = "json"
        response = self._post(
            "/api/chat",
            payload,
        )
        message = response.get("message")
        raw = message.get("content", "[]") if isinstance(message, dict) else "[]"
        return parse_suggestions(raw, text, 0)
