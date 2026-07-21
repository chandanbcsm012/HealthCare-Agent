# Observability

## Three pillars, one bootstrap call

Every service calls `shared_py.observability.setup_observability(app, settings)` once at
startup, which wires:

- **Traces**: OpenTelemetry SDK → OTLP gRPC exporter → `otel-collector` → Jaeger. FastAPI and
  HTTPX are auto-instrumented, so a request into any service and its outbound calls to other
  services appear as one connected trace.
- **Metrics**: `prometheus-fastapi-instrumentator` exposes `/metrics` (request count, latency
  histograms, in-flight requests) scraped by Prometheus.
- **Logs**: `shared_py.logging.configure_logging` + `CorrelationIdMiddleware` produce structured
  JSON logs with `correlation_id` bound to every line, shipped to Loki (via the OTel Collector's
  log pipeline or a Promtail sidecar, depending on the deployment target).

Logs, traces, and metrics are correlated via the same `correlation_id` / `trace_id` — a support
engineer can go from a Grafana dashboard spike → a specific trace in Jaeger → the exact log lines
for that request.

## Stack topology

```mermaid
graph LR
    Service[Any FastAPI service] -->|OTLP gRPC :4317| Collector[otel-collector]
    Service -->|scraped :METRICS_PORT/metrics| Prometheus
    Service -->|stdout JSON logs| LogShipper[Promtail / OTel log pipeline] --> Loki
    Collector -->|traces| Jaeger
    Collector -->|metrics passthrough, optional| Prometheus
    Prometheus --> Grafana
    Loki --> Grafana
    Jaeger --> Grafana
```

Started locally via `make up-observability` (`--profile observability`), kept separate from the
core stack (`make up`) so a laptop can run just the services under active development without
also paying for the observability stack's ~1GB overhead.

## What's provisioned out of the box

- Grafana: one datasource each for Prometheus, Loki, and Jaeger (auto-provisioned via
  `infra/observability/grafana/provisioning/`), plus a starter dashboard showing request
  rate/latency/error-rate per service (the "RED" metrics) once services are running.
- Prometheus: scrape config targets every service's `/metrics` by Docker Compose service name.
- Jaeger: all-in-one image (in-memory storage) — sufficient for local dev; production tracing
  backend (Jaeger with a real storage backend, or a hosted APM) is a Milestone 5 decision.

## DLQ & error alerting (Milestone 5+)

Every `<topic>.dlq` (see [04-event-catalog.md](04-event-catalog.md)) should have a Grafana alert
on non-zero message count — not implemented in Milestone 0 (no alerting backend wired yet), but
the DLQ topics themselves exist from the first service that publishes/consumes events, so this is
a dashboard/alert-rule addition, not a re-architecture, when Milestone 5 lands.

## SLOs (targets to design against, not yet measured)

- API p99 latency < 500ms for read endpoints, < 1.5s for booking/payment writes.
- Error rate < 0.5% steady-state.
- Event consumer lag < 30s under normal load.
These become real Grafana SLO dashboards once services carry production traffic; documented here
so every service is built with the metrics needed to measure them (which `shared_py.observability`
already provides by default).
