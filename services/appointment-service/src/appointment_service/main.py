"""FastAPI app factory: wires shared_py (logging, observability, error handlers, health router),
mounts routers, middleware. See docs/architecture/08-backend-architecture.md ("Directory shape").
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
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from appointment_service.api.v1.appointments_router import router as appointments_router
from appointment_service.config import get_settings
from appointment_service.infra.db.session import build_engine, build_session_factory


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        json_output=settings.log_json,
    )

    engine: AsyncEngine = build_engine(settings.database_url)
    session_factory: async_sessionmaker[AsyncSession] = build_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            await _app.state.engine.dispose()

    import os

    app = FastAPI(
        title=settings.service_name,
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

    async def _check_database() -> bool:
        session_maker: async_sessionmaker[AsyncSession] = app.state.session_factory
        async with session_maker() as session:
            await session.execute(text("SELECT 1"))
        return True

    app.include_router(
        build_health_router(
            service_name=settings.service_name, checks={"database": _check_database}
        )
    )
    app.include_router(appointments_router)

    return app


app = create_app()
