"""Use-case orchestration (the "application layer"). Depends only on the domain-defined
`LabCenterRepository` Protocol, never on a concrete SQLAlchemy implementation, so it's unit
testable with an in-memory fake repository."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

from shared_py.pagination import Page, PageParams

from lab_service.domain.exceptions import DuplicateLabCenterError
from lab_service.domain.models import LabCenter
from lab_service.domain.repository import LabCenterRepository


class LabCenterService:
    def __init__(self, repository: LabCenterRepository) -> None:
        self._repository = repository

    async def list_lab_centers(
        self, params: PageParams, *, city: str | None = None
    ) -> Page[LabCenter]:
        items, total = await self._repository.list(params, city=city)
        return Page.create(items, total=total, params=params)

    async def create_lab_center(
        self, *, name: str, city: str, home_collection_available: bool
    ) -> LabCenter:
        if await self._repository.exists_by_name_and_city(name=name, city=city):
            raise DuplicateLabCenterError(
                f"A lab center named '{name}' already exists in {city}",
                details={"name": name, "city": city},
            )
        lab_center = LabCenter(
            id=uuid4(),
            name=name,
            city=city,
            home_collection_available=home_collection_available,
            created_at=datetime.now(UTC),
        )
        return await self._repository.create(lab_center)
