"""recommendation-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Real recommendation
generation in Milestone 4 will likely add fields for the LLM/embedding provider used to rank
candidates (`BaseAppSettings` already carries generic `llm_provider`/`embedding_provider` fields)
and possibly HTTPX client base URLs for doctor-service/lab-service/appointment-service if those
aren't resolved via service discovery.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="recommendation-service")
