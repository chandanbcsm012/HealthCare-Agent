"""admin-portal-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. Fields for the
document-storage backend (e.g. `document_storage_bucket`) and downstream service base URLs
(`doctor_service_base_url`, `lab_service_base_url`) land alongside real onboarding workflows in
Milestone 4 — see `docs/services/admin-portal-service/README.md`.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="admin-portal-service")
