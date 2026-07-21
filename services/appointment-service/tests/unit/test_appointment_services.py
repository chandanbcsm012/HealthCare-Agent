"""Unit tests for `domain.services.create_appointment` / `get_appointment` — the framework-free
application layer, exercised here against an in-memory fake repository (no DB, no FastAPI), per
docs/architecture/08-backend-architecture.md ("Testing pyramid": unit tests are domain logic, fast,
no I/O). This is the fastest-feedback coverage of the idempotency guarantee described in
docs/architecture/05-api-conventions.md ("Idempotency").
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest
from appointment_service.domain.exceptions import DuplicateIdempotencyKeyError
from appointment_service.domain.models import Appointment
from appointment_service.domain.services import create_appointment, get_appointment
from shared_py.errors import NotFoundError


class FakeAppointmentRepository:
    """In-memory stand-in for `domain.repository.AppointmentRepository`."""

    def __init__(self) -> None:
        self._rows: dict[UUID, Appointment] = {}
        self.create_calls = 0
        # When set, the next `create()` call raises this instead of inserting — simulates losing
        # a unique-constraint race on `idempotency_key` at the DB level.
        self.raise_duplicate_on_next_create = False

    async def create(
        self,
        *,
        patient_id: UUID,
        family_member_id: UUID | None,
        service_type: str,
        provider_id: UUID,
        scheduled_at: datetime,
        idempotency_key: str | None,
    ) -> Appointment:
        self.create_calls += 1
        if self.raise_duplicate_on_next_create:
            self.raise_duplicate_on_next_create = False
            raise DuplicateIdempotencyKeyError("simulated unique-constraint race")

        appointment = Appointment(
            id=uuid4(),
            patient_id=patient_id,
            family_member_id=family_member_id,
            service_type=service_type,
            provider_id=provider_id,
            scheduled_at=scheduled_at,
            status="PENDING_PAYMENT",
            idempotency_key=idempotency_key,
            created_at=datetime.now(UTC),
        )
        self._rows[appointment.id] = appointment
        return appointment

    async def get_by_id(self, appointment_id: UUID) -> Appointment | None:
        return self._rows.get(appointment_id)

    async def get_by_idempotency_key(self, idempotency_key: str) -> Appointment | None:
        for row in self._rows.values():
            if row.idempotency_key == idempotency_key:
                return row
        return None


def _kwargs(idempotency_key: str | None = None) -> dict[str, Any]:
    return {
        "patient_id": uuid4(),
        "family_member_id": None,
        "service_type": "doctor",
        "provider_id": uuid4(),
        "scheduled_at": datetime.now(UTC),
        "idempotency_key": idempotency_key,
    }


async def test_create_appointment_without_idempotency_key_always_creates() -> None:
    repository = FakeAppointmentRepository()

    appointment, created = await create_appointment(repository, **_kwargs())

    assert created is True
    assert repository.create_calls == 1
    assert appointment.status == "PENDING_PAYMENT"


async def test_create_appointment_replays_existing_row_for_repeated_key() -> None:
    repository = FakeAppointmentRepository()
    key = "idem-123"

    first, first_created = await create_appointment(repository, **_kwargs(idempotency_key=key))
    second, second_created = await create_appointment(repository, **_kwargs(idempotency_key=key))

    assert first_created is True
    assert second_created is False
    assert second.id == first.id
    # Only one row was ever inserted, even though create_appointment was called twice.
    assert repository.create_calls == 1


async def test_create_appointment_handles_concurrent_race_on_same_key() -> None:
    """Simulates two requests both missing the pre-check (repository.get_by_idempotency_key
    returns None for both) and racing on the DB insert — the loser must still surface the
    winner's row with created=False, not an error and not a silent duplicate."""
    repository = FakeAppointmentRepository()
    key = "idem-race"
    repository.raise_duplicate_on_next_create = True

    # Seed the "winning" row directly, as if another request committed it a moment ago.
    winner = Appointment(
        id=uuid4(),
        patient_id=uuid4(),
        family_member_id=None,
        service_type="doctor",
        provider_id=uuid4(),
        scheduled_at=datetime.now(UTC),
        status="PENDING_PAYMENT",
        idempotency_key=key,
        created_at=datetime.now(UTC),
    )
    repository._rows[winner.id] = winner

    appointment, created = await create_appointment(repository, **_kwargs(idempotency_key=key))

    assert created is False
    assert appointment.id == winner.id


async def test_get_appointment_found() -> None:
    repository = FakeAppointmentRepository()
    created, _ = await create_appointment(repository, **_kwargs())

    found = await get_appointment(repository, created.id)

    assert found.id == created.id


async def test_get_appointment_not_found_raises() -> None:
    repository = FakeAppointmentRepository()

    with pytest.raises(NotFoundError):
        await get_appointment(repository, uuid4())
