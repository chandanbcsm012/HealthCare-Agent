"""API tests for `GET /api/v1/users/{id}`."""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_user_by_id_returns_200_when_found(client: AsyncClient) -> None:
    created = await client.post(
        "/api/v1/users",
        json={"phone_number": "+919876543212", "email": "found@example.com"},
    )
    assert created.status_code == 201
    user_id = created.json()["id"]

    response = await client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == user_id
    assert body["phone_number"] == "+919876543212"


@pytest.mark.asyncio
async def test_get_user_by_id_returns_404_when_not_found(client: AsyncClient) -> None:
    missing_id = uuid.uuid4()

    response = await client.get(f"/api/v1/users/{missing_id}")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["trace_id"]
