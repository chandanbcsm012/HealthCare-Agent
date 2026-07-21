"""Thin async wrapper over doctor-service's `GET /api/v1/doctors` — the one real tool call this
Milestone 0 skeleton makes to another service. Never a direct DB call (see
docs/architecture/09-langgraph-workflows.md, "Tool wrappers (MCP)").

Coded against the documented contract in
`services/doctor-service/src/doctor_service/api/v1/doctors_router.py` /
`services/doctor-service/src/doctor_service/api/v1/schemas.py` (list endpoint returns
`shared_py.pagination.Page[DoctorOut]`, i.e. `{"items": [...], "page", "size", "total",
"total_pages"}`, filterable by `specialty` and `city` query params) — doctor-service is being
built in parallel and may not be reachable yet; this wrapper degrades to an empty list rather than
raising, so a down/not-yet-deployed doctor-service never crashes the LangGraph `call_tools` node.

Used both by the LangGraph `call_tools` node (`graph/nodes.py`) and by the MCP server
(`mcp_server.py`) as the same underlying capability exposed two ways (chat vs. A2A/MCP).
"""

from __future__ import annotations

from typing import Any

import httpx
import structlog

from ai_conversation_service.config import get_settings

logger = structlog.get_logger()


async def search_doctors(
    specialty: str | None = None, city: str | None = None
) -> list[dict[str, Any]]:
    """`GET {doctor_service_url}/api/v1/doctors?specialty=...&city=...`, returning the `items`
    list. Returns `[]` (and logs a warning) on any connection/HTTP error rather than raising, so a
    doctor-service outage degrades the conversation gracefully instead of crashing the graph.
    """
    settings = get_settings()
    params = {k: v for k, v in {"specialty": specialty, "city": city}.items() if v}
    url = f"{settings.doctor_service_url.rstrip('/')}/api/v1/doctors"

    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        logger.warning("doctor_service_call_failed", error=str(exc), url=url, params=params)
        return []

    body = response.json()
    items = body.get("items", [])
    return items if isinstance(items, list) else []
