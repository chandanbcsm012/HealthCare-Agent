# Security Model

## AuthN: JWT + JWKS

Auth Service is the **sole issuer** of access/refresh tokens (RS256-signed JWTs) and publishes its
public keys at `/.well-known/jwks.json`. Every other service **only verifies** — never issues —
using `shared_py.security.build_current_user_dependency(jwks_url)`, which:

1. Fetches and TTL-caches (5 min) the JWKS document via `jwt.PyJWKClient`.
2. Verifies the bearer token's signature, `exp`, `iat`, `sub`.
3. Returns a generic `TokenClaims` (sub, roles, family_id) — no service reimplements token
   parsing.

Access tokens are short-lived (15 min); refresh tokens are longer-lived, stored server-side
(revocable), and rotated on use. Full session/refresh-token schema is owned entirely by
auth-service (see [10-database-schema.md](10-database-schema.md)).

## AuthZ: RBAC

Roles (`patient`, `family_admin`, `doctor`, `lab_staff`, `hospital_admin`, `platform_admin`, ...)
are embedded as a claim in the JWT (`roles: [...]`) at issuance time and enforced per-route via
`shared_py.security.require_roles(get_current_user, "admin", ...)`. Fine-grained resource-level
authorization (e.g. "can this user modify *this specific* family member's appointment") is a
service-level concern, checked against ownership in the service's own database — not expressible
generically in `shared_py`.

## Family account model

A `family_id` groups multiple `User` records (e.g. one adult "family admin" plus dependents).
Booking on behalf of a family member requires the acting user's JWT to carry a matching
`family_id` and a role permitting it (`family_admin` can act for any member; a `patient` role can
only act for themselves) — enforced by auth-service at family-member-resolution time and
re-validated by appointment-service before booking (never trust the claim alone for a
state-mutating action affecting another person's data).

## Transport & secrets

- TLS terminates at the edge (Traefik in production; plain HTTP locally between containers on the
  Docker network, which is not the public network).
- Secrets (DB passwords, JWT signing keys, payment gateway keys, LLM API keys) are never
  committed — `.env.example` per service documents required variables with placeholder values;
  real values come from environment variables locally and from Kubernetes Secrets / a secrets
  manager in production (see `infra/k8s/base/<service>/kustomization.yaml` secretGenerator
  pattern).
- LLM provider API keys (OpenAI/Gemini/Azure) are config-gated and simply absent in local dev —
  `shared_py.llm.factory` raises a clear `LLMProviderError` rather than silently falling back,
  so a misconfigured provider fails loudly instead of leaking a different provider's behavior.

## Data protection (India/DPDP considerations)

Health data is sensitive personal data under India's Digital Personal Data Protection Act (DPDP)
2023. Design implications carried into later milestones: encryption at rest for
`doctor_db`/`lab_db`/`appointment_db`/`payment_db` (via managed Postgres encryption in
production), field-level encryption for particularly sensitive fields (diagnosis notes, if ever
stored), data-retention policies per data category, and an explicit consent record before sharing
health data with a third party (e.g. an insurance suggestion in recommendation-service). These are
tracked as Milestone 5 (Production Hardening) work items in
[../production-readiness-checklist.md](../production-readiness-checklist.md) — not yet
implemented in Milestone 0.

## Rate limiting & abuse prevention

Enforced at the Traefik layer (per-IP, per-route) for unauthenticated endpoints (login, OTP
request) and at the service layer (per-user, via Redis token bucket) for authenticated
write-heavy endpoints (appointment creation, payment intents) — implemented per-service starting
Milestone 5; `shared_py.errors.RateLimitedError` (429) is already available for services that
implement this earlier.

## Circuit breaking & resilience

Synchronous cross-service calls (Appointment → Doctor/Lab, AI Conversation → everything) apply a
circuit breaker + bounded retry with jitter around the HTTPX client (a per-service concern using
a small helper each service can add — not yet a `shared_py` module, since retry/backoff policy is
genuinely different per call — e.g. Doctor availability lookups are safe to retry, appointment
creation is not without an idempotency key).
