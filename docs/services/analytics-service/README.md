# analytics-service

**Status**: Milestone 0 skeleton only — real event-sourced projections and dashboards land in
Milestone 4. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

KPI dashboards: bookings, revenue, utilization, cancellations, agent performance. A CQRS read
side built entirely from consumed events — this service never receives writes directly from user
actions.

## Database

`analytics_db` — read-optimized projections, see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#analytics-service-analytics_db).

## Depends on

No synchronous REST dependencies. Consumes essentially the entire event catalog
(`appointment.*`, `payment.*`, `notification.*`, `auth.*`, `doctor.*`, `lab.*`) — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Run standalone

```bash
make dev SERVICE=analytics-service
make test SERVICE=analytics-service
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Because this service is a pure
event consumer, most incidents trace back to consumer lag or a DLQ pile-up on one of the many
topics it subscribes to — check Redpanda consumer-group lag first.
