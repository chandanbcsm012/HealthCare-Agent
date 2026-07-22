"""FastAPI app factory for notification-service.

Wires up shared_py cross-cutting concerns (structured logging + correlation IDs, OpenTelemetry +
Prometheus, the standard error envelope, health/readiness probes) and mounts this service's own
routers. See docs/architecture/08-backend-architecture.md.

The Kafka consumer (`consumer.py`) is a deliberately separate process in Milestone 0 — it is NOT
wired into this app's lifespan. See that module's docstring and this service's README.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from shared_py.errors import register_exception_handlers
from shared_py.health import build_health_router
from shared_py.logging import configure_logging, install_correlation_id_middleware
from shared_py.observability import setup_observability
from sqlalchemy import text

from notification_service.api.v1.notifications_router import router as notifications_router
from notification_service.config import get_settings
from notification_service.infra.db.session import get_engine


def create_app() -> FastAPI:
    settings = get_settings()

    configure_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        json_output=settings.log_json,
    )

    import os

    app = FastAPI(
        title="notification-service",
        version="0.1.0",
        root_path=os.getenv("ROOT_PATH", ""),
    )

    install_correlation_id_middleware(app)
    setup_observability(app, settings)
    register_exception_handlers(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    async def database_check() -> bool:
        engine = get_engine()
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        return True

    app.include_router(
        build_health_router(service_name=settings.service_name, checks={"database": database_check})
    )
    app.include_router(notifications_router)

    return app


app = create_app()
