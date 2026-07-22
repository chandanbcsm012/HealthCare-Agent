"""FastAPI app factory for ai-conversation-service.

Wires up shared_py cross-cutting concerns (structured logging + correlation IDs, OpenTelemetry +
Prometheus, the standard error envelope, health/readiness probes) and mounts this service's own
router. See docs/architecture/08-backend-architecture.md.

Also builds the compiled LangGraph `conversation_graph` once at startup (real
`shared_py.llm.get_llm_provider(settings)` — Ollama by default) and stores it on `app.state.graph`,
so every request reuses the same compiled graph + in-memory checkpointer rather than rebuilding it
per request. The MCP server (`mcp_server.py`) is a separate process, not mounted here.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from shared_py.errors import register_exception_handlers
from shared_py.health import build_health_router
from shared_py.llm import get_llm_provider
from shared_py.logging import configure_logging, install_correlation_id_middleware
from shared_py.observability import setup_observability
from sqlalchemy import text

from ai_conversation_service.api.v1.conversations_router import router as conversations_router
from ai_conversation_service.config import get_settings
from ai_conversation_service.graph.build import build_conversation_graph
from ai_conversation_service.infra.db.session import get_engine


def create_app() -> FastAPI:
    settings = get_settings()

    configure_logging(
        service_name=settings.service_name,
        log_level=settings.log_level,
        json_output=settings.log_json,
    )

    import os

    app = FastAPI(
        title="ai-conversation-service",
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
    app.include_router(conversations_router)

    # Built once per process. `settings.llm_provider` defaults to "ollama" (no API key required
    # locally); switching providers is an env var change only, never a code change here — see
    # docs/architecture/09-langgraph-workflows.md#provider-switching.
    llm_provider = get_llm_provider(settings)
    app.state.graph = build_conversation_graph(llm_provider)

    return app


app = create_app()
