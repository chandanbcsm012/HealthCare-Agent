"""Health/readiness probe tests (docs/architecture/05-api-conventions.md "Health & metrics")."""

from __future__ import annotations

from httpx import AsyncClient


async def test_healthz_is_always_ok(client: AsyncClient) -> None:
    response = await client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "analytics-service"


async def test_readyz_reports_database_check(client: AsyncClient) -> None:
    response = await client.get("/readyz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["checks"]["database"] is True
