"""Request/response Pydantic schemas for the `/api/v1/recommendations` resource. Kept separate
from `domain/models.py` (the framework-free entity) so the wire shape can evolve independently of
the domain type.

`ContextType` / `ItemType` narrow the domain's plain `str` fields down to the closed set of
values from the ERD (see
docs/architecture/10-database-schema.md#recommendation-service-recommendation_db-pgvector-enabled)
— enforced here, at the edge, rather than in the domain/infra layers.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from recommendation_service.domain.models import RecommendationEvent, RecommendationItem

ContextType = Literal["post_booking", "search", "proactive"]
ItemType = Literal["doctor", "lab_package", "insurance"]


class RecommendationItemCreate(BaseModel):
    item_type: ItemType
    item_ref: UUID
    score: float = Field(..., ge=0.0, examples=[0.87])


class CreateRecommendationRequest(BaseModel):
    """Seeding/testing shape: persists an event + its items exactly as given. Real generation
    logic that decides *what* to recommend lands in Milestone 4 — see
    `recommendation_service.domain.services.create_recommendation_event`.
    """

    user_id: UUID
    context_type: ContextType
    items: list[RecommendationItemCreate] = Field(..., min_length=1)


class RecommendationItemResponse(BaseModel):
    id: UUID
    recommendation_event_id: UUID
    item_type: str
    item_ref: UUID
    score: float

    @classmethod
    def from_domain(cls, item: RecommendationItem) -> RecommendationItemResponse:
        return cls(
            id=item.id,
            recommendation_event_id=item.recommendation_event_id,
            item_type=item.item_type,
            item_ref=item.item_ref,
            score=item.score,
        )


class RecommendationEventResponse(BaseModel):
    id: UUID
    user_id: UUID
    context_type: str
    created_at: datetime

    @classmethod
    def from_domain(cls, event: RecommendationEvent) -> RecommendationEventResponse:
        return cls(
            id=event.id,
            user_id=event.user_id,
            context_type=event.context_type,
            created_at=event.created_at,
        )


class CreateRecommendationResponse(BaseModel):
    event: RecommendationEventResponse
    items: list[RecommendationItemResponse]
