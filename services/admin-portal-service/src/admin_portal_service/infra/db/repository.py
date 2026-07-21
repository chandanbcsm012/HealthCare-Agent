"""SQLAlchemy implementation of `domain.repository.OnboardingRequestRepository`, plus the thin
ORM-model <-> domain-model mapping function referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from admin_portal_service.domain.models import OnboardingRequest
from admin_portal_service.infra.db.models import OnboardingRequestModel


def _to_domain(model: OnboardingRequestModel) -> OnboardingRequest:
    return OnboardingRequest(
        id=model.id,
        entity_type=model.entity_type,
        status=model.status,
        submitted_data=model.submitted_data,
        created_at=model.created_at,
    )


class SqlAlchemyOnboardingRequestRepository:
    """Implements `admin_portal_service.domain.repository.OnboardingRequestRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self, *, entity_type: str, submitted_data: dict[str, Any]
    ) -> OnboardingRequest:
        model = OnboardingRequestModel(entity_type=entity_type, submitted_data=submitted_data)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return _to_domain(model)

    async def get_by_id(self, request_id: UUID) -> OnboardingRequest | None:
        result = await self._session.execute(
            select(OnboardingRequestModel).where(OnboardingRequestModel.id == request_id)
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model is not None else None
