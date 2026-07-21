# @healthcare/shared-ts

Cross-cutting frontend infrastructure consumed by `frontend/`. No page components, no
business-logic hooks — see [CONTRIBUTING.md](../../CONTRIBUTING.md) for the full boundary.

- **`api-client`** — `createApiClient({ baseUrl, getAuthToken, onUnauthorized })`: a fetch
  wrapper with correlation-ID propagation, bearer-token injection, retry/backoff on idempotent
  requests, and error-envelope parsing into `ApiError` (mirrors `shared_py.errors`).
- **`types`** — TypeScript types generated per-service from OpenAPI (`make generate-types`).
  Files under `types/generated/` are build artifacts; never hand-edit them.
- **`design-tokens`** — spacing/typography/radius/motion scales and a Tailwind preset
  (`tailwind-preset`) implementing the semantic light/dark color variables. Chart/data-viz colors
  are deliberately not included here — follow the `dataviz` skill's palette methodology when a
  service adds its first chart.

## Commands

```bash
pnpm test        # vitest
pnpm typecheck    # tsc --noEmit
pnpm lint         # eslint
```
