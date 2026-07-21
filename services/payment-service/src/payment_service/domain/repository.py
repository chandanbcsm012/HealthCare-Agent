"""Repository Protocol the domain layer depends on; `infra/db/repository.py` implements it
against SQLAlchemy. Keeping the Protocol here (not in `infra`) is what lets `domain/services.py`
stay unit-testable without a database — see docs/architecture/08-backend-architecture.md
("Dependency direction").
"""

from __future__ import annotations

from decimal import Decimal
from typing import Protocol
from uuid import UUID

from payment_service.domain.models import Payment


class PaymentRepository(Protocol):
    async def get_or_create(
        self,
        *,
        appointment_id: UUID,
        amount: Decimal,
        currency: str,
        method: str,
        idempotency_key: str | None,
    ) -> tuple[Payment, bool]:
        """Returns `(payment, created)`. `created` is `False` when a row with the same
        `idempotency_key` already existed (either found up front, or discovered via a unique
        constraint violation on a racing concurrent insert) — the caller should not treat this as
        a new resource (e.g. HTTP 200 instead of 201)."""
        ...

    async def get_by_id(self, payment_id: UUID) -> Payment | None: ...

    async def get_by_idempotency_key(self, idempotency_key: str) -> Payment | None: ...
