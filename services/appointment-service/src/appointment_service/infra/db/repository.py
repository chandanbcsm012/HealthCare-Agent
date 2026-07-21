"""Implements `domain.repository.AppointmentRepository` against a SQLAlchemy async session."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from appointment_service.domain.exceptions import DuplicateIdempotencyKeyError
from appointment_service.domain.models import Appointment
from appointment_service.infra.db.models import AppointmentModel


def _to_domain(row: AppointmentModel) -> Appointment:
    return Appointment(
        id=row.id,
        patient_id=row.patient_id,
        family_member_id=row.family_member_id,
        service_type=row.service_type,
        provider_id=row.provider_id,
        scheduled_at=row.scheduled_at,
        status=row.status,
        idempotency_key=row.idempotency_key,
        created_at=row.created_at,
    )


class SqlAlchemyAppointmentRepository:
    """Real, DB-backed implementation of `AppointmentRepository`. Thin: no business rules live
    here, only the ORM <-> domain-model mapping and translating a unique-constraint violation on
    `idempotency_key` into `DuplicateIdempotencyKeyError` for `domain.services` to handle."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        patient_id: uuid.UUID,
        family_member_id: uuid.UUID | None,
        service_type: str,
        provider_id: uuid.UUID,
        scheduled_at: datetime,
        idempotency_key: str | None,
    ) -> Appointment:
        row = AppointmentModel(
            patient_id=patient_id,
            family_member_id=family_member_id,
            service_type=service_type,
            provider_id=provider_id,
            scheduled_at=scheduled_at,
            idempotency_key=idempotency_key,
        )
        self._session.add(row)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise DuplicateIdempotencyKeyError(
                f"idempotency_key {idempotency_key!r} already exists"
            ) from exc
        await self._session.refresh(row)
        return _to_domain(row)

    async def get_by_id(self, appointment_id: uuid.UUID) -> Appointment | None:
        row = await self._session.get(AppointmentModel, appointment_id)
        return _to_domain(row) if row is not None else None

    async def get_by_idempotency_key(self, idempotency_key: str) -> Appointment | None:
        stmt = select(AppointmentModel).where(AppointmentModel.idempotency_key == idempotency_key)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        return _to_domain(row) if row is not None else None
