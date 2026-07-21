# doctor-service

**Status**: Milestone 0 skeleton only — full CRUD, search, and availability management land in
Milestone 1. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Doctors, hospitals, clinics, schedules, availability slots, and doctor search (including
PGVector-backed semantic search).

## Database

`doctor_db` (pgvector enabled) — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#doctor-service-doctor_db-pgvector-enabled).

## Depends on

`auth-service` (JWT verification only, via `shared_py.security`).

## Run standalone

```bash
make dev SERVICE=doctor-service
make test SERVICE=doctor-service
```

## API summary

See `/docs` (Swagger) once the service is running, or
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md).

## Events published

`healthcare.doctor.availability-changed.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
