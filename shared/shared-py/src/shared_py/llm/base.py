"""Provider-agnostic LLM interface. Application code depends only on this Protocol, never on a
specific vendor SDK."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable


@runtime_checkable
class LLMProvider(Protocol):
    """Every provider adapter (Ollama, OpenAI, Gemini, Azure OpenAI) implements this."""

    async def generate(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        """Single-shot chat completion. `messages` is OpenAI-style [{role, content}, ...]."""
        ...

    def stream(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """Returns an async iterator yielding incremental text chunks."""
        ...


class LLMProviderError(RuntimeError):
    """Raised when a provider is selected but not usable (missing API key/SDK, etc.)."""
