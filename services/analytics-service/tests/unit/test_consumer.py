"""Unit test for the Kafka consumer's handler function in isolation: construct an
`EventEnvelope[AppointmentBookedPayload]`, serialize it the same way `EventConsumer.run` would
hand raw bytes to the handler, call `handle_appointment_booked` directly (no broker, no
`EventConsumer`), and assert the resulting `BookingFact` row.

Still needs a real Postgres (via the `session`/`app` fixtures, ultimately
`shared_py.testing.postgres_container`) because the handler writes to the database — only the
Kafka transport is skipped.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from analytics_service.consumer import AppointmentBookedPayload, handle_appointment_booked
from analytics_service.infra.db.models import BookingFactModel
from fastapi import FastAPI
from shared_py.events import EventEnvelope
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def test_handle_appointment_booked_upserts_booking_fact(
    app: FastAPI, session: AsyncSession
) -> None:
    appointment_id = uuid.uuid4()
    envelope = EventEnvelope[AppointmentBookedPayload](
        event_type="appointment.booked",
        producer="appointment-service",
        payload=AppointmentBookedPayload(
            appointment_id=appointment_id,
            patient_id=uuid.uuid4(),
            service_type="doctor-consultation",
            scheduled_at=datetime(2026, 7, 21, 10, 30, tzinfo=UTC),
            status="confirmed",
        ),
    )
    raw_message = envelope.model_dump_json().encode("utf-8")

    await handle_appointment_booked(raw_message)

    result = await session.execute(
        select(BookingFactModel).where(BookingFactModel.appointment_id == appointment_id)
    )
    fact = result.scalar_one()
    assert fact.status == "booked"
    assert fact.booking_date.isoformat() == "2026-07-21"
    assert fact.service_type == "doctor-consultation"
    assert fact.revenue == 0


async def test_handle_appointment_booked_is_idempotent_on_redelivery(
    app: FastAPI, session: AsyncSession
) -> None:
    """Kafka delivery is at-least-once; a re-delivered event for the same `appointment_id` must
    upsert in place, not raise a duplicate-key error."""
    appointment_id = uuid.uuid4()

    def _make_envelope(status: str) -> EventEnvelope[AppointmentBookedPayload]:
        return EventEnvelope[AppointmentBookedPayload](
            event_type="appointment.booked",
            producer="appointment-service",
            payload=AppointmentBookedPayload(
                appointment_id=appointment_id,
                patient_id=uuid.uuid4(),
                service_type="lab-test",
                scheduled_at=datetime(2026, 7, 21, 9, 0, tzinfo=UTC),
                status=status,
            ),
        )

    await handle_appointment_booked(_make_envelope("confirmed").model_dump_json().encode("utf-8"))
    await handle_appointment_booked(_make_envelope("confirmed").model_dump_json().encode("utf-8"))

    result = await session.execute(
        select(BookingFactModel).where(BookingFactModel.appointment_id == appointment_id)
    )
    facts = result.scalars().all()
    assert len(facts) == 1
