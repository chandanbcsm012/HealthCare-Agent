# ADR 0003: Traefik (not NGINX) as the local/edge API gateway

## Status
Accepted.

## Context
The platform needs a single entry point that routes to 10 independently-owned backend services
plus the frontend, while those services are being scaffolded and iterated on in parallel by
multiple agents — service ports and instance counts change frequently during development.

## Decision
Use Traefik with the Docker provider (label-based auto-discovery). Each service's
`docker-compose.yml` entry carries `traefik.http.routers.*` labels; Traefik picks up new/changed
services automatically without a static config edit or reload.

## Consequences
- No hand-maintained upstream/server block to keep in sync as services are added — directly
  supports the "12 parallel agents" development model.
- Built-in dashboard (`:8080`) gives immediate visibility into which services are registered and
  healthy — useful when debugging a newly-scaffolded service's routing.
- Traefik has a first-class Kubernetes Ingress Controller (and Gateway API support), so the same
  routing mental model (labels/annotations, not hand-written config files) carries directly into
  `infra/k8s/` — no re-learning a second gateway model for production.
- Rate limiting, circuit breaking, and retry middleware are configured declaratively per-router in
  `infra/traefik/dynamic/` as those cross-cutting concerns are implemented (Milestone 5).

## Alternatives considered
- **NGINX**: mature and fast, but static config (or nginx-proxy's Docker-socket-watching addon)
  is a worse fit for a Docker-label-native workflow, and its Kubernetes story (Ingress-NGINX) is a
  separate mental model from its standalone reverse-proxy config.
- **Kong / Envoy-based gateways**: more powerful (plugin ecosystems, service mesh integration)
  but heavier operationally than this stage of the platform needs; revisit if/when a service
  mesh (mTLS between services) becomes a requirement (Milestone 6).
