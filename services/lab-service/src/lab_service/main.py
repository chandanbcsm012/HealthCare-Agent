"""FastAPI app factory: wires shared_py (logging, observability, error handlers, health router),
mounts routers, wires the real DB session + auth dependencies via `app.dependency_overrides`
(see `lab_service.api.deps`)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from shared_py.errors import register_exception_handlers
from shared_py.health import build_health_router
from shared_py.logging import configure_logging, install_correlation_id_middleware
from shared_py.observability import setup_observability
from shared_py.security import build_current_user_dependency
from sqlalchemy import text

from lab_service.api.deps import get_current_user, get_db_session
from lab_service.api.v1.labs_router import router as labs_router
from lab_service.config import Settings, get_settings
from lab_service.infra.db.session import build_engine, build_session_factory, make_get_db_session

SERVICE_VERSION = "0.1.0"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    configure_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        json_output=settings.log_json,
    )

    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)

    async def _check_database() -> bool:
        async with session_factory() as session:
            await session.execute(text("SELECT 1"))
        return True

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
        yield
        await engine.dispose()

    import os

    app = FastAPI(
        title="lab-service",
        version=SERVICE_VERSION,
        lifespan=lifespan,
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

    # Real driven-adapter wiring. Tests override the same dependency callables with a
    # Testcontainers-backed session factory and a fake TokenClaims respectively.
    app.dependency_overrides[get_db_session] = make_get_db_session(session_factory)
    app.dependency_overrides[get_current_user] = build_current_user_dependency(
        settings.auth_jwks_url
    )

    app.include_router(
        build_health_router(
            service_name=settings.service_name,
            version=SERVICE_VERSION,
            checks={"database": _check_database},
        )
    )
    app.include_router(labs_router)

    return app


app = create_app()
