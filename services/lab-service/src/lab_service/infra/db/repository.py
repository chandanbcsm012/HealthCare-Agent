"""Implements `lab_service.domain.repository.LabCenterRepository` against Postgres."""

from __future__ import annotations

from shared_py.pagination import PageParams
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from lab_service.domain.models import LabCenter
from lab_service.infra.db.models import LabCenterORM

_SORTABLE_FIELDS = {"name", "city", "created_at"}


def _to_domain(row: LabCenterORM) -> LabCenter:
    return LabCenter(
        id=row.id,
        name=row.name,
        city=row.city,
        home_collection_available=row.home_collection_available,
        created_at=row.created_at,
    )


class SqlAlchemyLabCenterRepository:
    """Concrete driven adapter. Structurally satisfies `LabCenterRepository` (Protocol) — no
    explicit inheritance needed."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, lab_center: LabCenter) -> LabCenter:
        row = LabCenterORM(
            id=lab_center.id,
            name=lab_center.name,
            city=lab_center.city,
            home_collection_available=lab_center.home_collection_available,
        )
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return _to_domain(row)

    async def list(
        self, params: PageParams, *, city: str | None = None
    ) -> tuple[list[LabCenter], int]:
        stmt = select(LabCenterORM)
        count_stmt = select(func.count()).select_from(LabCenterORM)
        if city is not None:
            stmt = stmt.where(LabCenterORM.city == city)
            count_stmt = count_stmt.where(LabCenterORM.city == city)

        for sort_field in params.sort:
            if sort_field.field not in _SORTABLE_FIELDS:
                continue
            column = getattr(LabCenterORM, sort_field.field)
            stmt = stmt.order_by(column.desc() if sort_field.descending else column.asc())
        if not params.sort:
            stmt = stmt.order_by(LabCenterORM.created_at.desc())

        stmt = stmt.offset(params.offset).limit(params.size)

        total = (await self._session.execute(count_stmt)).scalar_one()
        rows = (await self._session.execute(stmt)).scalars().all()
        return [_to_domain(row) for row in rows], total

    async def exists_by_name_and_city(self, *, name: str, city: str) -> bool:
        stmt = select(LabCenterORM.id).where(LabCenterORM.name == name, LabCenterORM.city == city)
        result = await self._session.execute(stmt)
        return result.first() is not None
