"""`/api/v1/analytics` — read-only KPI aggregate endpoints over the event-sourced projections in
`analytics_db`.

No auth requirement yet: this is a Milestone 0 skeleton and the platform's RBAC/JWT-verification
system isn't wired up service-wide yet. See docs/architecture/05-api-conventions.md /
06-security-model.md.

TODO(auth): once `shared_py.security.build_current_user_dependency` /
`shared_py.security.require_roles` land platform-wide, gate these dashboard endpoints behind
`platform_admin` / `hospital_admin` roles — dashboards expose aggregate business data that
shouldn't be visible to patient-facing accounts.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from analytics_service.api.v1.schemas import BookingAggregatesResponse
from analytics_service.domain.services import get_booking_aggregates
from analytics_service.infra.db.repository import SqlAlchemyBookingFactRepository
from analytics_service.infra.db.session import get_session

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/bookings", response_model=BookingAggregatesResponse)
async def get_bookings_analytics(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> BookingAggregatesResponse:
    """Total bookings plus a breakdown by status, computed with a real
    `SELECT status, COUNT(*) FROM booking_facts GROUP BY status` query. Revenue/utilization/
    cancellation breakdowns land alongside their own consumer handlers in Milestone 4."""
    repository = SqlAlchemyBookingFactRepository(session)
    aggregates = await get_booking_aggregates(repository)
    return BookingAggregatesResponse.from_domain(aggregates)
