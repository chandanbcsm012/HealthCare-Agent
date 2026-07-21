"""Use-case orchestration (the "application layer"). Framework-free: routers call these functions
and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from shared_py.errors import NotFoundError

from appointment_service.domain.exceptions import DuplicateIdempotencyKeyError
from appointment_service.domain.models import Appointment
from appointment_service.domain.repository import AppointmentRepository


async def create_appointment(
    repository: AppointmentRepository,
    *,
    patient_id: UUID,
    family_member_id: UUID | None,
    service_type: str,
    provider_id: UUID,
    scheduled_at: datetime,
    idempotency_key: str | None,
) -> tuple[Appointment, bool]:
    """Create an appointment, or replay the existing one if `idempotency_key` was already used.

    Returns `(appointment, created)`. `created=False` means an existing row already carried this
    idempotency key — the router should respond `200 OK` with that row rather than creating a
    duplicate. `created=True` means a fresh row was inserted — the router should respond `201`.

    Two requests racing on the same brand-new key are both handled correctly: the first to reach
    the pre-check finds nothing and proceeds to insert; the second may also find nothing (if it
    reads before the first commits) and also attempt to insert, but loses the DB's unique-constraint
    race. That failure surfaces here as `DuplicateIdempotencyKeyError`, which is caught below by
    re-reading the row the *other* request just committed and returning it with `created=False` —
    so the caller never sees a duplicate and never sees the DB error.
    """
    if idempotency_key is not None:
        existing = await repository.get_by_idempotency_key(idempotency_key)
        if existing is not None:
            return existing, False

    try:
        appointment = await repository.create(
            patient_id=patient_id,
            family_member_id=family_member_id,
            service_type=service_type,
            provider_id=provider_id,
            scheduled_at=scheduled_at,
            idempotency_key=idempotency_key,
        )
    except DuplicateIdempotencyKeyError:
        if idempotency_key is not None:
            existing = await repository.get_by_idempotency_key(idempotency_key)
            if existing is not None:
                return existing, False
        raise

    return appointment, True


async def get_appointment(repository: AppointmentRepository, appointment_id: UUID) -> Appointment:
    appointment = await repository.get_by_id(appointment_id)
    if appointment is None:
        raise NotFoundError(
            f"Appointment {appointment_id} not found",
            details={"appointment_id": str(appointment_id)},
        )
    return appointment
