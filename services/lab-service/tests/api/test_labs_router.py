from __future__ import annotations

from fastapi import FastAPI
from httpx import AsyncClient
from lab_service.api.deps import get_current_user
from shared_py.security import build_current_user_dependency


async def test_list_labs_empty_by_default(client: AsyncClient) -> None:
    response = await client.get("/api/v1/labs")
    assert response.status_code == 200
    body = response.json()
    assert body == {"items": [], "page": 1, "size": 20, "total": 0, "total_pages": 0}


async def test_create_lab_then_list_returns_it(client: AsyncClient) -> None:
    create_response = await client.post(
        "/api/v1/labs",
        json={"name": "Apollo Diagnostics", "city": "Bengaluru", "home_collection_available": True},
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == "Apollo Diagnostics"
    assert created["city"] == "Bengaluru"
    assert created["home_collection_available"] is True
    assert "id" in created
    assert "created_at" in created

    list_response = await client.get("/api/v1/labs")
    assert list_response.status_code == 200
    body = list_response.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == created["id"]


async def test_list_labs_filters_by_city(client: AsyncClient) -> None:
    await client.post("/api/v1/labs", json={"name": "Lab A", "city": "Mumbai"})
    await client.post("/api/v1/labs", json={"name": "Lab B", "city": "Delhi"})

    response = await client.get("/api/v1/labs", params={"city": "Mumbai"})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["city"] == "Mumbai"


async def test_create_duplicate_lab_center_is_conflict(client: AsyncClient) -> None:
    payload = {"name": "Metropolis Labs", "city": "Pune"}
    first = await client.post("/api/v1/labs", json=payload)
    assert first.status_code == 201

    second = await client.post("/api/v1/labs", json=payload)
    assert second.status_code == 409
    body = second.json()
    assert body["error"]["code"] == "DUPLICATE_LAB_CENTER"


async def test_create_lab_without_auth_is_rejected(client: AsyncClient, app: FastAPI) -> None:
    # Swap the fake-user override for the *real* verification dependency to exercise the actual
    # "missing bearer token" path (returns 401 before ever contacting a JWKS endpoint, so this
    # doesn't need a running auth-service or a minted JWT).
    original_override = app.dependency_overrides[get_current_user]
    app.dependency_overrides[get_current_user] = build_current_user_dependency(
        "http://auth-service.invalid/.well-known/jwks.json"
    )
    try:
        response = await client.post(
            "/api/v1/labs", json={"name": "No Auth Labs", "city": "Chennai"}
        )
        assert response.status_code == 401
    finally:
        app.dependency_overrides[get_current_user] = original_override
