"""SQLAlchemy implementation of `domain.repository.NotificationRepository`, plus the thin
ORM-model <-> domain-model mapping function referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from notification_service.domain.models import Notification
from notification_service.infra.db.models import NotificationModel


def _to_domain(model: NotificationModel) -> Notification:
    return Notification(
        id=model.id,
        channel=model.channel,
        recipient_ref=model.recipient_ref,
        template_id=model.template_id,
        status=model.status,
        created_at=model.created_at,
    )


class SqlAlchemyNotificationRepository:
    """Implements `notification_service.domain.repository.NotificationRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, *, channel: str, recipient_ref: str, template_id: str) -> Notification:
        model = NotificationModel(
            channel=channel, recipient_ref=recipient_ref, template_id=template_id
        )
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return _to_domain(model)

    async def update_status(self, notification_id: UUID, status: str) -> Notification:
        result = await self._session.execute(
            select(NotificationModel).where(NotificationModel.id == notification_id)
        )
        model = result.scalar_one()
        model.status = status
        await self._session.commit()
        await self._session.refresh(model)
        return _to_domain(model)

    async def get_by_id(self, notification_id: UUID) -> Notification | None:
        result = await self._session.execute(
            select(NotificationModel).where(NotificationModel.id == notification_id)
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model is not None else None
