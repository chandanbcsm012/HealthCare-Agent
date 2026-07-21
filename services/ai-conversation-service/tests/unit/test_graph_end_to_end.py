"""Full-graph tests against a fake `LLMProvider` and a monkeypatched `search_doctors` — no Ollama,
no real HTTP calls to doctor-service. A smaller integration suite exercising the full graph
against a real local Ollama model for one or two golden conversations is left as a manual /
Milestone-1+ addition (see docs/services/ai-conversation-service/README.md).
"""

from __future__ import annotations

from typing import Any

import pytest
from ai_conversation_service.graph.build import build_conversation_graph
from ai_conversation_service.graph.state import ConversationState
from ai_conversation_service.tools import doctor_client

from tests.fakes import FakeLLMProvider


def _initial_state(content: str) -> ConversationState:
    return {
        "messages": [{"role": "user", "content": content}],
        "user_id": "user-1",
        "family_context": None,
        "intent": None,
        "entities": {},
        "plan": None,
        "tool_results": [],
        "clarification_needed": None,
        "final_response": None,
    }


@pytest.mark.asyncio
async def test_full_graph_happy_path_calls_tool_and_responds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def _fake_search_doctors(
        specialty: str | None = None, city: str | None = None
    ) -> list[dict[str, Any]]:
        return [{"id": "1", "name": "Dr. Rao", "specialty": specialty, "city": city, "rating": 4.8}]

    monkeypatch.setattr(doctor_client, "search_doctors", _fake_search_doctors)

    llm = FakeLLMProvider(
        intent="FIND_DOCTOR",
        entities={"specialty": "cardiologist", "city": "Bengaluru"},
        reply="Dr. Rao is a great fit!",
    )
    graph = build_conversation_graph(llm)

    result = await graph.ainvoke(
        _initial_state("Find me a cardiologist in Bengaluru"),
        config={"configurable": {"thread_id": "thread-happy-path"}},
    )

    assert result["intent"] == "FIND_DOCTOR"
    assert result["clarification_needed"] is None
    assert result["tool_results"][0]["tool"] == "search_doctors"
    assert result["tool_results"][0]["results"][0]["name"] == "Dr. Rao"
    assert result["final_response"] == "Dr. Rao is a great fit!"


@pytest.mark.asyncio
async def test_full_graph_asks_clarification_when_specialty_missing() -> None:
    llm = FakeLLMProvider(intent="FIND_DOCTOR", entities={})
    graph = build_conversation_graph(llm)

    result = await graph.ainvoke(
        _initial_state("I need to see a doctor"),
        config={"configurable": {"thread_id": "thread-clarify"}},
    )

    assert result["clarification_needed"] == "specialty"
    assert result["plan"] is None
    assert result["tool_results"] == []
    assert "specialty" in result["final_response"].lower()


@pytest.mark.asyncio
async def test_full_graph_handles_other_intent_without_tool_calls() -> None:
    llm = FakeLLMProvider(intent="OTHER", reply="I'm not sure I can help with that here.")
    graph = build_conversation_graph(llm)

    result = await graph.ainvoke(
        _initial_state("What's the weather like?"),
        config={"configurable": {"thread_id": "thread-other"}},
    )

    assert result["intent"] == "OTHER"
    assert result["clarification_needed"] is None
    assert result["tool_results"] == []
    assert result["final_response"] == "I'm not sure I can help with that here."
