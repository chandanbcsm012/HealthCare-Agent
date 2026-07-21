# frontend

**Status**: Milestone 0 skeleton — a real, working scaffold (not a toy): the chat-first landing
page, theming, UI primitives, and one real end-to-end data flow against a live backend service.
Feature-complete UI (all flows in
[../../architecture/12-ux-flows.md](../../architecture/12-ux-flows.md)) lands across Milestones
1-4 as backend services land. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

The Next.js application: chat interface, doctor/lab search, booking flow, appointment dashboard,
family management, notification center, and the admin UI. Full layout in
[../../architecture/07-frontend-architecture.md](../../architecture/07-frontend-architecture.md).

## What exists today (Milestone 0)

- **`/` — chat-first landing page** (`src/app/page.tsx`, `src/components/domain/chat-landing.tsx`):
  the large centered heading, chat input, and three quick-action chips from wireframe #1 in
  [12-ux-flows.md](../../architecture/12-ux-flows.md). Submit is intentionally non-functional (the
  AI conversation service doesn't exist yet) — it simulates the request lifecycle
  (disabled input, spinner-in-button) so the interaction's loading/disabled states are real and
  visible, not just styled.
- **`/doctors` — the one real end-to-end data flow** (`src/app/doctors/page.tsx`): a live `GET` to
  doctor-service's `/api/v1/doctors` through the Traefik gateway, using
  `@healthcare/shared-ts`'s `createApiClient` (never `fetch` directly — see `src/lib/api-client.ts`).
  Implements all four states from the frontend architecture doc's per-screen contract: loading
  (skeleton cards matching the final card layout, not a spinner), empty (no doctors onboarded yet,
  with a next-step hint), error (with a retry button wired to React Query's `refetch`), and success
  (a responsive card grid: name, specialty, city, rating).
- **Root layout & theming** (`src/app/layout.tsx`): header with logo, a search input placeholder, a
  "Sign in" button placeholder, and a light/dark theme toggle. Theme is a `data-theme` attribute on
  `<html>` (matching the shared Tailwind preset's `darkMode: ["selector", '[data-theme="dark"]']`),
  persisted to `localStorage`, applied synchronously by a small inline script before first paint to
  avoid a flash of the wrong theme. No theming library.
- **UI primitives** (`src/components/ui/`): `Button`, `Card` (+ `CardHeader`/`CardTitle`/
  `CardDescription`/`CardContent`/`CardFooter`), and `Skeleton`, hand-written (not generated via the
  Shadcn CLI) using the shared design tokens' spacing/radius/typography scale, composed the way
  Shadcn components are (variant/size props over a base, a `cn()` classnames helper in
  `src/lib/cn.ts`).

## How theming works

`src/app/globals.css` defines the semantic CSS custom properties the shared Tailwind preset
expects (`--color-background`, `--color-surface`, `--color-surface-raised`, `--color-border`,
`--color-foreground`, `--color-foreground-muted`, `--color-primary`, `--color-primary-foreground`,
`--color-success`, `--color-warning`, `--color-danger`, `--color-info` — see
`semanticColorVars` in
[shared/shared-ts/src/design-tokens/tokens.ts](../../../shared/shared-ts/src/design-tokens/tokens.ts))
under `:root` (light) and `[data-theme="dark"]` (dark). `tailwind.config.ts` pulls in
`@healthcare/shared-ts/tailwind-preset`, which maps Tailwind color classes (`bg-surface`,
`text-foreground-muted`, ...) to `var(--color-*)`, so switching the `data-theme` attribute repaints
the whole app with no rebuild. `src/components/theme-toggle.tsx` is the only piece of client-side
theme logic; it flips the attribute and writes the choice to `localStorage`.

## API access pattern

Every backend call goes through `@healthcare/shared-ts`'s `createApiClient`
(`src/lib/api-client.ts`), one instance routed through Traefik's gateway path convention
(`/api/<service>/api/v1/...` — see `infra/traefik/dynamic/middlewares.yml`'s
`strip-api-prefix` and each service's Traefik labels in
`infra/docker-compose/docker-compose.yml`). Components never call `fetch` directly. Server state is
React Query exclusively (`src/app/providers.tsx`, `src/hooks/use-doctors.ts`) — no Redux/Zustand
duplicating server data, per the frontend architecture doc.

**Flagged**: response types (`src/types/doctor.ts`) are hand-declared as a temporary
Milestone-0 stopgap mirroring doctor-service's `DoctorOut` schema, because
`shared/shared-ts/src/types/generated/` currently only contains a `.gitkeep` — no service has
published an OpenAPI spec for `make generate-types` to consume yet. This is called out inline in
`src/types/doctor.ts`; switch to the generated type the moment one exists rather than letting it
drift.

## Run standalone

```bash
make dev SERVICE=frontend   # or: pnpm --filter frontend dev
pnpm --filter frontend lint
pnpm --filter frontend typecheck
pnpm --filter frontend test
```

Set `NEXT_PUBLIC_API_BASE_URL` (see `.env.example`) to point at a running Traefik gateway; the
default (`http://localhost:8880/api`) matches the local docker-compose stack's
`TRAEFIK_HTTP_HOST_PORT`.

## Test runner

`vitest` is included as a devDependency with one real test (`src/lib/cn.test.ts`, covering the
`cn()` classnames helper). Component/integration testing (React Testing Library, MSW for mocking
`createApiClient` calls) is deliberately deferred rather than added speculatively: this milestone
has exactly one data-fetching component (`/doctors`) and its four states are simple enough to
verify by inspection during review; adding a test harness for a single component would be
scaffolding for its own sake. Revisit once `/doctors` grows filters/pagination or a second
data-fetching screen lands.

## Deferred (by design, Milestone 0 scope)

Per the frontend architecture doc's full target stack
([07-frontend-architecture.md](../../architecture/07-frontend-architecture.md)), the following are
intentionally not wired up yet, since the backend/data they'd render doesn't exist yet or the
task's scope was the landing page + one demo flow, not the full feature set:

- React Hook Form + Zod (no forms exist yet — family management is the first real one).
- Framer Motion (no non-trivial animation exists yet beyond CSS transitions/`animate-pulse`, which
  already respect `prefers-reduced-motion` via Tailwind's `motion-safe:`/`motion-reduce:` variants
  and a global `@media (prefers-reduced-motion: reduce)` rule in `globals.css`).
- Socket.io client / real-time (no service emits events yet).
- PWA/offline support (no appointment data exists yet to cache for offline viewing).
- Recharts (no chart data exists yet; will follow the `dataviz` skill's palette methodology on
  first use, per the architecture doc).
- `lucide-react` (Shadcn's default icon set) — a handful of hand-drawn inline SVGs
  (`src/components/icons.tsx`) cover this milestone's icons; adopt the library once the icon
  surface grows.
- The `(marketing)` / `(app)` / `(admin)` route groups from the target directory shape — only `/`
  and `/doctors` exist today; the group structure is added as the corresponding flows land, to
  avoid empty placeholder folders.

## Flagged for other owners (not fixed here — outside this task's allowed paths)

`infra/docker-compose/docker-compose.yml`'s `frontend` service sets `build.context: ../../frontend`
(scoped to this directory only). `frontend/Dockerfile` is written the standard way for a pnpm
workspace — expecting the *monorepo root* as build context, so it can `pnpm install` and resolve
the workspace dependency on `@healthcare/shared-ts` (mirroring how every backend service's
Dockerfile is invoked with `context: ../..`). See the comment at the top of `frontend/Dockerfile`
for the exact fix (`context: ../..`, `dockerfile: frontend/Dockerfile`). Not changed here since
`infra/` is outside this task's allowed edit paths.

Also in that same compose file: `NEXT_PUBLIC_API_BASE_URL` is set under the `frontend` service's
`environment:` block, which only affects the *running container*. Next.js inlines `NEXT_PUBLIC_*`
variables into the client bundle at `next build` time, so that value currently has no effect on
what ships to the browser — it would need to be passed as a `build.args:` entry instead (the
Dockerfile already declares a matching `ARG`/`ENV` pair for this — see its comments). This is
masked today only because the compose file's value and `src/lib/api-client.ts`'s hardcoded
fallback happen to be the same URL.

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md), adapted for a frontend context
(build failures, hydration mismatches, Socket.io connection issues) rather than a backend
service's DB/broker concerns.

- **`/doctors` shows the error state locally**: confirm the local stack is up
  (`docker compose -f infra/docker-compose/docker-compose.yml up traefik doctor-service postgres`)
  and that `NEXT_PUBLIC_API_BASE_URL` matches Traefik's host-mapped port
  (`TRAEFIK_HTTP_HOST_PORT`, default `8880`).
- **Theme flashes light before switching to dark on load**: check that the inline script in
  `src/app/layout.tsx` hasn't been removed/reordered — it must run in `<head>` before `<body>`
  paints.
