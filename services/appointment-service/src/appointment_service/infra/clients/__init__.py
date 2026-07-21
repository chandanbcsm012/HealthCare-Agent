"""HTTPX clients for calling other services synchronously (doctor-service /
lab-service availability checks during booking — see
docs/architecture/03-data-flow/booking-flow.md).

Deferred to Milestone 2 alongside the booking saga: Milestone 0's create endpoint does not call
out to doctor-service/lab-service to validate slot availability yet.
"""

from __future__ import annotations
