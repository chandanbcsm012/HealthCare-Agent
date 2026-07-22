"""FastAPI app factory for doctor-service.

Wires `shared_py`'s logging/observability/error-handling/health primitives (never reimplemented
per-service, per docs/architecture/08-backend-architecture.md), then mounts the doctors router.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from shared_py.errors import register_exception_handlers
from shared_py.health import build_health_router
from shared_py.logging import configure_logging, install_correlation_id_middleware
from shared_py.observability import setup_observability
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from doctor_service.api.v1.doctors_router import router as doctors_router
from doctor_service.config import Settings, get_settings
from doctor_service.infra.db.session import build_engine, build_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    configure_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        json_output=settings.log_json,
    )

    engine: AsyncEngine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await engine.dispose()

    import os

    app = FastAPI(
        title="doctor-service",
        version="0.1.0",
        lifespan=lifespan,
        root_path=os.getenv("ROOT_PATH", ""),
    )
    app.state.engine = engine
    app.state.session_factory = session_factory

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

    async def check_database() -> bool:
        async with session_factory() as session:
            await session.execute(text("SELECT 1"))
        return True

    app.include_router(
        build_health_router(service_name=settings.service_name, checks={"database": check_database})
    )
    app.include_router(doctors_router)

    return app


app = create_app()
