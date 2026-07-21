"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class Notification(BaseModel):
    """A single notification delivery record.

    Milestone 0 has no real provider integration: `channel` is a free-form string (email, sms,
    whatsapp, push) and `status` only ever reaches "PENDING" -> "SENT" via the stub send path in
    `domain/services.py`. Milestone 2 adds a `DeliveryAttempt` child entity (see the ERD in
    docs/architecture/10-database-schema.md#notification-service-notification_db), real per-channel
    retry policy, and a "FAILED" terminal status feeding
    `healthcare.notification.delivery-failed.v1`.
    """

    id: UUID
    channel: str
    recipient_ref: str
    template_id: str
    status: str = "PENDING"
    created_at: datetime
