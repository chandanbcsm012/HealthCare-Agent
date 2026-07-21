"""Google Gemini chat provider — config-gated. Requires `gemini_api_key` and the
`shared-py[gemini]` extra. Not exercised with real credentials in Milestone 0."""

from __future__ import annotations

from collections.abc import AsyncIterator

from shared_py.llm.base import LLMProviderError


def _to_gemini_contents(messages: list[dict[str, str]]) -> list[dict[str, object]]:
    role_map = {"assistant": "model", "system": "user", "user": "user"}
    return [
        {"role": role_map.get(m["role"], "user"), "parts": [{"text": m["content"]}]}
        for m in messages
    ]


class GeminiProvider:
    def __init__(self, *, api_key: str, model: str) -> None:
        try:
            from google import genai
        except ImportError as exc:
            raise LLMProviderError(
                "google-genai package not installed. Add the 'gemini' extra: shared-py[gemini]"
            ) from exc
        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def generate(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=_to_gemini_contents(messages),
                config={
                    "temperature": temperature,
                    **({"max_output_tokens": max_tokens} if max_tokens else {}),
                },
            )
        except Exception as exc:  # noqa: BLE001 - vendor SDK exceptions vary
            raise LLMProviderError(f"Gemini request failed: {exc}") from exc
        return response.text or ""

    async def stream(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        try:
            async for chunk in await self._client.aio.models.generate_content_stream(
                model=self._model,
                contents=_to_gemini_contents(messages),
                config={
                    "temperature": temperature,
                    **({"max_output_tokens": max_tokens} if max_tokens else {}),
                },
            ):
                if chunk.text:
                    yield chunk.text
        except Exception as exc:  # noqa: BLE001
            raise LLMProviderError(f"Gemini streaming request failed: {exc}") from exc
