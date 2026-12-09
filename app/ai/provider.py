"""Provider abstraction used by services, independent of Qt."""

from collections.abc import Callable
from typing import Protocol

from .models import Suggestion
from .prompts import DEFAULT_AI_ROLE, DEFAULT_COMPLETION_TEMPLATE


class AIProvider(Protocol):
    # Requested token window; zero delegates to the server. This is not a
    # measured allocation or a model capability inferred from its name.
    context_length: int

    def generate_stream(self, prompt: str, *, on_chunk: Callable[[str], None],
                        is_cancelled: Callable[[], bool], role: str = DEFAULT_AI_ROLE,
                        maximum_tokens: int = 300, temperature: float = 0.2,
                        require_full_context: bool = False) -> str:
        """Emit provisional text and return final text, or an empty result on cancellation."""
        ...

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
        ...

    def generate(
        self,
        prompt: str,
        *,
        role: str = DEFAULT_AI_ROLE,
        maximum_tokens: int = 300,
        temperature: float = 0.2,
        timeout: float | None = None,
    ) -> str:
        ...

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
        """Generate with diagnostics; full-context requests must refuse truncation."""
        ...

    def check_spelling(self, text: str, language: str) -> list[Suggestion]:
        ...

    def check_connection(self) -> bool:
        ...
