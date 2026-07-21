"""Placeholder for outbound HTTPX clients to doctor-service, lab-service, and appointment-service.

recommendation-service depends on these services for catalog/booking data (see
docs/services/recommendation-service/README.md), but no real generation logic calls them yet in
Milestone 0 — `POST /api/v1/recommendations` just persists whatever the caller gives it. Real
clients land in Milestone 4 alongside the recommendation-generation use cases that need them.
"""

from __future__ import annotations
