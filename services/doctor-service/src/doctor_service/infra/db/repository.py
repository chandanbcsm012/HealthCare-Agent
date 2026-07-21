"""SQLAlchemy implementation of the `DoctorRepository` Protocol defined in
`doctor_service.domain.repository`. `domain/services.py` never imports this module directly —
only the app-layer wiring in `api/v1/doctors_router.py` does.
"""

from __future__ import annotations

from typing import Any

from shared_py.pagination import SortField
from sqlalchemy import UnaryExpression, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from doctor_service.domain.models import Doctor
from doctor_service.infra.db.models import DoctorModel

# Fields exposed for `?sort=`; anything else is silently ignored rather than erroring, since the
# API-conventions doc treats `sort` as generic/best-effort per-resource, not a strict allowlist
# contract.
_SORTABLE_FIELDS = {
    "name": DoctorModel.name,
    "specialty": DoctorModel.specialty,
    "city": DoctorModel.city,
    "rating": DoctorModel.rating,
}


def _to_domain(row: DoctorModel) -> Doctor:
    return Doctor(
        id=row.id,
        name=row.name,
        specialty=row.specialty,
        gender=row.gender,
        city=row.city,
        rating=row.rating,
        embedding=list(row.embedding) if row.embedding is not None else None,
    )


class SqlAlchemyDoctorRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_doctors(
        self,
        *,
        specialty: str | None,
        city: str | None,
        offset: int,
        limit: int,
        sort: list[SortField],
    ) -> tuple[list[Doctor], int]:
        stmt = select(DoctorModel)
        count_stmt = select(func.count()).select_from(DoctorModel)
        if specialty:
            stmt = stmt.where(DoctorModel.specialty == specialty)
            count_stmt = count_stmt.where(DoctorModel.specialty == specialty)
        if city:
            stmt = stmt.where(DoctorModel.city == city)
            count_stmt = count_stmt.where(DoctorModel.city == city)

        total = (await self._session.execute(count_stmt)).scalar_one()

        order_by_clauses: list[UnaryExpression[Any]] = [
            column.desc() if sort_field.descending else column.asc()
            for sort_field in sort
            if (column := _SORTABLE_FIELDS.get(sort_field.field)) is not None
        ] or [DoctorModel.name.asc()]

        rows = (
            (
                await self._session.execute(
                    stmt.order_by(*order_by_clauses).offset(offset).limit(limit)
                )
            )
            .scalars()
            .all()
        )
        return [_to_domain(row) for row in rows], total

    async def create_doctor(self, doctor: Doctor) -> Doctor:
        row = DoctorModel(
            id=doctor.id,
            name=doctor.name,
            specialty=doctor.specialty,
            gender=doctor.gender,
            city=doctor.city,
            rating=doctor.rating,
            embedding=doctor.embedding,
        )
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return _to_domain(row)
