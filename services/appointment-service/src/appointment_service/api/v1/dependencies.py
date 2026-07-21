"""Shared FastAPI dependencies for `api/v1/*_router.py` modules.

`get_current_user` is built once, at import time, from this service's own settings — a stable
module-level function object so tests can override it via
`app.dependency_overrides[get_current_user] = ...` (see docs/architecture/06-security-model.md and
`shared_py.security.build_current_user_dependency`). Never verify JWTs by hand in a route.
"""

from __future__ import annotations

from shared_py.security import build_current_user_dependency

from appointment_service.config import get_settings

get_current_user = build_current_user_dependency(get_settings().auth_jwks_url)
