"""Use-case orchestration (the "application layer"). Framework-free: routers call these
functions and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from shared_py.errors import NotFoundError

from payment_service.domain.models import Payment
from payment_service.domain.repository import PaymentRepository


async def create_payment_intent(
    repository: PaymentRepository,
    *,
    appointment_id: UUID,
    amount: Decimal,
    currency: str,
    method: str,
    idempotency_key: str | None,
) -> tuple[Payment, bool]:
    """Create a new `Payment` (status `INITIATED`), or replay the existing one if
    `idempotency_key` matches a prior request — see docs/architecture/05-api-conventions.md
    ("Idempotency"). Milestone 0 does not yet call out to a real UPI/card gateway; that lands in
    Milestone 2 (see docs/architecture/03-data-flow/payment-flow.md).
    """
    return await repository.get_or_create(
        appointment_id=appointment_id,
        amount=amount,
        currency=currency,
        method=method,
        idempotency_key=idempotency_key,
    )


async def get_payment(repository: PaymentRepository, payment_id: UUID) -> Payment:
    payment = await repository.get_by_id(payment_id)
    if payment is None:
        raise NotFoundError(
            f"Payment {payment_id} not found", details={"payment_id": str(payment_id)}
        )
    return payment
