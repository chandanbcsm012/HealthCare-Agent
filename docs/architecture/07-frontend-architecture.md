# Frontend Architecture

## Stack

Next.js (App Router) + TypeScript + Tailwind CSS + Shadcn UI + React Query (server state) +
React Hook Form + Zod (forms/validation) + Framer Motion (animation) + Recharts (charts, per the
`dataviz` skill's palette methodology) + Socket.io client (real-time) + PWA support (installable,
offline shell for viewing existing appointments).

## Directory shape (`frontend/`)

```
frontend/
├── src/
│   ├── app/                     # App Router: route segments = URL structure
│   │   ├── (marketing)/         # public landing/chat-first entry
│   │   ├── (app)/               # authenticated shell
│   │   │   ├── dashboard/
│   │   │   ├── doctors/[id]/
│   │   │   ├── labs/[id]/
│   │   │   ├── appointments/
│   │   │   ├── chat/
│   │   │   ├── family/
│   │   │   └── notifications/
│   │   ├── (admin)/             # admin-portal-service UI
│   │   └── api/                 # Next.js route handlers ONLY for BFF concerns
│   │                             # (e.g. Socket.io upgrade, NOT business logic)
│   ├── components/
│   │   ├── ui/                  # Shadcn primitives (generated, lightly wrapped)
│   │   └── domain/               # feature components (DoctorCard, AppointmentTimeline, ...)
│   ├── hooks/                    # React Query hooks per resource (useDoctors, useAppointments)
│   ├── lib/                      # api client instantiation, socket client, query client
│   └── styles/globals.css        # semantic color CSS variables (light/dark)
├── tailwind.config.ts             # presets: [sharedPreset] from @healthcare/shared-ts
├── next.config.ts
└── package.json
```

## State management

- **Server state**: React Query exclusively — no Redux/Zustand duplicating server data.
  Query keys are namespaced per service (`["doctors", "search", params]`).
- **Client/UI state**: local component state or React Context for small, page-scoped concerns
  (chat draft text, filter panel open/closed). No global client-state store is introduced unless
  a cross-page UI concern actually demands it.
- **Real-time**: Socket.io connects once per authenticated session (in `lib/socket.ts`);
  incoming events (`appointment.status_changed`, `notification.new`) invalidate the relevant React
  Query cache entries rather than manually patching component state.

## API access

All backend calls go through `@healthcare/shared-ts`'s `createApiClient` (one instance per
service base URL, or one instance routed through the Traefik gateway path
`/api/<service>/v1/...`). Components never call `fetch` directly. Types for request/response
bodies come from `@healthcare/shared-ts/types` (generated from each service's OpenAPI spec) —
never hand-declared to avoid drift from the backend.

## Every screen implements

Loading (skeleton components, not spinners, to avoid layout shift), empty, error (with a retry
action wired to React Query's `refetch`), and success states — this is a per-component contract,
not optional polish. Optimistic updates (React Query `onMutate`) are used for low-risk, easily
reversible actions (saving a doctor, dismissing a notification) — booking/payment/cancellation
mutations wait for server confirmation given their financial/scheduling consequences.

## Accessibility & responsiveness

WCAG AA target: semantic HTML via Shadcn primitives, visible focus states, keyboard navigation
for the chat interface and booking flow, `prefers-reduced-motion` respected in Framer Motion
configs, color contrast validated against the design tokens in
[shared/shared-ts/src/design-tokens](../../shared/shared-ts/src/design-tokens). Mobile-first
breakpoints; the chat interface is the primary mobile interaction pattern (per
[12-ux-flows.md](12-ux-flows.md)).

## PWA & offline

A service worker caches the app shell and the most recently viewed appointment/doctor data for
offline viewing; booking/payment actions require connectivity and show a clear "you're offline"
state rather than silently queuing financial actions.
