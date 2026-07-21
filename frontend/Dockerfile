# syntax=docker/dockerfile:1
#
# Standard multi-stage Next.js build for a pnpm workspace, using `output: "standalone"`
# (frontend/next.config.ts) to keep the runtime image small.
#
# Build context: this Dockerfile is built with the *monorepo root* as context (the standard
# pattern for a pnpm/turborepo workspace, so `pnpm install` can resolve and link the workspace
# dependency `@healthcare/shared-ts`) — see infra/docker-compose/docker-compose.yml's frontend
# service (`context: ../..`, `dockerfile: frontend/Dockerfile`), mirroring how every backend
# service's Dockerfile is wired.
#
#   docker build -f frontend/Dockerfile -t frontend .
#
# Node 22 (not 20) is required here: pnpm 11.x (pinned in package.json's `packageManager` field)
# needs Node >=22.13 — it fails at install time on Node 20 with
# `Error [ERR_UNKNOWN_BUILTIN_MODULE]: No such built-in module: node:sqlite`.

FROM node:22-alpine AS base
RUN corepack enable && corepack prepare pnpm@11.15.1 --activate

# ---------------------------------------------------------------- deps -----
FROM base AS deps
WORKDIR /app

# Copy only the manifests needed to resolve the workspace dependency graph, so this layer is
# cached until a package.json/lockfile actually changes.
COPY pnpm-workspace.yaml package.json pnpm-lock.yaml* ./
COPY frontend/package.json ./frontend/package.json
COPY shared/shared-ts/package.json ./shared/shared-ts/package.json

RUN pnpm install --frozen-lockfile --filter frontend...

# -------------------------------------------------------------- builder ----
FROM base AS builder
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
# Without this, pnpm's pre-build dependency status check tries to interactively confirm pruning
# node_modules and fails with ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY in a non-interactive
# Docker build (there's no real staleness — deps were just copied from the `deps` stage).
ENV CI=true

# NEXT_PUBLIC_* variables are inlined into the client bundle at `next build` time — setting them
# under docker-compose's `environment:` (runtime only, as infra/docker-compose/docker-compose.yml
# currently does for NEXT_PUBLIC_API_BASE_URL) has no effect on what actually ships to the
# browser. To make this configurable per environment, pass it as a Docker build arg instead:
#   docker build --build-arg NEXT_PUBLIC_API_BASE_URL=... -f frontend/Dockerfile .
# (docker-compose would need a matching `build.args:` entry — not added here, see the flagged
# infra/ note above and docs/services/frontend/README.md.) Falls back to src/lib/api-client.ts's
# own default if not supplied, which is why local docker-compose works today despite this gap.
ARG NEXT_PUBLIC_API_BASE_URL
ENV NEXT_PUBLIC_API_BASE_URL=${NEXT_PUBLIC_API_BASE_URL}

COPY --from=deps /app/node_modules ./node_modules
COPY --from=deps /app/frontend/node_modules ./frontend/node_modules
COPY --from=deps /app/shared/shared-ts/node_modules ./shared/shared-ts/node_modules
COPY . .

RUN pnpm --filter frontend build

# -------------------------------------------------------------- runtime -----
FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV NEXT_TELEMETRY_DISABLED=1
ENV PORT=3000
ENV HOSTNAME=0.0.0.0

RUN addgroup --system --gid 1001 nodejs && adduser --system --uid 1001 nextjs

# `output: "standalone"` traces only the production dependency graph into `.next/standalone`, but
# deliberately excludes static assets and `public/` — those are copied in explicitly. Paths keep
# the monorepo-relative shape because next.config.ts sets `outputFileTracingRoot` to the repo root.
COPY --from=builder /app/frontend/public ./frontend/public
COPY --from=builder --chown=nextjs:nodejs /app/frontend/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/frontend/.next/static ./frontend/.next/static

USER nextjs
EXPOSE 3000

CMD ["node", "frontend/server.js"]
