"""Repository Protocol the domain layer depends on; `infra/db/repository.py` implements it
against SQLAlchemy. Keeping the Protocol here (not in `infra`) is what lets `domain/services.py`
stay unit-testable without a database — see docs/architecture/08-backend-architecture.md
("Dependency direction").
"""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from auth_service.domain.models import User


class UserRepository(Protocol):
    async def create(
        self, *, phone_number: str, email: str | None, family_id: str | None
    ) -> User: ...

    async def get_by_id(self, user_id: UUID) -> User | None: ...
