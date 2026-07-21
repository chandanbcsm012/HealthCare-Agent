"""auth-service settings.

Milestone 0: no service-specific fields beyond `BaseAppSettings` yet. `jwt_private_key_path` /
`jwt_public_key_path` (or an equivalent KMS reference) land in Milestone 1 alongside real JWT
issuance — see `api/v1/jwks_router.py` for the placeholder this will replace.
"""

from __future__ import annotations

from functools import lru_cache

from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    pass


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="auth-service")
