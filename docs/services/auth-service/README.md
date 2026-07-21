# auth-service

**Status**: Milestone 0 skeleton only — real JWT issuance, RBAC, and family-member management
land in Milestone 1. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Users, family members, sessions/refresh tokens, RBAC roles, JWT issuance, and the `/.well-known/jwks.json`
endpoint every other service verifies tokens against.

## Database

`auth_db` — see [../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#auth-service-auth_db).

## Depends on

Nothing (the only service with zero cross-service dependencies) — this is deliberate, since it
must be usable before any other service exists.

## Run standalone

```bash
make dev SERVICE=auth-service
make test SERVICE=auth-service
```

## API summary

See `/docs` (Swagger) once the service is running, or
[../../architecture/05-api-conventions.md](../../architecture/05-api-conventions.md) for the
platform-wide conventions this service's routes follow.

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md); fill in service-specific detail
as the service matures past the Milestone 0 skeleton.
