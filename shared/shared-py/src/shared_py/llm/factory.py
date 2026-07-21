"""LLM Provider Factory: application code depends on this + `LLMProvider`, never on a vendor SDK.

    from shared_py.llm.factory import get_llm_provider
    provider = get_llm_provider(settings)
    reply = await provider.generate([{"role": "user", "content": "..."}])

Switch providers via `settings.llm_provider` (env var `LLM_PROVIDER`) only — no code changes.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from shared_py.llm.base import LLMProvider, LLMProviderError

if TYPE_CHECKING:
    from shared_py.config import BaseAppSettings


def get_llm_provider(settings: BaseAppSettings) -> LLMProvider:
    provider = settings.llm_provider.lower()

    if provider == "ollama":
        from shared_py.llm.providers.ollama import OllamaProvider

        return OllamaProvider(base_url=settings.ollama_base_url, model=settings.llm_model)

    if provider == "openai":
        if not settings.openai_api_key:
            raise LLMProviderError("LLM_PROVIDER=openai but OPENAI_API_KEY is not set")
        from shared_py.llm.providers.openai_provider import OpenAIProvider

        return OpenAIProvider(
            api_key=settings.openai_api_key, model=settings.openai_model or "gpt-4o-mini"
        )

    if provider == "gemini":
        if not settings.gemini_api_key:
            raise LLMProviderError("LLM_PROVIDER=gemini but GEMINI_API_KEY is not set")
        from shared_py.llm.providers.gemini import GeminiProvider

        return GeminiProvider(
            api_key=settings.gemini_api_key, model=settings.gemini_model or "gemini-1.5-flash"
        )

    if provider == "azure_openai":
        if not (
            settings.azure_openai_api_key
            and settings.azure_openai_endpoint
            and settings.azure_openai_deployment
        ):
            raise LLMProviderError(
                "LLM_PROVIDER=azure_openai requires AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, "
                "and AZURE_OPENAI_DEPLOYMENT"
            )
        from shared_py.llm.providers.azure_openai import AzureOpenAIProvider

        return AzureOpenAIProvider(
            api_key=settings.azure_openai_api_key,
            endpoint=settings.azure_openai_endpoint,
            deployment=settings.azure_openai_deployment,
        )

    raise LLMProviderError(f"Unknown LLM_PROVIDER '{settings.llm_provider}'")
