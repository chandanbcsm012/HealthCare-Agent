"""OpenTelemetry tracing bootstrap + Prometheus metrics wiring, shared by every service."""

from __future__ import annotations

from typing import TYPE_CHECKING

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_fastapi_instrumentator import Instrumentator

if TYPE_CHECKING:
    from fastapi import FastAPI

    from shared_py.config import BaseAppSettings


def setup_observability(app: FastAPI, settings: BaseAppSettings) -> None:
    """Wire up distributed tracing (OTLP -> otel-collector) and a `/metrics` Prometheus endpoint.

    Idempotent enough for typical app-factory usage; call once per process at startup.
    """
    if settings.otel_traces_enabled:
        resource = Resource.create(
            {
                SERVICE_NAME: settings.service_name,
                "deployment.environment": settings.environment.value,
            }
        )
        provider = TracerProvider(resource=resource)
        provider.add_span_processor(
            BatchSpanProcessor(
                OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint, insecure=True)
            )
        )
        trace.set_tracer_provider(provider)
        FastAPIInstrumentor.instrument_app(app, tracer_provider=provider)

    if settings.prometheus_metrics_enabled:
        Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


def get_tracer(name: str) -> trace.Tracer:
    return trace.get_tracer(name)
