"""Request/response Pydantic schemas for the `/api/v1/onboarding-requests` resource. Kept
separate from `domain/models.py` (the framework-free entity) so the wire shape can evolve
independently of the domain type.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from admin_portal_service.domain.models import OnboardingRequest

EntityType = Literal["hospital", "doctor", "lab"]


class CreateOnboardingRequestRequest(BaseModel):
    entity_type: EntityType = Field(..., description="Kind of entity being onboarded.")
    submitted_data: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary onboarding form payload; shape is validated per entity_type "
        "starting Milestone 4.",
    )


class OnboardingRequestResponse(BaseModel):
    id: UUID
    entity_type: str
    status: str
    submitted_data: dict[str, Any]
    created_at: datetime

    @classmethod
    def from_domain(cls, request: OnboardingRequest) -> OnboardingRequestResponse:
        return cls(
            id=request.id,
            entity_type=request.entity_type,
            status=request.status,
            submitted_data=request.submitted_data,
            created_at=request.created_at,
        )
