"""SQLAlchemy implementation of `domain.repository.PaymentRepository`, plus the thin
ORM-model <-> domain-model mapping function referenced in
docs/architecture/08-backend-architecture.md.
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from shared_py.errors import ConflictError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from payment_service.domain.models import Payment
from payment_service.infra.db.models import PaymentModel


def _to_domain(model: PaymentModel) -> Payment:
    return Payment(
        id=model.id,
        appointment_id=model.appointment_id,
        amount=model.amount,
        currency=model.currency,
        method=model.method,
        status=model.status,
        idempotency_key=model.idempotency_key,
        created_at=model.created_at,
    )


class SqlAlchemyPaymentRepository:
    """Implements `payment_service.domain.repository.PaymentRepository`."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_or_create(
        self,
        *,
        appointment_id: UUID,
        amount: Decimal,
        currency: str,
        method: str,
        idempotency_key: str | None,
    ) -> tuple[Payment, bool]:
        # Common path: a prior request already created this payment — replay it rather than
        # inserting a duplicate row (docs/architecture/05-api-conventions.md, "Idempotency").
        if idempotency_key is not None:
            existing = await self.get_by_idempotency_key(idempotency_key)
            if existing is not None:
                return existing, False

        model = PaymentModel(
            appointment_id=appointment_id,
            amount=amount,
            currency=currency,
            method=method,
            idempotency_key=idempotency_key,
        )
        self._session.add(model)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            # Racing concurrent request committed first: fall back to fetching the row it
            # created instead of surfacing a conflict for something that isn't the client's
            # fault (a retried request should never double-charge or 409).
            await self._session.rollback()
            if idempotency_key is not None:
                existing = await self.get_by_idempotency_key(idempotency_key)
                if existing is not None:
                    return existing, False
            raise ConflictError(
                "Could not create payment", details={"appointment_id": str(appointment_id)}
            ) from exc
        await self._session.refresh(model)
        return _to_domain(model), True

    async def get_by_id(self, payment_id: UUID) -> Payment | None:
        result = await self._session.execute(
            select(PaymentModel).where(PaymentModel.id == payment_id)
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model is not None else None

    async def get_by_idempotency_key(self, idempotency_key: str) -> Payment | None:
        result = await self._session.execute(
            select(PaymentModel).where(PaymentModel.idempotency_key == idempotency_key)
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model is not None else None
