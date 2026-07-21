#!/usr/bin/env bash
# Provisions every topic in docs/architecture/04-event-catalog.md against the local Redpanda
# broker. Run via: docker compose -f infra/docker-compose/docker-compose.yml exec redpanda \
#   bash /scripts/create-kafka-topics.sh
set -euo pipefail

TOPICS=(
  healthcare.appointment.booked.v1
  healthcare.appointment.rescheduled.v1
  healthcare.appointment.cancelled.v1
  healthcare.appointment.waitlisted.v1
  healthcare.payment.completed.v1
  healthcare.payment.failed.v1
  healthcare.payment.refunded.v1
  healthcare.notification.requested.v1
  healthcare.notification.delivery-failed.v1
  healthcare.doctor.availability-changed.v1
  healthcare.lab.availability-changed.v1
  healthcare.auth.user-registered.v1
  healthcare.auth.family-member-added.v1
)

for topic in "${TOPICS[@]}"; do
  echo "Ensuring topic: ${topic}"
  rpk topic create "${topic}" --partitions 6 --replicas 1 2>/dev/null || echo "  (already exists)"
  rpk topic create "${topic}.dlq" --partitions 3 --replicas 1 2>/dev/null || echo "  (dlq already exists)"
done

echo "Done. Current topics:"
rpk topic list
