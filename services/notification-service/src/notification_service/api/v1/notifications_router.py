"""`/api/v1/notifications` — create (stub send) + lookup by id.

Unauthenticated in Milestone 0: this service has no caller-facing auth requirement of its own yet
(see docs/architecture/05-api-conventions.md and the task brief for this milestone — no auth
verification is wired into this service's own routes). Real callers are expected to be other
backend services (or the API gateway) rather than end users directly.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from notification_service.api.v1.schemas import CreateNotificationRequest, NotificationResponse
from notification_service.domain.services import create_and_send_notification, get_notification
from notification_service.infra.db.repository import SqlAlchemyNotificationRepository
from notification_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/notifications", tags=["notifications"])


@router.post("", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
async def create_notification(
    body: CreateNotificationRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> NotificationResponse:
    repository = SqlAlchemyNotificationRepository(session)
    notification = await create_and_send_notification(
        repository,
        channel=body.channel,
        recipient_ref=body.recipient_ref,
        template_id=body.template_id,
    )
    return NotificationResponse.from_domain(notification)


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification_by_id(
    notification_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> NotificationResponse:
    repository = SqlAlchemyNotificationRepository(session)
    notification = await get_notification(repository, notification_id)
    return NotificationResponse.from_domain(notification)
