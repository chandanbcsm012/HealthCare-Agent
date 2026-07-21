"""API tests for `POST /api/v1/users` (registration)."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_user_returns_201_with_created_user(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/users",
        json={"phone_number": "+919876543210", "email": "patient@example.com"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["phone_number"] == "+919876543210"
    assert body["email"] == "patient@example.com"
    assert body["family_id"] is None
    assert body["id"]
    assert body["created_at"]


@pytest.mark.asyncio
async def test_register_user_allows_optional_fields_to_be_omitted(client: AsyncClient) -> None:
    response = await client.post("/api/v1/users", json={"phone_number": "+919876500000"})

    assert response.status_code == 201
    body = response.json()
    assert body["email"] is None
    assert body["family_id"] is None


@pytest.mark.asyncio
async def test_register_user_with_duplicate_phone_number_returns_409_conflict(
    client: AsyncClient,
) -> None:
    payload = {"phone_number": "+919876543211", "email": "first@example.com"}

    first = await client.post("/api/v1/users", json=payload)
    assert first.status_code == 201

    second = await client.post(
        "/api/v1/users",
        json={"phone_number": "+919876543211", "email": "second@example.com"},
    )

    assert second.status_code == 409
    body = second.json()
    assert body["error"]["code"] == "CONFLICT"
    assert body["error"]["trace_id"]
