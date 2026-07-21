"""API tests for `/api/v1/conversations` — the graph's LLM calls are patched to a deterministic
fake provider by the shared `app` fixture (tests/conftest.py), and `search_doctors` is
monkeypatched here, so this test module needs neither a live Ollama nor a reachable
doctor-service.
"""

from __future__ import annotations

from typing import Any

import pytest
from ai_conversation_service.tools import doctor_client
from httpx import AsyncClient


@pytest.fixture(autouse=True)
def _fake_search_doctors(monkeypatch: pytest.MonkeyPatch) -> None:
    async def _fake(specialty: str | None = None, city: str | None = None) -> list[dict[str, Any]]:
        return [
            {
                "id": "11111111-1111-1111-1111-111111111111",
                "name": "Dr. Rao",
                "specialty": specialty or "cardiologist",
                "city": city or "Bengaluru",
                "rating": 4.8,
            }
        ]

    monkeypatch.setattr(doctor_client, "search_doctors", _fake)


@pytest.mark.asyncio
async def test_create_conversation(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/conversations", json={"user_id": "22222222-2222-2222-2222-222222222222"}
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user_id"] == "22222222-2222-2222-2222-222222222222"
    assert "id" in body
    assert "created_at" in body


@pytest.mark.asyncio
async def test_send_message_returns_assistant_reply(client: AsyncClient) -> None:
    create_response = await client.post(
        "/api/v1/conversations", json={"user_id": "33333333-3333-3333-3333-333333333333"}
    )
    conversation_id = create_response.json()["id"]

    response = await client.post(
        f"/api/v1/conversations/{conversation_id}/messages",
        json={"content": "I need to see a cardiologist in Bengaluru"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["message"]["role"] == "assistant"
    assert body["message"]["conversation_id"] == conversation_id
    assert body["message"]["content"]
    assert body["clarification_needed"] is None


@pytest.mark.asyncio
async def test_send_message_for_unknown_conversation_returns_404(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/conversations/44444444-4444-4444-4444-444444444444/messages",
        json={"content": "hello"},
    )

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
