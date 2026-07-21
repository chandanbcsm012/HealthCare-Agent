"""Repository Protocol the domain layer depends on; `infra/db/repository.py` implements it
against SQLAlchemy. Keeping the Protocol here (not in `infra`) is what lets `domain/services.py`
stay unit-testable without a database — see docs/architecture/08-backend-architecture.md
("Dependency direction").
"""

from __future__ import annotations

from typing import Any, Protocol
from uuid import UUID

from admin_portal_service.domain.models import OnboardingRequest


class OnboardingRequestRepository(Protocol):
    async def create(
        self, *, entity_type: str, submitted_data: dict[str, Any]
    ) -> OnboardingRequest: ...

    async def get_by_id(self, request_id: UUID) -> OnboardingRequest | None: ...
