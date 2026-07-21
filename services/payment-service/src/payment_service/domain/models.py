"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class Payment(BaseModel):
    """A single payment intent/transaction against one appointment.

    Milestone 0: `status` is a free-form string driven entirely by this service (always
    `INITIATED` on creation, no gateway callback wired up yet). Milestone 2 adds real
    `COMPLETED`/`FAILED` transitions driven by gateway webhooks, plus `Refund`/`Invoice` domain
    entities linked to this one — see docs/architecture/03-data-flow/payment-flow.md.
    """

    id: UUID
    appointment_id: UUID
    amount: Decimal
    currency: str = "INR"
    method: str
    status: str = "INITIATED"
    idempotency_key: str | None = None
    created_at: datetime
