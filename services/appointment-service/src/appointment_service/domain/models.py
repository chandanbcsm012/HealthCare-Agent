"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class Appointment(BaseModel):
    """A booking of a doctor consult or lab test slot.

    Milestone 0 only tracks the row itself plus a bare `status` string (default
    `PENDING_PAYMENT`). Status transitions driven by the booking saga (slot lock, payment
    outcome, expiry sweep, refund) and the `AppointmentStatusHistory` / outbox tables in
    docs/architecture/10-database-schema.md land in Milestone 2.
    """

    id: UUID
    patient_id: UUID
    family_member_id: UUID | None = None
    service_type: str
    provider_id: UUID
    scheduled_at: datetime
    status: str = "PENDING_PAYMENT"
    idempotency_key: str | None = None
    created_at: datetime
