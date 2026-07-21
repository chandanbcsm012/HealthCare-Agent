"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class User(BaseModel):
    """A registered platform user (patient, family admin, or dependent).

    RBAC roles and JWT issuance are not yet part of this entity — Milestone 1 adds a `roles`
    relationship and session/refresh-token handling on top of this table.
    """

    id: UUID
    phone_number: str
    email: str | None = None
    family_id: str | None = None
    created_at: datetime
