import { createApiClient } from "@healthcare/shared-ts";

// Browser-facing base URL, routed through the Traefik gateway's path convention
// (`/api/<service>/api/v1/...` — the outer `/api/<service>` prefix is stripped by Traefik's
// `strip-api-prefix` middleware before the request reaches the service, see
// infra/traefik/dynamic/middlewares.yml and infra/docker-compose/docker-compose.yml). Falls back
// to the docker-compose default (Traefik's host-mapped HTTP port) for local, non-containerized
// `next dev` runs.
const DEFAULT_API_BASE_URL = "http://localhost:8880/api";

/**
 * Single shared `@healthcare/shared-ts` API client instance, routed through the gateway. Per
 * docs/architecture/07-frontend-architecture.md, components never call `fetch` directly — every
 * backend call goes through this (or a future per-service instance, if base URLs ever diverge).
 */
export const apiClient = createApiClient({
  baseUrl: process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL,
});
