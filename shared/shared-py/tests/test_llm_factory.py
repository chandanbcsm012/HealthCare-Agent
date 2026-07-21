import pytest
from shared_py.config import BaseAppSettings
from shared_py.llm.base import LLMProviderError
from shared_py.llm.factory import get_llm_provider
from shared_py.llm.providers.ollama import OllamaProvider


def test_default_provider_is_ollama_and_needs_no_api_key() -> None:
    settings = BaseAppSettings(service_name="ai-conversation-service")
    provider = get_llm_provider(settings)
    assert isinstance(provider, OllamaProvider)


def test_openai_provider_requires_api_key() -> None:
    settings = BaseAppSettings(service_name="ai-conversation-service", llm_provider="openai")
    with pytest.raises(LLMProviderError, match="OPENAI_API_KEY"):
        get_llm_provider(settings)


def test_gemini_provider_requires_api_key() -> None:
    settings = BaseAppSettings(service_name="ai-conversation-service", llm_provider="gemini")
    with pytest.raises(LLMProviderError, match="GEMINI_API_KEY"):
        get_llm_provider(settings)


def test_azure_openai_provider_requires_config() -> None:
    settings = BaseAppSettings(service_name="ai-conversation-service", llm_provider="azure_openai")
    with pytest.raises(LLMProviderError, match="AZURE_OPENAI"):
        get_llm_provider(settings)


def test_unknown_provider_raises() -> None:
    settings = BaseAppSettings(
        service_name="ai-conversation-service", llm_provider="not-a-real-provider"
    )
    with pytest.raises(LLMProviderError, match="Unknown LLM_PROVIDER"):
        get_llm_provider(settings)
