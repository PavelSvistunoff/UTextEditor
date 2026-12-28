"""Single-worker, deadline-bound automatic context with one verified memory entry."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
import hashlib
import json
from time import monotonic

from app.ai.embeddings import EmbeddingError

from .model import ProjectError
from .rag_context import CapturedContext, ContextRequest, ProjectContextService
from .rag_embeddings import SemanticRetriever
from .rag_index import LexicalIndex
from .rag_sources import BufferText, CaptureCancelled
from .service import Project

RETRIEVAL_SECONDS = 1.0
MAX_CACHED_BYTES = 16 * 1024 * 1024


@dataclass(frozen=True)
class InlineContextResult:
    captured: CapturedContext
    cache_hit: bool
    retrieval_seconds: float


class InlineContextService:
    """Call only from a serialized worker; never indexes or embeds source text."""

    def __init__(self, *, clock: Callable[[], float] = monotonic) -> None:
        self.clock = clock
        self._entry: tuple[object, CapturedContext] | None = None

    def capture(self, project: Project, index: LexicalIndex, request: ContextRequest,
                buffers: Mapping[str, BufferText], *, semantic: SemanticRetriever | None = None,
                embedding_key: object = None,
                is_cancelled: Callable[[], bool] = lambda: False) -> InlineContextResult:
        started = self.clock()
        if is_cancelled():
            raise CaptureCancelled("Inline retrieval was cancelled before capture.")
        deadline = started + RETRIEVAL_SECONDS

        def stopped() -> bool:
            return is_cancelled() or self.clock() >= deadline

        try:
            key, identity_known = self._cache_key(project, index, request, buffers,
                semantic=semantic, embedding_key=embedding_key, deadline=deadline, stopped=stopped)
            cached = self._verified_entry(key, buffers, stopped)
            if cached is not None:
                return InlineContextResult(cached, True, self.clock() - started)
            captured = ProjectContextService(index, semantic=semantic).capture(
                project, request, open_buffers=buffers, is_cancelled=stopped, deadline=deadline)
            if stopped():
                raise CaptureCancelled("Inline retrieval expired.")
        except CaptureCancelled:
            self._entry = None
            if is_cancelled():
                raise
            # A deadline never authorizes reuse of an old optional passage.
            deadline = self.clock() + RETRIEVAL_SECONDS
            captured = ProjectContextService().capture(
                project, replace(request, policy=replace(request.policy, enabled=False)),
                open_buffers=buffers, is_cancelled=stopped)
            if stopped():
                raise CaptureCancelled("Mandatory inline context could not be captured in time.")
            captured = replace(captured, manifest=replace(captured.manifest, notices=(
                *captured.manifest.notices,
                "Automatic retrieval timed out; optional passages were omitted. Only mandatory context was captured.",
            )))
            return InlineContextResult(captured, False, self.clock() - started)
        self._remember(key, captured, identity_known)
        return InlineContextResult(captured, False, self.clock() - started)

    def _cache_key(self, project, index, request, buffers, *, semantic, embedding_key, deadline, stopped):
        def check_budget():
            if stopped():
                raise CaptureCancelled("Inline retrieval expired during preflight.")

        # Check the generation and installed model even when the prompt may be cached.
        status = index.status()
        check_budget()
        identity_known = semantic is None
        if semantic is not None:
            try:
                bounded = getattr(semantic.provider, "embedding_identity_bounded", None)
                identity = (bounded(deadline=deadline) if callable(bounded)
                            else semantic.provider.embedding_identity())
                embedding_key = (embedding_key, identity)
                identity_known = True
            except (EmbeddingError, OSError, TimeoutError):
                self._entry = None
            check_budget()
        try:
            stat = index.path.with_suffix(".vectors.sqlite3").stat()
            vector_stamp = (stat.st_mtime_ns, stat.st_size, stat.st_ino)
        except FileNotFoundError:
            vector_stamp = None
        key = (str(project.root), project.manifest.project_id,
               json.dumps(project.manifest.to_mapping(), sort_keys=True, ensure_ascii=False),
               status.state, status.generation, request, embedding_key, vector_stamp,
               tuple(sorted((key, value.revision, hashlib.sha256(value.text.encode()).hexdigest())
                            for key, value in buffers.items())))
        check_budget()
        return key, identity_known

    def _verified_entry(self, key, buffers, stopped) -> CapturedContext | None:
        if self._entry is None or self._entry[0] != key:
            return None
        cached = self._entry[1]
        try:
            # Verify saved/effective source bytes instead of trusting mtimes.
            cached.source_capture.verify_current(buffers, is_cancelled=stopped)
        except (OSError, UnicodeError, ProjectError):
            self._entry = None
            cached = None
        if stopped():
            raise CaptureCancelled("Inline context verification expired.")
        return cached

    def _remember(self, key, captured: CapturedContext, identity_known: bool) -> None:
        size = len(captured.prompt.encode()) + sum(
            len(source.text.encode()) + len(source.metadata_json.encode())
            for source in captured.source_capture.sources + captured.source_capture.disk_sources
        )
        # Do not retain transient failures or unknown installed model identities.
        if (size <= MAX_CACHED_BYTES and captured.source_capture.complete and identity_known
                and captured.manifest.retrieval_method != "lexical_fallback"):
            self._entry = (key, captured)
        else:
            self._entry = None
