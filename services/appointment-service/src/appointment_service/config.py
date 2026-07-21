"""appointment-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Redis-backed slot-lock
TTLs, the Kafka topic names this service produces to, and doctor-service/lab-service client base
URLs land in Milestone 2 alongside the real booking saga (see
docs/architecture/03-data-flow/booking-flow.md).
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="appointment-service")
