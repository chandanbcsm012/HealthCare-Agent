"""analytics-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Milestone 4 will likely add
fields for dashboard-specific tuning (e.g. materialized-view refresh intervals) once full KPI
depth lands.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="analytics-service")
