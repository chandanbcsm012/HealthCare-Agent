# ADR 0002: Redpanda (not Kafka+ZooKeeper) for local event streaming

## Status
Accepted (local development; production broker choice deferred).

## Context
The platform needs a Kafka-protocol event broker for the event catalog
([04-event-catalog.md](../04-event-catalog.md)). Ten services (and 10+ parallel development
agents) need to start it quickly and reliably on a laptop.

## Decision
Use Redpanda in Docker Compose. `shared_py.events` uses `aiokafka`, which speaks the Kafka wire
protocol and works against Redpanda with zero code changes.

## Consequences
- Single container (no separate ZooKeeper/KRaft-controller split needed for one broker node) —
  starts in seconds and uses roughly a third of the memory of a Kafka+ZooKeeper pair.
- Redpanda Console (under the `kafka-ui` Compose profile) gives every agent a topic/message
  browser for debugging events independently, without needing a shared staging broker.
- Production broker choice (self-hosted Kafka, Confluent Cloud, MSK, or Redpanda Cloud) is
  intentionally deferred — since all are wire-protocol compatible with `aiokafka`, switching is
  an infrastructure/ops decision, not an application code change.

## Alternatives considered
- **Kafka + ZooKeeper**: the "canonical" choice, but heavier locally for no local-dev benefit;
  still a fully valid production choice, hence not rejected outright, just not the local default.
- **In-memory/fake broker for all local dev**: rejected — we want agents to exercise real
  producer/consumer/DLQ behavior (retry, offset commit, partitioning) locally, not just in CI.
