"""API test for `GET /api/v1/analytics/bookings` — seeds a couple of `BookingFact` rows directly
via the DB session, then asserts the endpoint's aggregate counts computed by the real
`SELECT status, COUNT(*) ... GROUP BY status` query.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

from analytics_service.infra.db.models import BookingFactModel
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


async def test_bookings_endpoint_returns_aggregate_counts(
    session: AsyncSession, client: AsyncClient
) -> None:
    session.add_all(
        [
            BookingFactModel(
                appointment_id=uuid.uuid4(),
                booking_date=date(2026, 7, 1),
                service_type="doctor-consultation",
                status="booked",
                revenue=Decimal("0"),
            ),
            BookingFactModel(
                appointment_id=uuid.uuid4(),
                booking_date=date(2026, 7, 2),
                service_type="lab-test",
                status="booked",
                revenue=Decimal("0"),
            ),
            BookingFactModel(
                appointment_id=uuid.uuid4(),
                booking_date=date(2026, 7, 3),
                service_type="doctor-consultation",
                status="cancelled",
                revenue=Decimal("0"),
            ),
        ]
    )
    await session.commit()

    response = await client.get("/api/v1/analytics/bookings")

    assert response.status_code == 200
    body = response.json()
    assert body["total_bookings"] == 3
    assert body["by_status"] == {"booked": 2, "cancelled": 1}


async def test_bookings_endpoint_with_no_data_returns_zero_total(client: AsyncClient) -> None:
    response = await client.get("/api/v1/analytics/bookings")

    assert response.status_code == 200
    body = response.json()
    assert body["total_bookings"] == 0
    assert body["by_status"] == {}
