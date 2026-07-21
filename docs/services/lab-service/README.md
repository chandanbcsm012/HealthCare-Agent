# lab-service

**Status**: Milestone 0 skeleton only — full CRUD, pricing, and availability management land in
Milestone 1. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Lab centers, diagnostic packages, pricing, home collection availability, and lab slot
availability.

## Database

`lab_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#lab-service-lab_db).

## Depends on

`auth-service` (JWT verification only).

## Run standalone

```bash
make dev SERVICE=lab-service
make test SERVICE=lab-service
```

## API summary

See `/docs` (Swagger) once the service is running, or
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

## Events published

`healthcare.lab.availability-changed.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
