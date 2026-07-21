# API Conventions

Every service's FastAPI app follows these conventions. Implemented for you by `shared_py` where
noted — don't reimplement.

## Versioning

All routes are prefixed `/api/v1/<resource-plural>`. Breaking changes ship as `/api/v2/...`
alongside `/v1` (kept alive per the service's own deprecation policy in its README) rather than
mutating `/v1` in place.

## Pagination, filtering, sorting

Query params: `page` (1-indexed, default 1), `size` (default 20, max 100),
`sort=-created_at,name` (comma-separated, `-` prefix = descending). Implemented by
`shared_py.pagination.page_params` / `Page[T]`. Resource-specific filters (e.g.
`?specialty=cardiology&city=bengaluru`) are defined per-service — no shared filter DSL.

Response shape for any list endpoint:

```json
{
  "items": [ ... ],
  "page": 1,
  "size": 20,
  "total": 143,
  "total_pages": 8
}
```

## Error envelope

Every non-2xx response — domain error, validation error, or unhandled exception — has this
shape, produced automatically by `shared_py.errors.register_exception_handlers`:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Doctor not found",
    "details": { "doctor_id": "..." },
    "trace_id": "..."
  }
}
```

Services raise `shared_py.errors.AppError` subclasses (`NotFoundError`, `ConflictError`,
`UnauthorizedError`, `ForbiddenError`, `ValidationFailedError`, `RateLimitedError`) or define
their own subclass for domain-specific codes (e.g. `SlotAlreadyLockedError` in
appointment-service) — never raise `HTTPException` directly for domain errors, so the envelope
stays consistent.

## Correlation IDs

Every request/response carries `X-Request-Id` (client-supplied or generated), bound into
structured logs and the active OTel span by `shared_py.logging.CorrelationIdMiddleware`. Internal
service-to-service calls propagate the same header plus the W3C `traceparent` header (handled
automatically by OpenTelemetry's FastAPI/HTTPX instrumentation once
`shared_py.observability.setup_observability` is wired up).

## AuthN/AuthZ

`Authorization: Bearer <JWT>` on every authenticated route. Downstream services verify the token
against Auth Service's JWKS via `shared_py.security.build_current_user_dependency` — never
implement JWT verification directly in a service. RBAC checks use
`shared_py.security.require_roles(get_current_user, "admin", ...)`. Full model in
[06-security-model.md](06-security-model.md).

## Idempotency

State-mutating endpoints that must not double-execute on retry (payment intents, appointment
creation) accept an `Idempotency-Key` header; the service stores the key with the resulting
response for a bounded TTL (24h) and replays the original response on a repeated key rather than
re-executing.

## Health & metrics

Every service exposes `/healthz` (liveness), `/readyz` (readiness, checks DB/Redis/Kafka
connectivity), and `/metrics` (Prometheus) — via `shared_py.health.build_health_router` and
`shared_py.observability.setup_observability`. These are excluded from OpenAPI docs and from
auth requirements.

## OpenAPI / Swagger

FastAPI's generated OpenAPI (`/openapi.json`, docs UI at `/docs`) is the source of truth per
service. `shared/shared-ts` types are generated from these specs (`make generate-types`) —
frontend code never hand-writes types for backend responses.

## WebSockets

Real-time features (chat streaming, live appointment status, notification center) use a
`/ws/v1/...` path per service, authenticated via a short-lived ticket obtained over REST (not the
raw JWT in the query string) to avoid leaking bearer tokens in server logs/proxies.
