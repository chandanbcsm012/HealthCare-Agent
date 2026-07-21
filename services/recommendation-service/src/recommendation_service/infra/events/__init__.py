"""Placeholder for EventConsumer wiring (topic constants, payload schemas).

recommendation-service is a pure event/catalog *consumer* (see
docs/services/recommendation-service/README.md): `healthcare.appointment.*`,
`healthcare.doctor.availability-changed.v1`, `healthcare.lab.availability-changed.v1`. No consumer
is wired up yet in Milestone 0 — real recommendation generation triggered off these events lands
in Milestone 4 alongside the ML/LLM logic that decides what to recommend.
"""

from __future__ import annotations
