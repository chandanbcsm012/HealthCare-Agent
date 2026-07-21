import pytest
from shared_py.config import BaseAppSettings
from shared_py.embeddings.base import EmbeddingProviderError
from shared_py.embeddings.factory import get_embedding_provider
from shared_py.embeddings.providers.ollama import OllamaEmbeddingProvider


def test_default_provider_is_ollama_and_needs_no_api_key() -> None:
    settings = BaseAppSettings(service_name="doctor-service")
    provider = get_embedding_provider(settings)
    assert isinstance(provider, OllamaEmbeddingProvider)
    assert provider.dimension == 768


def test_openai_provider_requires_api_key() -> None:
    settings = BaseAppSettings(service_name="doctor-service", embedding_provider="openai")
    with pytest.raises(EmbeddingProviderError, match="OPENAI_API_KEY"):
        get_embedding_provider(settings)


def test_huggingface_provider_requires_token() -> None:
    settings = BaseAppSettings(service_name="doctor-service", embedding_provider="huggingface")
    with pytest.raises(EmbeddingProviderError, match="HUGGINGFACE_API_TOKEN"):
        get_embedding_provider(settings)


def test_unknown_provider_raises() -> None:
    settings = BaseAppSettings(
        service_name="doctor-service", embedding_provider="not-a-real-provider"
    )
    with pytest.raises(EmbeddingProviderError, match="Unknown EMBEDDING_PROVIDER"):
        get_embedding_provider(settings)
