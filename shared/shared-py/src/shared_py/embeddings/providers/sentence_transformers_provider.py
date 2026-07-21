"""Local Sentence-Transformers embedding provider — config-gated behind
`shared-py[sentence-transformers]`. CPU-friendly local alternative to Ollama embeddings; no
network calls once the model is cached."""

from __future__ import annotations

import asyncio
from typing import Any

from shared_py.embeddings.base import EmbeddingProviderError


class SentenceTransformersEmbeddingProvider:
    def __init__(self, *, model_name: str = "all-MiniLM-L6-v2") -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise EmbeddingProviderError(
                "sentence-transformers package not installed. "
                "Add the extra: shared-py[sentence-transformers]"
            ) from exc
        self._model: Any = SentenceTransformer(model_name)

    @property
    def dimension(self) -> int:
        return int(self._model.get_sentence_embedding_dimension())

    async def embed(self, texts: list[str]) -> list[list[float]]:
        # SentenceTransformer.encode is CPU-bound and synchronous; run off the event loop.
        vectors = await asyncio.to_thread(self._model.encode, texts, convert_to_numpy=True)
        return [vector.tolist() for vector in vectors]
