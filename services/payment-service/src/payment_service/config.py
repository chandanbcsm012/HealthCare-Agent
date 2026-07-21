"""payment-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Gateway credentials (UPI/card
processor API keys, webhook signing secrets) land in Milestone 2 alongside real gateway
integration — see `infra/clients/` (not yet populated) for where those HTTPX clients will live.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="payment-service")
