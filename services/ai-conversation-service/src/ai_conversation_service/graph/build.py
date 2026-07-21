"""Compiles `conversation_graph`
(docs/architecture/09-langgraph-workflows.md#graph-conversation_graph-ai-conversation-service):

    [*] -> classify_intent -> resolve_entities -> plan
    plan -> ask_clarification -> [*]           (ambiguous / missing info)
    plan -> call_tools -> call_tools -> respond -> [*]   (enough info to act)

Checkpointer: LangGraph's in-memory `MemorySaver`, keyed by `thread_id` (the caller — see
`api/v1/conversations_router.py` — passes `thread_id=str(conversation_id)` on every `ainvoke`).

TODO(milestone-3): swap `MemorySaver` for a Postgres-backed checkpointer against
`ai_conversation_db` (the `LANGGRAPH_CHECKPOINTS` table sketched in
docs/architecture/10-database-schema.md, not created by this milestone's Alembic migration) once
this proves out — needed for checkpoints to survive a process restart, which in-memory obviously
doesn't.
"""

from __future__ import annotations

from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from shared_py.llm.base import LLMProvider

from ai_conversation_service.graph.nodes import (
    ask_clarification_node,
    make_call_tools,
    make_classify_intent,
    make_resolve_entities,
    make_respond,
    plan_node,
    route_after_call_tools,
    route_after_plan,
)
from ai_conversation_service.graph.state import ConversationState


def build_conversation_graph(llm_provider: LLMProvider) -> Any:
    """Builds and compiles the graph against the given `LLMProvider` — production code
    (`main.py`) passes `shared_py.llm.get_llm_provider(settings)`; tests pass a deterministic fake
    (`tests.fakes.FakeLLMProvider`) so graph tests never require a live Ollama instance.

    Return type is the LangGraph-version-specific `CompiledStateGraph` (or `CompiledGraph` in
    older releases); annotated `Any` here rather than pinning an import path that has moved
    across langgraph versions.
    """
    graph = StateGraph(ConversationState)

    # Every node function returns a partial state update (`dict[str, Any]`, merged into
    # `ConversationState` by LangGraph at runtime) rather than a fully-populated `ConversationState`
    # — the standard LangGraph node pattern. The installed langgraph version's `add_node` overloads
    # are invariant on the node's return type matching its `NodeInputT` exactly, which doesn't model
    # this partial-update pattern; the `type: ignore`s below suppress that stub mismatch, not a
    # real bug (LangGraph's runtime merges these dicts correctly regardless).
    graph.add_node("classify_intent", make_classify_intent(llm_provider))  # type: ignore[call-overload]
    graph.add_node("resolve_entities", make_resolve_entities(llm_provider))  # type: ignore[call-overload]
    graph.add_node("plan", plan_node)
    graph.add_node("ask_clarification", ask_clarification_node)
    graph.add_node("call_tools", make_call_tools())  # type: ignore[arg-type]
    graph.add_node("respond", make_respond(llm_provider))  # type: ignore[arg-type]

    graph.set_entry_point("classify_intent")
    graph.add_edge("classify_intent", "resolve_entities")
    graph.add_edge("resolve_entities", "plan")
    graph.add_conditional_edges(
        "plan",
        route_after_plan,
        {"ask_clarification": "ask_clarification", "call_tools": "call_tools"},
    )
    graph.add_edge("ask_clarification", END)
    graph.add_conditional_edges(
        "call_tools",
        route_after_call_tools,
        {"call_tools": "call_tools", "respond": "respond"},
    )
    graph.add_edge("respond", END)

    return graph.compile(checkpointer=MemorySaver())
