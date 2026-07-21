"""Provider-agnostic embedding interface. Application code depends only on this Protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class EmbeddingProvider(Protocol):
    async def embed(self, texts: list[str]) -> list[list[float]]: ...

    @property
    def dimension(self) -> int: ...


class EmbeddingProviderError(RuntimeError):
    """Raised when a provider is selected but not usable (missing API key/SDK, etc.)."""
