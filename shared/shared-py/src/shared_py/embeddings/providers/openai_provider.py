"""OpenAI embedding provider — config-gated. Requires `openai_api_key` and `shared-py[openai]`."""

from __future__ import annotations

from shared_py.embeddings.base import EmbeddingProviderError

_DIMENSIONS = {"text-embedding-3-small": 1536, "text-embedding-3-large": 3072}


class OpenAIEmbeddingProvider:
    def __init__(self, *, api_key: str, model: str = "text-embedding-3-small") -> None:
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise EmbeddingProviderError(
                "openai package not installed. Add the 'openai' extra: shared-py[openai]"
            ) from exc
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    @property
    def dimension(self) -> int:
        return _DIMENSIONS.get(self._model, 1536)

    async def embed(self, texts: list[str]) -> list[list[float]]:
        try:
            response = await self._client.embeddings.create(model=self._model, input=texts)
        except Exception as exc:  # noqa: BLE001 - vendor SDK exceptions vary
            raise EmbeddingProviderError(f"OpenAI embedding request failed: {exc}") from exc
        return [item.embedding for item in response.data]
