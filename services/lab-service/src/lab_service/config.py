"""lab-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Pricing/currency defaults,
availability-window config, etc. land in Milestone 1 alongside `LabPackage` / `PackagePricing` /
`LabAvailabilitySlot`.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="lab-service")
