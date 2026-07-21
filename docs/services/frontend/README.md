# frontend

**Status**: Milestone 0 skeleton only — feature-complete UI (all flows in
[../../architecture/12-ux-flows.md](../../architecture/12-ux-flows.md)) lands across Milestones
1-4 as backend services land. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

The Next.js application: chat interface, doctor/lab search, booking flow, appointment dashboard,
family management, notification center, and the admin UI. Full layout in
[../../architecture/07-frontend-architecture.md](../../architecture/07-frontend-architecture.md).

## Depends on

All backend services via Traefik (`/api/<service>/v1/...`), through
`@healthcare/shared-ts`'s `createApiClient` — never calls `fetch` directly from components.

## Run standalone

```bash
make dev SERVICE=frontend   # or: pnpm --filter frontend dev
pnpm --filter frontend test
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md), adapted for a frontend context
(build failures, hydration mismatches, Socket.io connection issues) rather than a backend
service's DB/broker concerns.
