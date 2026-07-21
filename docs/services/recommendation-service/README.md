# recommendation-service

**Status**: Milestone 0 skeleton only — real recommendation logic lands in Milestone 4. See
[../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Nearby hospital/doctor recommendations, alternative slot suggestions, health package
recommendations, and insurance suggestions.

## Database

`recommendation_db` (pgvector enabled) — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#recommendation-service-recommendation_db-pgvector-enabled).

## Depends on

`doctor-service`, `lab-service`, `appointment-service` (catalog/booking data via REST). Consumes
`healthcare.appointment.*`, `healthcare.doctor.availability-changed.v1`,
`healthcare.lab.availability-changed.v1` — a pure event/catalog consumer, so it can be built any
time after the event catalog is frozen without needing the producing services feature-complete.

## Run standalone

```bash
make dev SERVICE=recommendation-service
make test SERVICE=recommendation-service
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md).
