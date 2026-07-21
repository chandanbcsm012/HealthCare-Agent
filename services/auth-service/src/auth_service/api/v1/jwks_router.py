"""`GET /.well-known/jwks.json` — placeholder JWKS document.

Every other service's `shared_py.security.build_current_user_dependency(jwks_url)` fetches this
endpoint to verify JWTs auth-service issues. Milestone 0 has no real JWT issuance yet, so this
returns an empty key set: a real endpoint (not a 404) so downstream services can wire up their
verification dependency against a live URL today.

Milestone 1 TODO: generate a real RSA keypair (or integrate a KMS), publish the public key(s) here
in JWK format, and sign access/refresh tokens with the private key in `domain/services.py` (token
issuance) — see docs/architecture/06-security-model.md.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

router = APIRouter(tags=["jwks"])


@router.get("/.well-known/jwks.json", include_in_schema=False)
async def get_jwks() -> dict[str, list[Any]]:
    return {"keys": []}
