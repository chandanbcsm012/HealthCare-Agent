"""API tests for `/api/v1/onboarding-requests` — create, get, and the role-check (403) path.

Uses a real Testcontainers Postgres (`shared_py.testing.postgres_container`, wired up in
`tests/conftest.py`) plus a real `SqlAlchemyOnboardingRequestRepository` — this is an API-level
test per the testing pyramid in docs/architecture/08-backend-architecture.md, not a mocked unit
test.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from admin_portal_service.api.v1.onboarding_router import get_current_user
from fastapi import FastAPI
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_create_onboarding_request_returns_201(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/onboarding-requests",
        json={
            "entity_type": "hospital",
            "submitted_data": {"name": "Test Hospital", "city": "Bengaluru"},
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["entity_type"] == "hospital"
    assert body["status"] == "SUBMITTED"
    assert body["submitted_data"] == {"name": "Test Hospital", "city": "Bengaluru"}
    assert "id" in body
    assert "created_at" in body


async def test_get_onboarding_request_returns_the_created_request(client: AsyncClient) -> None:
    create_response = await client.post(
        "/api/v1/onboarding-requests",
        json={"entity_type": "doctor", "submitted_data": {"license_number": "ABC123"}},
    )
    request_id = create_response.json()["id"]

    response = await client.get(f"/api/v1/onboarding-requests/{request_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == request_id
    assert body["entity_type"] == "doctor"
    assert body["submitted_data"] == {"license_number": "ABC123"}


async def test_get_onboarding_request_returns_404_for_unknown_id(client: AsyncClient) -> None:
    response = await client.get("/api/v1/onboarding-requests/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"


async def test_create_without_required_role_returns_403(
    app: FastAPI,
    client: AsyncClient,
    fake_current_user_factory: Callable[[list[str]], Callable[[], Any]],
) -> None:
    # Neither "platform_admin" nor "hospital_admin" - shared_py.security.require_roles should
    # reject this caller before the route body ever runs.
    app.dependency_overrides[get_current_user] = fake_current_user_factory(["patient"])

    response = await client.post(
        "/api/v1/onboarding-requests",
        json={"entity_type": "lab", "submitted_data": {}},
    )

    assert response.status_code == 403


async def test_get_without_required_role_returns_403(
    app: FastAPI,
    client: AsyncClient,
    fake_current_user_factory: Callable[[list[str]], Callable[[], Any]],
) -> None:
    create_response = await client.post(
        "/api/v1/onboarding-requests",
        json={"entity_type": "lab", "submitted_data": {}},
    )
    request_id = create_response.json()["id"]

    app.dependency_overrides[get_current_user] = fake_current_user_factory(["patient"])

    response = await client.get(f"/api/v1/onboarding-requests/{request_id}")

    assert response.status_code == 403
