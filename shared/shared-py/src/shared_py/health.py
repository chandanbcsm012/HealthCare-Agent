"""Health-check router factory shared by every service.

`/healthz` is a pure liveness probe (process is up, always 200). `/readyz` runs the caller's
dependency checks (DB, Redis, Kafka, ...) and returns 503 if any fail — used by Docker Compose
`healthcheck` and Kubernetes readiness probes.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

DependencyCheck = Callable[[], Awaitable[bool]]


def build_health_router(
    *, service_name: str, version: str = "0.1.0", checks: dict[str, DependencyCheck] | None = None
) -> APIRouter:
    router = APIRouter(tags=["health"])
    checks = checks or {}

    @router.get("/healthz", include_in_schema=False)
    async def healthz() -> dict[str, str]:
        return {"status": "ok", "service": service_name, "version": version}

    @router.get("/readyz", include_in_schema=False)
    async def readyz() -> JSONResponse:
        results = {}
        for name, check in checks.items():
            try:
                results[name] = await check()
            except Exception:  # noqa: BLE001 - a failing dependency must not crash the probe
                results[name] = False
        healthy = all(results.values()) if results else True
        return JSONResponse(
            status_code=status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "ok" if healthy else "degraded", "checks": results},
        )

    return router
