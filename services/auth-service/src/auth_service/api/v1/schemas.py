"""Request/response Pydantic schemas for the `/api/v1/users` resource. Kept separate from
`domain/models.py` (the framework-free entity) so the wire shape can evolve independently of the
domain type.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from auth_service.domain.models import User


class RegisterUserRequest(BaseModel):
    phone_number: str = Field(..., min_length=1, max_length=32, examples=["+919876543210"])
    email: str | None = Field(default=None, max_length=255)
    family_id: str | None = Field(default=None, max_length=64)


class UserResponse(BaseModel):
    id: UUID
    phone_number: str
    email: str | None
    family_id: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> UserResponse:
        return cls(
            id=user.id,
            phone_number=user.phone_number,
            email=user.email,
            family_id=user.family_id,
            created_at=user.created_at,
        )
