"""Repository Protocol the domain layer depends on; `infra/db/repository.py` implements it
against SQLAlchemy. Keeping the Protocol here (not in `infra`) is what lets `domain/services.py`
stay unit-testable without a database — see docs/architecture/08-backend-architecture.md
("Dependency direction").
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from notification_service.domain.models import Notification


class NotificationRepository(Protocol):
    async def create(
        self, *, channel: str, recipient_ref: str, template_id: str
    ) -> Notification: ...

    async def update_status(self, notification_id: UUID, status: str) -> Notification: ...

    async def get_by_id(self, notification_id: UUID) -> Notification | None: ...
