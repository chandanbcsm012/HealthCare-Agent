"""Gemini embedding provider — config-gated. Requires `gemini_api_key` and `shared-py[gemini]`."""

from __future__ import annotations

from shared_py.embeddings.base import EmbeddingProviderError

_DEFAULT_DIMENSION = 768


class GeminiEmbeddingProvider:
    def __init__(self, *, api_key: str, model: str = "text-embedding-004") -> None:
        try:
            from google import genai
        except ImportError as exc:
            raise EmbeddingProviderError(
                "google-genai package not installed. Add the 'gemini' extra: shared-py[gemini]"
            ) from exc
        self._client = genai.Client(api_key=api_key)
        self._model = model

    @property
    def dimension(self) -> int:
        return _DEFAULT_DIMENSION

    async def embed(self, texts: list[str]) -> list[list[float]]:
        try:
            response = await self._client.aio.models.embed_content(
                model=self._model, contents=texts
            )
        except Exception as exc:  # noqa: BLE001 - vendor SDK exceptions vary
            raise EmbeddingProviderError(f"Gemini embedding request failed: {exc}") from exc
        return [embedding.values for embedding in response.embeddings]
