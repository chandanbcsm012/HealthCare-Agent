"""Repository Protocol that `infra/db/repository.py` implements. Kept in `domain/` (not `infra/`)
so use-case orchestration in `domain/services.py` can depend on this abstraction without importing
SQLAlchemy — see docs/architecture/08-backend-architecture.md ("Dependency direction").
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from recommendation_service.domain.models import (
    NewRecommendationItem,
    RecommendationEvent,
    RecommendationItem,
)


class RecommendationRepository(Protocol):
    async def create_event_with_items(
        self,
        *,
        user_id: UUID,
        context_type: str,
        items: list[NewRecommendationItem],
    ) -> tuple[RecommendationEvent, list[RecommendationItem]]: ...

    async def get_latest_for_user(
        self, user_id: UUID
    ) -> tuple[RecommendationEvent | None, list[RecommendationItem]]: ...
