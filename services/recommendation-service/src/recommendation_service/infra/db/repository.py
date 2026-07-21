"""SQLAlchemy implementation of `domain.repository.RecommendationRepository`, plus the thin
ORM-model <-> domain-model mapping functions referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from recommendation_service.domain.models import (
    NewRecommendationItem,
    RecommendationEvent,
    RecommendationItem,
)
from recommendation_service.infra.db.models import (
    RecommendationEventModel,
    RecommendationItemModel,
)


def _event_to_domain(model: RecommendationEventModel) -> RecommendationEvent:
    return RecommendationEvent(
        id=model.id,
        user_id=model.user_id,
        context_type=model.context_type,
        created_at=model.created_at,
    )


def _item_to_domain(model: RecommendationItemModel) -> RecommendationItem:
    return RecommendationItem(
        id=model.id,
        recommendation_event_id=model.recommendation_event_id,
        item_type=model.item_type,
        item_ref=model.item_ref,
        score=model.score,
    )


class SqlAlchemyRecommendationRepository:
    """Implements `recommendation_service.domain.repository.RecommendationRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_event_with_items(
        self,
        *,
        user_id: UUID,
        context_type: str,
        items: list[NewRecommendationItem],
    ) -> tuple[RecommendationEvent, list[RecommendationItem]]:
        event_model = RecommendationEventModel(
            user_id=user_id,
            context_type=context_type,
            items=[
                RecommendationItemModel(
                    item_type=item.item_type, item_ref=item.item_ref, score=item.score
                )
                for item in items
            ],
        )
        self._session.add(event_model)
        await self._session.commit()
        await self._session.refresh(event_model, attribute_names=["items"])

        return _event_to_domain(event_model), [_item_to_domain(m) for m in event_model.items]

    async def get_latest_for_user(
        self, user_id: UUID
    ) -> tuple[RecommendationEvent | None, list[RecommendationItem]]:
        result = await self._session.execute(
            select(RecommendationEventModel)
            .where(RecommendationEventModel.user_id == user_id)
            .order_by(RecommendationEventModel.created_at.desc())
            .limit(1)
        )
        event_model = result.scalar_one_or_none()
        if event_model is None:
            return None, []

        items_result = await self._session.execute(
            select(RecommendationItemModel)
            .where(RecommendationItemModel.recommendation_event_id == event_model.id)
            .order_by(RecommendationItemModel.score.desc())
        )
        item_models = items_result.scalars().all()
        return _event_to_domain(event_model), [_item_to_domain(m) for m in item_models]
