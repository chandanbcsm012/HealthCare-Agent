"""Repository Protocol the domain layer depends on; `infra/db/repository.py` implements it
against SQLAlchemy. Keeping the Protocol here (not in `infra`) is what lets `domain/services.py`
stay unit-testable without a database — see docs/architecture/08-backend-architecture.md
("Dependency direction").
"""

from __future__ import annotations

from typing import Protocol

from analytics_service.domain.models import BookingFact


class BookingFactRepository(Protocol):
    async def upsert(self, fact: BookingFact) -> BookingFact:
        """Insert a new `BookingFact` row, or update it in place if `appointment_id` already
        exists (a re-delivered or corrected `appointment.booked` event should replace the row,
        not duplicate it)."""
        ...

    async def count_by_status(self) -> dict[str, int]:
        """`SELECT status, COUNT(*) FROM booking_facts GROUP BY status`, as a mapping."""
        ...
