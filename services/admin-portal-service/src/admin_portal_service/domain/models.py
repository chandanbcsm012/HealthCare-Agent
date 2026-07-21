"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class OnboardingRequest(BaseModel):
    """A hospital/doctor/lab onboarding submission awaiting platform-admin review.

    Milestone 0 only tracks the submission itself (`status` starts and stays at `SUBMITTED`).
    Approval/rejection transitions, `onboarding_documents`, and the downstream calls to
    doctor-service/lab-service that actually provision the entity land in Milestone 4 — see
    docs/architecture/10-database-schema.md#admin-portal-service-admin_db.
    """

    id: UUID
    entity_type: str
    status: str
    submitted_data: dict[str, Any]
    created_at: datetime
