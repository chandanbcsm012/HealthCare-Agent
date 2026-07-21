"""Domain-specific errors for analytics-service. Subclasses of `shared_py.errors.AppError` so
they flow through the standard error envelope (see
`shared_py.errors.register_exception_handlers`).

Milestone 0 has no domain-specific error codes yet — this is a placeholder for ones that land
alongside full KPI-dashboard depth in Milestone 4 (e.g. an "unsupported aggregation window"
error once endpoints grow date-range filters).
"""

from __future__ import annotations
