"""API tests for `POST /api/v1/appointments` and `GET /api/v1/appointments/{id}` against the real
app + a real (Testcontainers) Postgres, auth dependency overridden with a fake `TokenClaims` (see
tests/conftest.py). The idempotency test is the one piece of real business logic in this
skeleton — see docs/architecture/05-api-conventions.md ("Idempotency") and
appointment_service.domain.services.create_appointment.
"""

from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient

VALID_BODY = {
    "patient_id": str(uuid4()),
    "family_member_id": None,
    "service_type": "doctor",
    "provider_id": str(uuid4()),
    "scheduled_at": "2026-08-01T10:00:00Z",
}


async def test_create_appointment_returns_201_on_first_call(client: AsyncClient) -> None:
    response = await client.post("/api/v1/appointments", json=VALID_BODY)

    assert response.status_code == 201
    body = response.json()
    assert body["patient_id"] == VALID_BODY["patient_id"]
    assert body["provider_id"] == VALID_BODY["provider_id"]
    assert body["service_type"] == "doctor"
    assert body["status"] == "PENDING_PAYMENT"
    assert "id" in body


async def test_create_appointment_replays_same_row_for_repeated_idempotency_key(
    client: AsyncClient,
) -> None:
    idempotency_key = str(uuid4())
    body = {**VALID_BODY, "patient_id": str(uuid4())}

    first = await client.post(
        "/api/v1/appointments", json=body, headers={"Idempotency-Key": idempotency_key}
    )
    assert first.status_code == 201
    first_id = first.json()["id"]

    second = await client.post(
        "/api/v1/appointments", json=body, headers={"Idempotency-Key": idempotency_key}
    )

    # Real idempotency: same appointment id back, 200 (not a new 201), no duplicate row created.
    assert second.status_code == 200
    assert second.json()["id"] == first_id


async def test_create_appointment_without_idempotency_key_creates_distinct_rows(
    client: AsyncClient,
) -> None:
    body = {**VALID_BODY, "patient_id": str(uuid4())}

    first = await client.post("/api/v1/appointments", json=body)
    second = await client.post("/api/v1/appointments", json=body)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]


async def test_get_appointment_by_id_found(client: AsyncClient) -> None:
    body = {**VALID_BODY, "patient_id": str(uuid4())}
    created = await client.post("/api/v1/appointments", json=body)
    appointment_id = created.json()["id"]

    response = await client.get(f"/api/v1/appointments/{appointment_id}")

    assert response.status_code == 200
    assert response.json()["id"] == appointment_id


async def test_get_appointment_by_id_not_found(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/appointments/{uuid4()}")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
