"""Domain-specific errors for notification-service. Subclasses of `shared_py.errors.AppError` so
they flow through the standard error envelope (see `shared_py.errors.register_exception_handlers`).

Milestone 0 only needs the generic `NotFoundError` from `shared_py.errors` directly (raised from
`domain/services.py`); this module is a placeholder for domain-specific codes (e.g.
`UnsupportedChannelError`, `TemplateNotFoundError`) that land alongside real provider integration
in Milestone 2.
"""

from __future__ import annotations
