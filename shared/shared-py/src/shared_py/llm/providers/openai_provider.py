"""OpenAI chat provider — config-gated. Requires `openai_api_key` and the `shared-py[openai]`
extra. Not exercised with real credentials in Milestone 0; wired for when a key is supplied."""

from __future__ import annotations

from collections.abc import AsyncIterator

from shared_py.llm.base import LLMProviderError


class OpenAIProvider:
    def __init__(self, *, api_key: str, model: str) -> None:
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise LLMProviderError(
                "openai package not installed. Add the 'openai' extra: shared-py[openai]"
            ) from exc
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def generate(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        try:
            response = await self._client.chat.completions.create(
                model=self._model, messages=messages, temperature=temperature, max_tokens=max_tokens
            )
        except Exception as exc:  # noqa: BLE001 - vendor SDK exceptions vary
            raise LLMProviderError(f"OpenAI request failed: {exc}") from exc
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
                model=self._model,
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
            raise LLMProviderError(f"OpenAI streaming request failed: {exc}") from exc
