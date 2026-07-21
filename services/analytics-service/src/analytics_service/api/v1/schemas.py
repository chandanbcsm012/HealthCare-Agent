"""Request/response Pydantic schemas for the `/api/v1/analytics` resource. Kept separate from
`domain/models.py` (the framework-free entity) so the wire shape can evolve independently of the
domain type.
"""

from __future__ import annotations

from pydantic import BaseModel

from analytics_service.domain.models import BookingAggregates


class BookingAggregatesResponse(BaseModel):
    total_bookings: int
    by_status: dict[str, int]

    @classmethod
    def from_domain(cls, aggregates: BookingAggregates) -> BookingAggregatesResponse:
        return cls(total_bookings=aggregates.total_bookings, by_status=aggregates.by_status)
