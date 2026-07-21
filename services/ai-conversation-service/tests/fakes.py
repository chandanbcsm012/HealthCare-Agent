"""A deterministic fake `shared_py.llm.base.LLMProvider` for graph/API tests, so nothing in this
test suite requires a live Ollama instance (docs/architecture/09-langgraph-workflows.md#testing).

`FakeLLMProvider` doesn't try to parse or reason about the message content it's given — it looks
at the *system* prompt to figure out which node is calling (`classify_intent`'s prompt contains
"Classifier", `resolve_entities`'s contains "Extract") and returns whatever canned
intent/entities/reply it was constructed with. This keeps node-level tests trivial to set up
(construct one `FakeLLMProvider` per scenario) while still exercising each node's real JSON-parsing
logic in `graph/nodes.py` (`_extract_json`).
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any


class FakeLLMProvider:
    """Structurally satisfies `shared_py.llm.base.LLMProvider` (a `runtime_checkable` Protocol) —
    no need to subclass it."""

    def __init__(
        self,
        *,
        intent: str = "FIND_DOCTOR",
        entities: dict[str, Any] | None = None,
        reply: str = "Here are a few doctors you might like.",
    ) -> None:
        self.intent = intent
        self.entities = (
            entities
            if entities is not None
            else {"specialty": "cardiologist", "city": None, "date_hint": None, "time_hint": None}
        )
        self.reply = reply
        self.calls: list[list[dict[str, str]]] = []

    async def generate(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        self.calls.append(messages)
        system_content = next((m["content"] for m in messages if m["role"] == "system"), "")

        if "classifier" in system_content.lower():
            return json.dumps({"intent": self.intent})
        if "extract" in system_content.lower():
            return json.dumps(self.entities)
        return self.reply

    async def stream(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        yield await self.generate(messages, temperature=temperature, max_tokens=max_tokens)


async def fake_search_doctors(
    specialty: str | None = None, city: str | None = None
) -> list[dict[str, Any]]:
    """Canned `search_doctors` replacement — monkeypatched over
    `ai_conversation_service.tools.doctor_client.search_doctors` so tests never make a real HTTP
    call to doctor-service."""
    return [
        {
            "id": "11111111-1111-1111-1111-111111111111",
            "name": "Dr. Rao",
            "specialty": specialty or "cardiologist",
            "gender": "female",
            "city": city or "Bengaluru",
            "rating": 4.8,
        }
    ]
