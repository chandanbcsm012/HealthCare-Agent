# notification-service

**Status**: Milestone 0 skeleton only — real email/SMS/WhatsApp/push delivery, reminders, and DLQ
handling land in Milestone 2. See [../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

Notification delivery across email, SMS, WhatsApp, and push channels; scheduled reminders;
per-channel retry policy; dead-letter handling for undeliverable notifications.

## Database

`notification_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#notification-service-notification_db).

## Depends on

`auth-service` (recipient lookup). Consumes `healthcare.appointment.*`, `healthcare.payment.*`,
`healthcare.auth.user-registered.v1`, and `healthcare.notification.requested.v1` — see
[../../architecture/04-event-catalog.md](../../architecture/04-event-catalog.md).

## Run standalone

```bash
make dev SERVICE=notification-service
make test SERVICE=notification-service
```

## Events published

`healthcare.notification.delivery-failed.v1`.

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md), particularly the "Messages
piling up in a DLQ topic" section — this service is the primary consumer surface where a
downstream provider outage (SMS gateway, WhatsApp Business API) shows up first.
