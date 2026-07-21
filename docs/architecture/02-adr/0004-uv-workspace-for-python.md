# ADR 0004: `uv` workspace (not Poetry, not per-service venvs) for Python

## Status
Accepted.

## Context
10 Python services + `shared/shared-py` need: (a) fast, consistent dependency resolution during
parallel development by multiple agents, (b) genuine per-service dependency isolation in the
built Docker image, and (c) each service still independently owning its own `pyproject.toml`
(name, version, dependency list) with no cross-service coupling.

## Decision
A root `pyproject.toml` declares a `[tool.uv.workspace]` with members `shared/shared-py` and
`services/*`, resolved into one root `uv.lock`. Each service keeps its own `pyproject.toml`. Dev
time uses `uv sync --all-packages` (or `--package <service>`); Docker builds use
`uv sync --frozen --package <service> --no-dev`, producing a runtime image containing only that
service's resolved dependencies plus `shared-py`.

## Consequences
- One lockfile means `shared-py` and all 10 consumers always resolve against a mutually
  compatible dependency set during development — no "works on agent A's machine, breaks on
  agent B's" drift.
- `uv sync --frozen --package <service>` at Docker build time still produces a genuinely isolated
  runtime artifact per service — the workspace is a dev-time convenience, not a deploy-time
  coupling.
- `uv` was already the fastest available option in this environment (confirmed present,
  `0.11.19`), and its native workspace support (Cargo-style) is a first-class feature, not a
  plugin.

## Alternatives considered
- **Poetry**: no native Cargo-style workspace; multi-package repos need path dependencies with
  independent per-package locks (drift risk) or third-party plugins to approximate this.
- **Plain per-service venvs**: 10x independent dependency resolution with no easy way to consume
  `shared-py` in-repo without publishing it to a registry or path-hacking `sys.path` — pure
  friction with no isolation benefit gained (Docker already provides real isolation at build
  time).
