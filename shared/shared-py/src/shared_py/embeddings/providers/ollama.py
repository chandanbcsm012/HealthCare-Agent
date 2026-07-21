"""Ollama embedding provider — the only provider wired with live credentials by default."""

from __future__ import annotations

import httpx

from shared_py.embeddings.base import EmbeddingProviderError

# nomic-embed-text (the default local model) produces 768-dim vectors.
_DEFAULT_DIMENSION = 768


class OllamaEmbeddingProvider:
    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        dimension: int = _DEFAULT_DIMENSION,
        timeout_seconds: float = 30.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._dimension = dimension
        self._timeout = timeout_seconds

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            for text in texts:
                try:
                    response = await client.post(
                        f"{self._base_url}/api/embeddings",
                        json={"model": self._model, "prompt": text},
                    )
                    response.raise_for_status()
                except httpx.HTTPError as exc:
                    raise EmbeddingProviderError(f"Ollama embedding request failed: {exc}") from exc
                vectors.append(response.json()["embedding"])
        return vectors
