"""Use-case orchestration (the "application layer"). Framework-free: routers call these
functions and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from analytics_service.domain.models import BookingAggregates
from analytics_service.domain.repository import BookingFactRepository


async def get_booking_aggregates(repository: BookingFactRepository) -> BookingAggregates:
    """Total booking count plus a breakdown by status, computed with a real DB aggregate query
    (`SELECT status, COUNT(*) ... GROUP BY status`) over `booking_facts`."""
    by_status = await repository.count_by_status()
    return BookingAggregates(total_bookings=sum(by_status.values()), by_status=by_status)
