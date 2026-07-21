"""`/api/v1/payments` — create a payment intent (idempotent) and look one up by id.

Milestone 0: no real UPI/card gateway call happens on intent creation — a `Payment` row is
persisted with `status=INITIATED` and nothing else. The gateway session creation, webhook
verification, and status transitions to `COMPLETED`/`FAILED` land in Milestone 2 (see
docs/architecture/03-data-flow/payment-flow.md). Every route requires a verified bearer token
(`shared_py.security.build_current_user_dependency`) — Payment Service never issues tokens itself,
only verifies them against Auth Service's JWKS.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Response, status
from shared_py.security import TokenClaims, build_current_user_dependency
from sqlalchemy.ext.asyncio import AsyncSession

from payment_service.api.v1.schemas import CreatePaymentIntentRequest, PaymentResponse
from payment_service.config import get_settings
from payment_service.domain.services import create_payment_intent, get_payment
from payment_service.infra.db.repository import SqlAlchemyPaymentRepository
from payment_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/payments", tags=["payments"])

# Built once at import time from this service's own settings; overridden in tests via
# `app.dependency_overrides[get_current_user] = ...` (see docs/architecture/05-api-conventions.md,
# "AuthN/AuthZ" — never mint real JWTs in tests, override the dependency instead).
get_current_user = build_current_user_dependency(get_settings().auth_jwks_url)


@router.post("/intents", response_model=PaymentResponse)
async def create_intent(
    body: CreatePaymentIntentRequest,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_session)],
    _current_user: Annotated[TokenClaims, Depends(get_current_user)],
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
) -> PaymentResponse:
    """Creates a `Payment` intent. If `Idempotency-Key` matches a prior request, the existing
    payment is returned with `200 OK` instead of creating a duplicate row (`201 Created` for a
    genuinely new intent) — see docs/architecture/05-api-conventions.md ("Idempotency").
    """
    repository = SqlAlchemyPaymentRepository(session)
    payment, created = await create_payment_intent(
        repository,
        appointment_id=body.appointment_id,
        amount=body.amount,
        currency=body.currency,
        method=body.method,
        idempotency_key=idempotency_key,
    )
    response.status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
    return PaymentResponse.from_domain(payment)


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment_by_id(
    payment_id: UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
    _current_user: Annotated[TokenClaims, Depends(get_current_user)],
) -> PaymentResponse:
    repository = SqlAlchemyPaymentRepository(session)
    payment = await get_payment(repository, payment_id)
    return PaymentResponse.from_domain(payment)
