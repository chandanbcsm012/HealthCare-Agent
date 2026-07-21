"""Domain-logic unit tests: no DB, no FastAPI — a fake in-memory repository stands in for
`SqlAlchemyLabCenterRepository`, since `LabCenterService` only depends on the
`LabCenterRepository` Protocol (docs/architecture/08-backend-architecture.md#dependency-direction).
"""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from lab_service.domain.exceptions import DuplicateLabCenterError
from lab_service.domain.models import LabCenter
from lab_service.domain.services import LabCenterService
from shared_py.pagination import PageParams


class FakeLabCenterRepository:
    def __init__(self) -> None:
        self._rows: list[LabCenter] = []

    async def create(self, lab_center: LabCenter) -> LabCenter:
        self._rows.append(lab_center)
        return lab_center

    async def list(
        self, params: PageParams, *, city: str | None = None
    ) -> tuple[list[LabCenter], int]:
        rows = [row for row in self._rows if city is None or row.city == city]
        start = params.offset
        end = start + params.size
        return rows[start:end], len(rows)

    async def exists_by_name_and_city(self, *, name: str, city: str) -> bool:
        return any(row.name == name and row.city == city for row in self._rows)


@pytest.fixture
def repository() -> FakeLabCenterRepository:
    return FakeLabCenterRepository()


async def test_create_lab_center_persists_via_repository(
    repository: FakeLabCenterRepository,
) -> None:
    service = LabCenterService(repository)

    lab_center = await service.create_lab_center(
        name="Apollo Diagnostics", city="Bengaluru", home_collection_available=True
    )

    assert lab_center.name == "Apollo Diagnostics"
    assert lab_center.city == "Bengaluru"
    assert lab_center.home_collection_available is True
    assert repository._rows == [lab_center]


async def test_create_duplicate_lab_center_raises(repository: FakeLabCenterRepository) -> None:
    repository._rows.append(
        LabCenter(
            id=uuid4(),
            name="Metropolis Labs",
            city="Pune",
            home_collection_available=False,
            created_at=datetime.now(UTC),
        )
    )
    service = LabCenterService(repository)

    with pytest.raises(DuplicateLabCenterError):
        await service.create_lab_center(
            name="Metropolis Labs", city="Pune", home_collection_available=False
        )


async def test_list_lab_centers_paginates_and_filters_by_city(
    repository: FakeLabCenterRepository,
) -> None:
    service = LabCenterService(repository)
    for city in ("Mumbai", "Mumbai", "Delhi"):
        await service.create_lab_center(
            name=f"Lab {uuid4()}", city=city, home_collection_available=False
        )

    page = await service.list_lab_centers(PageParams(page=1, size=20), city="Mumbai")

    assert page.total == 2
    assert all(item.city == "Mumbai" for item in page.items)
