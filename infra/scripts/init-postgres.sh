#!/usr/bin/env bash
# Runs automatically via docker-entrypoint-initdb.d on first Postgres container start.
# Creates one database per service (ADR 0001) and enables pgvector where needed.
set -euo pipefail

DATABASES=(
  auth_db
  doctor_db
  lab_db
  appointment_db
  ai_conversation_db
  notification_db
  payment_db
  recommendation_db
  admin_db
  analytics_db
)

PGVECTOR_DATABASES=(
  doctor_db
  ai_conversation_db
  recommendation_db
)

for db in "${DATABASES[@]}"; do
  echo "Creating database: ${db}"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-EOSQL
    SELECT 'CREATE DATABASE ${db}' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${db}')\gexec
EOSQL
done

for db in "${PGVECTOR_DATABASES[@]}"; do
  echo "Enabling pgvector extension on: ${db}"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "${db}" <<-EOSQL
    CREATE EXTENSION IF NOT EXISTS vector;
EOSQL
done
