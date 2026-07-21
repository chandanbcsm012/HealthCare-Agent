"""Unit test for the consumer's event-handling function, in isolation from Kafka.

Builds an `EventEnvelope[AppointmentBookedPayload]` in memory, serializes it exactly as
`shared_py.events.EventConsumer` would hand raw bytes to a handler, and calls
`handle_appointment_booked` directly against a real (testcontainers) Postgres session — no broker
involved. See notification_service/consumer.py for why the handler is a standalone function.
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from notification_service.consumer import AppointmentBookedPayload, handle_appointment_booked
from notification_service.infra.db.models import NotificationModel
from shared_py.events import EventEnvelope
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def test_handle_appointment_booked_creates_sent_notification(session: AsyncSession) -> None:
    patient_id = uuid4()
    payload = AppointmentBookedPayload(
        appointment_id=uuid4(),
        patient_id=patient_id,
        family_member_id=None,
        doctor_id=uuid4(),
        lab_id=None,
        service_type="doctor",
        scheduled_at=datetime.now(UTC),
        location="Apollo Clinic, Bengaluru",
        status="booked",
    )
    envelope = EventEnvelope[AppointmentBookedPayload](
        event_type="healthcare.appointment.booked.v1",
        producer="appointment-service",
        payload=payload,
    )
    raw_value = envelope.model_dump_json().encode("utf-8")

    await handle_appointment_booked(raw_value, session)

    result = await session.execute(select(NotificationModel))
    notifications = result.scalars().all()

    assert len(notifications) == 1
    notification = notifications[0]
    assert notification.channel == "email"
    assert notification.recipient_ref == str(patient_id)
    assert notification.template_id == "appointment_booked"
    assert notification.status == "SENT"
