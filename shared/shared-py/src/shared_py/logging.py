"""Structured JSON logging + correlation ID propagation.

Every request gets an `X-Request-Id` (generated if absent) that is bound into structlog's
contextvars for the lifetime of the request and echoed back on the response, plus attached to the
active OpenTelemetry span so logs and traces can be correlated.
"""

from __future__ import annotations

import logging
import sys
import uuid
from typing import cast

import structlog
from fastapi import FastAPI
from opentelemetry import trace
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

REQUEST_ID_HEADER = "X-Request-Id"


def configure_logging(
    *, service_name: str, log_level: str = "INFO", json_output: bool = True
) -> None:
    """Configure structlog + stdlib logging once at process startup."""
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=log_level)

    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    renderer: structlog.types.Processor = (
        structlog.processors.JSONRenderer() if json_output else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(log_level)),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
    structlog.contextvars.bind_contextvars(service=service_name)


def get_logger(**initial_context: object) -> structlog.stdlib.BoundLogger:
    return cast(structlog.stdlib.BoundLogger, structlog.get_logger(**initial_context))


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Binds a request-scoped correlation ID into structlog + the active OTel span."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        correlation_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid.uuid4())
        structlog.contextvars.bind_contextvars(correlation_id=correlation_id)

        span = trace.get_current_span()
        if span is not None:
            span.set_attribute("correlation_id", correlation_id)

        try:
            response = await call_next(request)
        finally:
            structlog.contextvars.unbind_contextvars("correlation_id")

        response.headers[REQUEST_ID_HEADER] = correlation_id
        return response


def install_correlation_id_middleware(app: FastAPI) -> None:
    """`app.add_middleware(CorrelationIdMiddleware)` — thin wrapper so services don't import
    Starlette middleware plumbing directly."""
    app.add_middleware(CorrelationIdMiddleware)
