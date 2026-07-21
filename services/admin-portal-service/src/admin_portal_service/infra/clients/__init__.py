"""HTTPX clients for calling other services from admin-portal-service.

Milestone 0 doesn't call anyone yet. Milestone 4 is expected to add clients for doctor-service and
lab-service so approving an onboarding request can actually create the hospital/doctor/lab record
those services own (see `docs/services/admin-portal-service/README.md`, "Depends on").
"""

from __future__ import annotations
