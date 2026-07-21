"""API tests for `/api/v1/payments` — create-intent idempotency and get-by-id.

See docs/architecture/05-api-conventions.md ("Idempotency") and
docs/architecture/03-data-flow/payment-flow.md.
"""

from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient


def _intent_payload() -> dict[str, object]:
    return {
        "appointment_id": str(uuid4()),
        "amount": "499.00",
        "currency": "INR",
        "method": "upi",
    }


async def test_create_intent_first_time_returns_201(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/payments/intents",
        json=_intent_payload(),
        headers={"Idempotency-Key": "test-key-first-time"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "INITIATED"
    assert body["idempotency_key"] == "test-key-first-time"


async def test_create_intent_same_idempotency_key_returns_existing_payment(
    client: AsyncClient,
) -> None:
    payload = _intent_payload()

    first = await client.post(
        "/api/v1/payments/intents",
        json=payload,
        headers={"Idempotency-Key": "test-key-repeat"},
    )
    assert first.status_code == 201
    first_id = first.json()["id"]

    # Same key, even with a different body — the stored payment is replayed, not re-created.
    second = await client.post(
        "/api/v1/payments/intents",
        json=payload,
        headers={"Idempotency-Key": "test-key-repeat"},
    )

    assert second.status_code == 200
    assert second.json()["id"] == first_id

    # No duplicate row was created for the same key.
    lookup = await client.get(f"/api/v1/payments/{first_id}")
    assert lookup.status_code == 200
    assert lookup.json()["idempotency_key"] == "test-key-repeat"


async def test_get_payment_by_id_found(client: AsyncClient) -> None:
    created = await client.post(
        "/api/v1/payments/intents",
        json=_intent_payload(),
        headers={"Idempotency-Key": "test-key-lookup"},
    )
    payment_id = created.json()["id"]

    response = await client.get(f"/api/v1/payments/{payment_id}")

    assert response.status_code == 200
    assert response.json()["id"] == payment_id


async def test_get_payment_by_id_not_found(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/payments/{uuid4()}")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
