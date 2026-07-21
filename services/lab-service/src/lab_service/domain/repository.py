"""Domain-defined repository port. `infra.db.repository.SqlAlchemyLabCenterRepository`
implements this Protocol; `domain` never imports from `infra` (dependency direction in
docs/architecture/08-backend-architecture.md)."""

from __future__ import annotations

from typing import Protocol

from shared_py.pagination import PageParams

from lab_service.domain.models import LabCenter


class LabCenterRepository(Protocol):
    async def create(self, lab_center: LabCenter) -> LabCenter: ...

    async def list(
        self, params: PageParams, *, city: str | None = None
    ) -> tuple[list[LabCenter], int]: ...

    async def exists_by_name_and_city(self, *, name: str, city: str) -> bool: ...
