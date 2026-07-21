"""Domain-specific errors for ai-conversation-service. Subclasses of `shared_py.errors.AppError`
so they flow through the standard error envelope (see
`shared_py.errors.register_exception_handlers`).

Milestone 0 only needs the generic `NotFoundError` from `shared_py.errors` directly (raised from
`domain/services.py` when a conversation id doesn't exist) — this module is a placeholder for
domain-specific codes that land alongside real multi-service tool orchestration in Milestone 3
(e.g. a `ToolExecutionFailedError` distinguishing a downstream-service outage from a bad plan).
"""

from __future__ import annotations
