"""Domain-specific errors for recommendation-service. Subclasses of `shared_py.errors.AppError`
so they flow through the standard error envelope (see
`shared_py.errors.register_exception_handlers`).

Milestone 0 doesn't need any domain-specific error codes yet — both endpoints either succeed or
raise generic validation errors handled automatically by FastAPI/`shared_py.errors`. This module
is a placeholder for codes that land alongside real recommendation-generation logic in
Milestone 4 (e.g. an `UpstreamCatalogUnavailableError` if doctor-service/lab-service can't be
reached while generating suggestions).
"""

from __future__ import annotations
