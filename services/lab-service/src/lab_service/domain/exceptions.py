"""Domain-specific `AppError` subclasses (docs/architecture/05-api-conventions.md#error-envelope).

Services raise these — never `HTTPException` directly — so the error envelope produced by
`shared_py.errors.register_exception_handlers` stays consistent across the platform.
"""

from __future__ import annotations

from shared_py.errors import ConflictError


class DuplicateLabCenterError(ConflictError):
    """Raised when creating a lab center whose (name, city) pair already exists."""

    code = "DUPLICATE_LAB_CENTER"
