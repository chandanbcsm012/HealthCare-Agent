## What & why

<!-- One or two sentences: what changed, and the problem/need it addresses. -->

## Scope check

- [ ] This PR only touches `services/<one-service>/` and/or `docs/services/<one-service>/`
      (or `frontend/`), **or** it's a dedicated `shared/`-only change reviewed by platform owners
      per `docs/milestones/parallel-agent-plan.md`.
- [ ] No direct cross-service database access was introduced.
- [ ] Any new Kafka topic is added to `docs/architecture/04-event-catalog.md` in this PR.
- [ ] Any new/changed REST endpoint follows `docs/architecture/05-api-conventions.md`.

## Testing

- [ ] `make lint` passes
- [ ] `make test SERVICE=<service>` passes
- [ ] New behavior has unit/integration/API test coverage

## Verification

<!-- How did you confirm this works? Commands run, screenshots for UI changes, etc. -->
