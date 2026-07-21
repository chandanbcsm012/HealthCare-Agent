"""Request/response Pydantic schemas for the `/api/v1/notifications` resource. Kept separate
from `domain/models.py` (the framework-free entity) so the wire shape can evolve independently of
the domain type.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from notification_service.domain.models import Notification


class CreateNotificationRequest(BaseModel):
    channel: str = Field(
        ..., min_length=1, max_length=32, examples=["email", "sms", "whatsapp", "push"]
    )
    recipient_ref: str = Field(..., min_length=1, max_length=255, examples=["patient-123"])
    template_id: str = Field(..., min_length=1, max_length=128, examples=["appointment_booked"])


class NotificationResponse(BaseModel):
    id: UUID
    channel: str
    recipient_ref: str
    template_id: str
    status: str
    created_at: datetime

    @classmethod
    def from_domain(cls, notification: Notification) -> NotificationResponse:
        return cls(
            id=notification.id,
            channel=notification.channel,
            recipient_ref=notification.recipient_ref,
            template_id=notification.template_id,
            status=notification.status,
            created_at=notification.created_at,
        )
