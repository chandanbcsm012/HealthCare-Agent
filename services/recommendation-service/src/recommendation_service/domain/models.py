"""Framework-free domain entities. Kept separate from `infra/db/models.py` (the SQLAlchemy ORM
mapping) so business logic never depends on a database session — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models").

`context_type` / `item_type` are plain `str` here (the ERD in
docs/architecture/10-database-schema.md#recommendation-service-recommendation_db-pgvector-enabled
just calls them "string") — the API layer (`api/v1/schemas.py`) is where the closed set of
allowed values ("post_booking"/"search"/"proactive", "doctor"/"lab_package"/"insurance") is
enforced via `Literal`, so a future new value only requires a schema change, not a domain/infra
one.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class RecommendationEvent(BaseModel):
    """One "recommendation moment" — e.g. the set of suggestions shown right after a booking, or
    in response to a search. Real generation logic (calling doctor-service/lab-service/
    appointment-service or an LLM to decide *what* to recommend) lands in Milestone 4; this
    entity only models the persisted record of an event having happened.
    """

    id: UUID
    user_id: UUID
    context_type: str
    created_at: datetime


class RecommendationItem(BaseModel):
    """A single recommended item (a doctor, lab package, or insurance product) produced as part
    of a `RecommendationEvent`, with a relevance `score`."""

    id: UUID
    recommendation_event_id: UUID
    item_type: str
    item_ref: UUID
    score: float


class NewRecommendationItem(BaseModel):
    """Input shape for creating a `RecommendationItem` before it has an `id` / event FK assigned
    — used by `domain.services.create_recommendation_event` and the repository it calls."""

    item_type: str
    item_ref: UUID
    score: float
