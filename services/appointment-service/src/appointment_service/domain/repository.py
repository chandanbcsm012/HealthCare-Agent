"""Repository Protocol the domain layer depends on; `infra/db/repository.py` implements it against
SQLAlchemy. Keeping the Protocol here (not in `infra`) is what lets `domain/services.py` stay
unit-testable without a database — see docs/architecture/08-backend-architecture.md
("Dependency direction").
"""

from __future__ import annotations

from datetime import datetime
from typing import Protocol
from uuid import UUID

from appointment_service.domain.models import Appointment


class AppointmentRepository(Protocol):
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
        """Insert a new appointment row.

        Raises `appointment_service.domain.exceptions.DuplicateIdempotencyKeyError` if
        `idempotency_key` is not `None` and a row with that key already exists (a unique-constraint
        violation at the DB level) — callers should treat this as "someone else just created it,
        go read it", not as a hard failure.
        """
        ...

    async def get_by_id(self, appointment_id: UUID) -> Appointment | None: ...

    async def get_by_idempotency_key(self, idempotency_key: str) -> Appointment | None: ...
