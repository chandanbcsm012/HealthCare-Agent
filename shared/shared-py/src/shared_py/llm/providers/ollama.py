"""Ollama chat provider — the only provider wired with live, working credentials by default
(no API key, runs against the local/Docker-Compose Ollama container)."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

import httpx

from shared_py.llm.base import LLMProviderError


class OllamaProvider:
    def __init__(self, *, base_url: str, model: str, timeout_seconds: float = 60.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = timeout_seconds

    async def generate(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                response = await client.post(
                    f"{self._base_url}/api/chat",
                    json={
                        "model": self._model,
                        "messages": messages,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            **({"num_predict": max_tokens} if max_tokens else {}),
                        },
                    },
                )
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise LLMProviderError(f"Ollama request failed: {exc}") from exc
        content: str = response.json()["message"]["content"]
        return content

    async def stream(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                async with client.stream(
                    "POST",
                    f"{self._base_url}/api/chat",
                    json={
                        "model": self._model,
                        "messages": messages,
                        "stream": True,
                        "options": {
                            "temperature": temperature,
                            **({"num_predict": max_tokens} if max_tokens else {}),
                        },
                    },
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        chunk = json.loads(line)
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            yield content
            except httpx.HTTPError as exc:
                raise LLMProviderError(f"Ollama streaming request failed: {exc}") from exc
