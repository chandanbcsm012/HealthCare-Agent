"""Minimal MCP server — the platform's A2A surface
(docs/architecture/09-langgraph-workflows.md: "ai-conversation-service runs a minimal MCP server
exposing these same tools, so external agents/A2A callers can invoke platform capabilities through
the standard MCP protocol rather than only through the chat UI").

Milestone 0 exposes exactly one tool, `search_doctors`, mirroring `tools/doctor_client.py` (same
signature, same graceful-degradation-on-error behavior). The remaining tools listed in the
LangGraph doc (`search_labs`, `get_family_members`, `book_appointment`,
`get_recommendations`, `reschedule_appointment`, `cancel_appointment`) land in Milestone 3 once
their backing services exist and real multi-service tool orchestration is in scope.

Runs as its own process, separate from the FastAPI app (`main.py`) — it is not mounted into the
HTTP app:

    uv run python -m ai_conversation_service.mcp_server
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ai_conversation_service.tools.doctor_client import search_doctors

mcp = FastMCP("ai-conversation-service")


@mcp.tool()
async def search_doctors_tool(
    specialty: str | None = None, city: str | None = None
) -> list[dict[str, Any]]:
    """Search doctor-service for doctors matching an optional specialty and/or city.

    Returns an empty list (never raises) if doctor-service is unreachable.
    """
    return await search_doctors(specialty=specialty, city=city)


if __name__ == "__main__":
    mcp.run()
