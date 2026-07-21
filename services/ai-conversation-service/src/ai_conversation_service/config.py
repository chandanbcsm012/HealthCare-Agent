"""ai-conversation-service settings.

Adds `doctor_service_url`, read by the `search_doctors` tool wrapper (`tools/doctor_client.py`)
and the MCP server (`mcp_server.py`). Every other field — including all `llm_*` / `ollama_*`
fields used by the LangGraph nodes via `shared_py.llm.get_llm_provider` — comes from
`BaseAppSettings`; see docs/architecture/09-langgraph-workflows.md#provider-switching.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from shared_py.config import BaseAppSettings


class Settings(BaseAppSettings):
    doctor_service_url: str = Field(
        default="http://doctor-service:8000",
        description="Base URL for doctor-service, called by the `search_doctors` tool wrapper.",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings(service_name="ai-conversation-service")
