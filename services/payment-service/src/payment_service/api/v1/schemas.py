"""Request/response Pydantic schemas for the `/api/v1/payments` resource. Kept separate from
`domain/models.py` (the framework-free entity) so the wire shape can evolve independently of the
domain type.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from payment_service.domain.models import Payment

PaymentMethod = Literal["upi", "card"]


class CreatePaymentIntentRequest(BaseModel):
    appointment_id: UUID
    amount: Decimal = Field(..., gt=0, examples=["499.00"])
    currency: str = Field(default="INR", min_length=3, max_length=3)
    method: PaymentMethod


class PaymentResponse(BaseModel):
    id: UUID
    appointment_id: UUID
    amount: Decimal
    currency: str
    method: str
    status: str
    idempotency_key: str | None
    created_at: datetime

    @classmethod
    def from_domain(cls, payment: Payment) -> PaymentResponse:
        return cls(
            id=payment.id,
            appointment_id=payment.appointment_id,
            amount=payment.amount,
            currency=payment.currency,
            method=payment.method,
            status=payment.status,
            idempotency_key=payment.idempotency_key,
            created_at=payment.created_at,
        )
