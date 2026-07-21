"""`POST /api/v1/notifications` + `GET /api/v1/notifications/{id}` — see
docs/architecture/05-api-conventions.md for the error envelope shape.
"""

from __future__ import annotations

from uuid import uuid4

from httpx import AsyncClient


async def test_create_notification_returns_201_and_marks_sent(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/notifications",
        json={
            "channel": "email",
            "recipient_ref": "patient-123",
            "template_id": "appointment_booked",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["channel"] == "email"
    assert body["recipient_ref"] == "patient-123"
    assert body["template_id"] == "appointment_booked"
    # Milestone 0 stub: the "send" is synchronous and always succeeds.
    assert body["status"] == "SENT"
    assert "id" in body
    assert "created_at" in body


async def test_get_notification_after_create_returns_same_record(client: AsyncClient) -> None:
    create_response = await client.post(
        "/api/v1/notifications",
        json={
            "channel": "sms",
            "recipient_ref": "patient-456",
            "template_id": "appointment_reminder",
        },
    )
    notification_id = create_response.json()["id"]

    get_response = await client.get(f"/api/v1/notifications/{notification_id}")

    assert get_response.status_code == 200
    body = get_response.json()
    assert body["id"] == notification_id
    assert body["channel"] == "sms"
    assert body["status"] == "SENT"


async def test_get_unknown_notification_returns_404_envelope(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/notifications/{uuid4()}")

    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert "trace_id" in body["error"]
