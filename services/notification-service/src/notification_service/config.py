"""notification-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Per-channel provider
credentials (SendGrid/Twilio/WhatsApp Business API keys) and per-channel retry policy land in
Milestone 2 alongside real delivery — see `api/v1/notifications_router.py` and `consumer.py` for
the stubs those will replace.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="notification-service")
