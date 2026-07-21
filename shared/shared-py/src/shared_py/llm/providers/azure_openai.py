"""Azure OpenAI chat provider — config-gated. Requires `azure_openai_api_key`,
`azure_openai_endpoint`, `azure_openai_deployment` and the `shared-py[azure]` extra (uses the
`openai` SDK's Azure client). Not exercised with real credentials in Milestone 0."""

from __future__ import annotations

from collections.abc import AsyncIterator

from shared_py.llm.base import LLMProviderError

_API_VERSION = "2024-08-01-preview"


class AzureOpenAIProvider:
    def __init__(self, *, api_key: str, endpoint: str, deployment: str) -> None:
        try:
            from openai import AsyncAzureOpenAI
        except ImportError as exc:
            raise LLMProviderError(
                "openai package not installed. Add the 'azure' extra: shared-py[azure]"
            ) from exc
        self._client = AsyncAzureOpenAI(
            api_key=api_key, azure_endpoint=endpoint, api_version=_API_VERSION
        )
        self._deployment = deployment

    async def generate(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        try:
            response = await self._client.chat.completions.create(
                model=self._deployment,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except Exception as exc:  # noqa: BLE001 - vendor SDK exceptions vary
            raise LLMProviderError(f"Azure OpenAI request failed: {exc}") from exc
        return response.choices[0].message.content or ""

    async def stream(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        try:
            stream = await self._client.chat.completions.create(
                model=self._deployment,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta
        except Exception as exc:  # noqa: BLE001
            raise LLMProviderError(f"Azure OpenAI streaming request failed: {exc}") from exc
