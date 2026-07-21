"""Embedding Provider Factory: application code depends on this + `EmbeddingProvider`, never on
a vendor SDK. Switch providers via `settings.embedding_provider` (env var `EMBEDDING_PROVIDER`)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from shared_py.embeddings.base import EmbeddingProvider, EmbeddingProviderError

if TYPE_CHECKING:
    from shared_py.config import BaseAppSettings


def get_embedding_provider(settings: BaseAppSettings) -> EmbeddingProvider:
    provider = settings.embedding_provider.lower()

    if provider == "ollama":
        from shared_py.embeddings.providers.ollama import OllamaEmbeddingProvider

        return OllamaEmbeddingProvider(
            base_url=settings.ollama_base_url, model=settings.embedding_model
        )

    if provider == "openai":
        if not settings.openai_api_key:
            raise EmbeddingProviderError("EMBEDDING_PROVIDER=openai but OPENAI_API_KEY is not set")
        from shared_py.embeddings.providers.openai_provider import OpenAIEmbeddingProvider

        return OpenAIEmbeddingProvider(
            api_key=settings.openai_api_key, model=settings.embedding_model
        )

    if provider == "gemini":
        if not settings.gemini_api_key:
            raise EmbeddingProviderError("EMBEDDING_PROVIDER=gemini but GEMINI_API_KEY is not set")
        from shared_py.embeddings.providers.gemini import GeminiEmbeddingProvider

        return GeminiEmbeddingProvider(
            api_key=settings.gemini_api_key, model=settings.embedding_model
        )

    if provider == "sentence_transformers":
        from shared_py.embeddings.providers.sentence_transformers_provider import (
            SentenceTransformersEmbeddingProvider,
        )

        return SentenceTransformersEmbeddingProvider(model_name=settings.embedding_model)

    if provider == "huggingface":
        if not settings.huggingface_api_token:
            raise EmbeddingProviderError(
                "EMBEDDING_PROVIDER=huggingface but HUGGINGFACE_API_TOKEN is not set"
            )
        from shared_py.embeddings.providers.huggingface import HuggingFaceEmbeddingProvider

        return HuggingFaceEmbeddingProvider(
            api_token=settings.huggingface_api_token, model=settings.embedding_model
        )

    raise EmbeddingProviderError(f"Unknown EMBEDDING_PROVIDER '{settings.embedding_provider}'")
