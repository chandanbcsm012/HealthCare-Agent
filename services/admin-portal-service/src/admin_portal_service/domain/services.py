"""Use-case orchestration (the "application layer"). Framework-free: routers call these
functions and translate the result/raised `AppError` into an HTTP response.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from shared_py.errors import NotFoundError

from admin_portal_service.domain.models import OnboardingRequest
from admin_portal_service.domain.repository import OnboardingRequestRepository


async def create_onboarding_request(
    repository: OnboardingRequestRepository,
    *,
    entity_type: str,
    submitted_data: dict[str, Any],
) -> OnboardingRequest:
    """Record a new onboarding submission. Milestone 0 always lands in `SUBMITTED` status —
    review/approval workflow transitions land in Milestone 4."""
    return await repository.create(entity_type=entity_type, submitted_data=submitted_data)


async def get_onboarding_request(
    repository: OnboardingRequestRepository, request_id: UUID
) -> OnboardingRequest:
    request = await repository.get_by_id(request_id)
    if request is None:
        raise NotFoundError(
            f"Onboarding request {request_id} not found",
            details={"onboarding_request_id": str(request_id)},
        )
    return request
