"""Plain, framework-free domain entities — separate from `infra/db/models.py` (the SQLAlchemy
ORM mapping). See docs/architecture/08-backend-architecture.md ("Why domain models != ORM
models").
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Conversation:
    id: UUID
    user_id: UUID
    created_at: datetime


@dataclass(frozen=True, slots=True)
class Message:
    id: UUID
    conversation_id: UUID
    role: str
    content: str
    created_at: datetime
