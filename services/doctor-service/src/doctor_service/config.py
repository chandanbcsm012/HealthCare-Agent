"""doctor-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Doctor-search-specific
knobs (e.g. embedding similarity thresholds) land in Milestone 1 alongside real semantic search.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="doctor-service")
