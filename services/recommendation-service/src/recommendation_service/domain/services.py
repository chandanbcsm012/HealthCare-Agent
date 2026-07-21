"""Use-case orchestration (the "application layer"). Framework-free: routers call these
functions and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from uuid import UUID

from recommendation_service.domain.models import (
    NewRecommendationItem,
    RecommendationEvent,
    RecommendationItem,
)
from recommendation_service.domain.repository import RecommendationRepository


async def create_recommendation_event(
    repository: RecommendationRepository,
    *,
    user_id: UUID,
    context_type: str,
    items: list[NewRecommendationItem],
) -> tuple[RecommendationEvent, list[RecommendationItem]]:
    """Persist a recommendation event + its items exactly as given.

    Real generation logic — deciding *what* to recommend by calling doctor-service/lab-service/
    appointment-service or an LLM — is explicitly out of scope for Milestone 0 (lands in
    Milestone 4). This use case exists so the schema/API shape can be exercised end-to-end (and
    so other services/tests can seed data) ahead of that.
    """
    return await repository.create_event_with_items(
        user_id=user_id, context_type=context_type, items=items
    )


async def get_latest_recommendations(
    repository: RecommendationRepository, user_id: UUID
) -> tuple[RecommendationEvent | None, list[RecommendationItem]]:
    """Returns the items of the most recent `RecommendationEvent` for `user_id`.

    Returns `(None, [])` — not a `NotFoundError` — when the user has no recommendation event yet,
    so the API layer can return an empty `Page` rather than a 404 (a user simply not having
    received recommendations yet is an expected, non-error state).
    """
    return await repository.get_latest_for_user(user_id)
