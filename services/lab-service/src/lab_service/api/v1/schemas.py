"""Request/response Pydantic schemas for the `/api/v1/labs` resource. Kept separate from
`domain.models.LabCenter` so the wire shape can evolve independently of the domain entity."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class LabCenterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    city: str = Field(..., min_length=1, max_length=255)
    home_collection_available: bool = False


class LabCenterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    city: str
    home_collection_available: bool
    created_at: datetime
