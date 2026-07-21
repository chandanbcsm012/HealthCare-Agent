"""Pydantic request/response schemas for the doctors resource (`api` layer only — never imported
by `domain/`)."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class DoctorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    specialty: str = Field(min_length=1, max_length=255)
    gender: str = Field(min_length=1, max_length=32)
    city: str = Field(min_length=1, max_length=255)
    rating: float = Field(default=0.0, ge=0, le=5)


class DoctorOut(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    name: str
    specialty: str
    gender: str
    city: str
    rating: float
