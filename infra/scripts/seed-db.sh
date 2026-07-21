#!/usr/bin/env bash
# Seeds local development data for every service that defines a seed script. Domain seed data is
# owned by each service (services/<name>/scripts/seed.py or similar) — this script is just the
# fan-out convention, not a place for domain-specific seed logic.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SERVICES=(
  auth-service doctor-service lab-service appointment-service ai-conversation-service
  notification-service payment-service recommendation-service admin-portal-service analytics-service
)

for service in "${SERVICES[@]}"; do
  seed_script="${REPO_ROOT}/services/${service}/scripts/seed.py"
  if [ -f "${seed_script}" ]; then
    echo "Seeding ${service}..."
    (cd "${REPO_ROOT}/services/${service}" && uv run python scripts/seed.py)
  else
    echo "Skipping ${service} (no scripts/seed.py yet)"
  fi
done
