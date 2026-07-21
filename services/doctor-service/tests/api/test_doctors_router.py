"""API-level tests for the doctors router (FastAPI `AsyncClient` over ASGI, real Postgres via
Testcontainers). Auth is exercised via `app.dependency_overrides` (see conftest.py) rather than a
real JWT, per docs/architecture/05-api-conventions.md — Auth Service's JWKS is Milestone 1."""

from __future__ import annotations

import pytest
from doctor_service.api.v1.doctors_router import get_current_user
from fastapi import FastAPI
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_then_list_doctor(client: AsyncClient) -> None:
    payload = {
        "name": "Dr. Asha Rao",
        "specialty": "cardiology",
        "gender": "female",
        "city": "bengaluru",
        "rating": 4.8,
    }

    create_response = await client.post("/api/v1/doctors", json=payload)
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == payload["name"]
    assert created["specialty"] == payload["specialty"]
    assert "id" in created

    list_response = await client.get("/api/v1/doctors")
    assert list_response.status_code == 200
    body = list_response.json()
    assert body["page"] == 1
    assert body["size"] == 20
    assert body["total"] >= 1
    assert any(d["id"] == created["id"] for d in body["items"])


@pytest.mark.asyncio
async def test_list_filters_by_specialty_and_city(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/doctors",
        json={"name": "Dr. A", "specialty": "dermatology", "gender": "male", "city": "mumbai"},
    )
    await client.post(
        "/api/v1/doctors",
        json={"name": "Dr. B", "specialty": "dermatology", "gender": "female", "city": "delhi"},
    )
    await client.post(
        "/api/v1/doctors",
        json={"name": "Dr. C", "specialty": "cardiology", "gender": "male", "city": "mumbai"},
    )

    response = await client.get(
        "/api/v1/doctors", params={"specialty": "dermatology", "city": "mumbai"}
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["name"] == "Dr. A"


@pytest.mark.asyncio
async def test_list_pagination(client: AsyncClient) -> None:
    for i in range(3):
        await client.post(
            "/api/v1/doctors",
            json={
                "name": f"Dr. Page {i}",
                "specialty": "orthopedics",
                "gender": "male",
                "city": "pune",
            },
        )

    response = await client.get(
        "/api/v1/doctors",
        params={"specialty": "orthopedics", "city": "pune", "page": 1, "size": 2},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["size"] == 2
    assert len(body["items"]) == 2
    assert body["total"] == 3
    assert body["total_pages"] == 2


@pytest.mark.asyncio
async def test_list_sort_by_rating_descending(client: AsyncClient) -> None:
    for name, rating in [("Dr. Low", 2.0), ("Dr. High", 4.9), ("Dr. Mid", 3.5)]:
        await client.post(
            "/api/v1/doctors",
            json={
                "name": name,
                "specialty": "pediatrics",
                "gender": "female",
                "city": "jaipur",
                "rating": rating,
            },
        )

    response = await client.get(
        "/api/v1/doctors",
        params={"specialty": "pediatrics", "city": "jaipur", "sort": "-rating"},
    )

    assert response.status_code == 200
    names = [d["name"] for d in response.json()["items"]]
    assert names == ["Dr. High", "Dr. Mid", "Dr. Low"]


@pytest.mark.asyncio
async def test_create_doctor_requires_auth(client: AsyncClient, app: FastAPI) -> None:
    app.dependency_overrides.pop(get_current_user, None)

    response = await client.post(
        "/api/v1/doctors",
        json={"name": "Dr. Unauth", "specialty": "gp", "gender": "male", "city": "chennai"},
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_doctor_rejects_invalid_payload(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/doctors",
        json={"name": "", "specialty": "gp", "gender": "male", "city": "chennai"},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_FAILED"
