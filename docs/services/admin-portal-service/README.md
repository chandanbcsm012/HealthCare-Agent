# admin-portal-service

**Status**: Milestone 0 skeleton only — real onboarding workflows and pricing management land in
Milestone 4. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Hospital/doctor/lab onboarding workflows, pricing management, and platform configuration. This is
the backend for the admin UI described in
[../../architecture/12-ux-flows.md](../../architecture/12-ux-flows.md#7-admin-portal-onboarding).

## Database

`admin_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#admin-portal-service-admin_db).

## Depends on

`auth-service` (JWT verification, `platform_admin`/`hospital_admin` role checks),
`doctor-service` and `lab-service` (to actually create/update onboarded entities).

## Run standalone

```bash
make dev SERVICE=admin-portal-service
make test SERVICE=admin-portal-service
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
