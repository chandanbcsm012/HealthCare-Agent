"""Domain-specific errors for appointment-service. Subclasses of `shared_py.errors.AppError` flow
through the standard error envelope (see `shared_py.errors.register_exception_handlers`) —
`NotFoundError` from `shared_py.errors` is used directly for "no such appointment" in
`domain/services.py`.

`SlotAlreadyLockedError`, `PaymentTimeoutError`, and other saga-specific errors referenced in
docs/architecture/05-api-conventions.md land in Milestone 2 alongside the booking saga itself.
"""

from __future__ import annotations


class DuplicateIdempotencyKeyError(Exception):
    """Raised internally by `infra.db.repository.SqlAlchemyAppointmentRepository.create` when a
    concurrent request wins a race on the `idempotency_key` unique constraint.

    Not an `AppError` — never allowed to escape to a router. `domain.services.create_appointment`
    catches it, re-reads the winning row via `get_by_idempotency_key`, and returns that row with
    `created=False`, exactly as if this request had seen the existing row on its first check. This
    is what makes the idempotency guarantee in docs/architecture/05-api-conventions.md ("Idempotency
    ... replays the original response on a repeated key") hold even when two requests carrying the
    same `Idempotency-Key` arrive at (near) the same instant.
    """
