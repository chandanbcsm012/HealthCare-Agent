"""Use-case orchestration (the "application layer"). Framework-free: routers call these
functions and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from uuid import UUID

from shared_py.errors import NotFoundError
from shared_py.logging import get_logger

from notification_service.domain.models import Notification
from notification_service.domain.repository import NotificationRepository

logger = get_logger()


async def create_and_send_notification(
    repository: NotificationRepository,
    *,
    channel: str,
    recipient_ref: str,
    template_id: str,
) -> Notification:
    """Create a notification record and immediately mark it "SENT".

    Milestone 0 stub: no real SendGrid/Twilio/WhatsApp Business API call is made here — this just
    logs the "send" and flips the status, so the rest of the platform (API contract, DB schema,
    event consumption) can be built and integrated against today. Milestone 2 replaces this body
    with a real per-channel provider call, failure handling, and a "FAILED" status path feeding
    `healthcare.notification.delivery-failed.v1`.
    """
    notification = await repository.create(
        channel=channel, recipient_ref=recipient_ref, template_id=template_id
    )
    logger.info(
        "notification_send_stub",
        notification_id=str(notification.id),
        channel=channel,
        recipient_ref=recipient_ref,
        template_id=template_id,
    )
    return await repository.update_status(notification.id, "SENT")


async def get_notification(
    repository: NotificationRepository, notification_id: UUID
) -> Notification:
    notification = await repository.get_by_id(notification_id)
    if notification is None:
        raise NotFoundError(
            f"Notification {notification_id} not found",
            details={"notification_id": str(notification_id)},
        )
    return notification
