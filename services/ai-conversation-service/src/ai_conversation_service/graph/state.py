"""`ConversationState` — the LangGraph state shape for `conversation_graph`, verbatim from
docs/architecture/09-langgraph-workflows.md.
"""

from __future__ import annotations

from typing import Any, TypedDict


class ConversationState(TypedDict):
    messages: list[dict[str, str]]  # full chat history; OpenAI-style [{role, content}, ...]
    user_id: str
    family_context: dict[str, Any] | None  # resolved family member, on their behalf (Milestone 3+)
    intent: str | None  # BOOK_APPOINTMENT | FIND_DOCTOR | OTHER (Milestone 0 fixed set)
    entities: dict[str, Any]  # extracted slots: specialty, city, date_hint, time_hint, ...
    plan: list[str] | None  # ordered tool-call plan, e.g. ["search_doctors"]
    tool_results: list[dict[str, Any]]
    clarification_needed: str | None
    final_response: str | None
