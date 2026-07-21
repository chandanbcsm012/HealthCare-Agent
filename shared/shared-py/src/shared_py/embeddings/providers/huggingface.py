"""Hugging Face Inference API embedding provider — config-gated behind `shared-py[huggingface]`.
Useful for hosted models without pulling weights locally (contrast with the
sentence-transformers provider, which runs fully local)."""

from __future__ import annotations

from shared_py.embeddings.base import EmbeddingProviderError

_DEFAULT_DIMENSION = 384


class HuggingFaceEmbeddingProvider:
    def __init__(
        self,
        *,
        api_token: str,
        model: str = "sentence-transformers/all-MiniLM-L6-v2",
        dimension: int = _DEFAULT_DIMENSION,
    ) -> None:
        try:
            from huggingface_hub import AsyncInferenceClient
        except ImportError as exc:
            raise EmbeddingProviderError(
                "huggingface_hub package not installed. Add the extra: shared-py[huggingface]"
            ) from exc
        self._client = AsyncInferenceClient(model=model, token=api_token)
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, texts: list[str]) -> list[list[float]]:
        try:
            vectors = await self._client.feature_extraction(texts)
        except Exception as exc:  # noqa: BLE001 - vendor SDK exceptions vary
            raise EmbeddingProviderError(f"Hugging Face embedding request failed: {exc}") from exc
        return [list(vector) for vector in vectors]
