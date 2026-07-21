"""Node-level unit tests, each run in isolation with a fake `LLMProvider` (deterministic canned
responses) or fake tool wrapper (no real HTTP calls) — see
docs/architecture/09-langgraph-workflows.md#testing.
"""

from __future__ import annotations

from typing import Any, cast

import pytest
from ai_conversation_service.graph.nodes import (
    ask_clarification_node,
    make_call_tools,
    make_classify_intent,
    make_resolve_entities,
    plan_node,
    route_after_call_tools,
    route_after_plan,
)
from ai_conversation_service.graph.state import ConversationState
from ai_conversation_service.tools import doctor_client

from tests.fakes import FakeLLMProvider


def _state(**overrides: object) -> ConversationState:
    base: ConversationState = {
        "messages": [{"role": "user", "content": "I need a cardiologist"}],
        "user_id": "user-1",
        "family_context": None,
        "intent": None,
        "entities": {},
        "plan": None,
        "tool_results": [],
        "clarification_needed": None,
        "final_response": None,
    }
    base.update(overrides)  # type: ignore[typeddict-item]
    return base


@pytest.mark.asyncio
@pytest.mark.parametrize("canned_intent", ["BOOK_APPOINTMENT", "FIND_DOCTOR", "OTHER"])
async def test_classify_intent_routes_canned_responses(canned_intent: str) -> None:
    node = make_classify_intent(FakeLLMProvider(intent=canned_intent))

    result = await node(_state())

    assert result["intent"] == canned_intent


@pytest.mark.asyncio
async def test_classify_intent_falls_back_to_other_on_unknown_value() -> None:
    node = make_classify_intent(FakeLLMProvider(intent="SOMETHING_UNEXPECTED"))

    result = await node(_state())

    assert result["intent"] == "OTHER"


@pytest.mark.asyncio
async def test_resolve_entities_parses_canned_json() -> None:
    node = make_resolve_entities(
        FakeLLMProvider(entities={"specialty": "dermatologist", "city": "Pune"})
    )

    result = await node(_state())

    assert result["entities"]["specialty"] == "dermatologist"
    assert result["entities"]["city"] == "Pune"


def test_plan_routes_to_ask_clarification_when_slot_missing() -> None:
    state = _state(intent="FIND_DOCTOR", entities={})

    update = plan_node(state)
    state.update(update)  # type: ignore[typeddict-item]

    assert route_after_plan(state) == "ask_clarification"
    assert state["clarification_needed"] == "specialty"
    assert state["plan"] is None


def test_plan_routes_to_call_tools_when_slots_present() -> None:
    state = _state(intent="FIND_DOCTOR", entities={"specialty": "cardiologist"})

    update = plan_node(state)
    state.update(update)  # type: ignore[typeddict-item]

    assert route_after_plan(state) == "call_tools"
    assert state["plan"] == ["search_doctors"]
    assert state["clarification_needed"] is None


def test_plan_skips_tools_for_other_intent() -> None:
    state = _state(intent="OTHER", entities={})

    update = plan_node(state)
    state.update(update)  # type: ignore[typeddict-item]

    assert route_after_plan(state) == "call_tools"
    assert state["plan"] == []


def test_ask_clarification_formats_question_about_missing_slot() -> None:
    state = _state(clarification_needed="specialty")

    update = ask_clarification_node(state)

    assert "specialty" in update["final_response"].lower()


@pytest.mark.asyncio
async def test_call_tools_invokes_search_doctors_and_pops_plan(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def _fake_search_doctors(
        specialty: str | None = None, city: str | None = None
    ) -> list[dict[str, Any]]:
        return [
            {"id": "1", "name": "Dr. Fake", "specialty": specialty, "city": city, "rating": 4.5}
        ]

    monkeypatch.setattr(doctor_client, "search_doctors", _fake_search_doctors)

    node = make_call_tools()
    state = _state(plan=["search_doctors"], entities={"specialty": "cardiologist"})

    result = await node(state)

    assert result["plan"] == []
    assert result["tool_results"][0]["tool"] == "search_doctors"
    assert result["tool_results"][0]["results"][0]["name"] == "Dr. Fake"

    merged = cast(ConversationState, {**state, **result})
    assert route_after_call_tools(merged) == "respond"


@pytest.mark.asyncio
async def test_call_tools_degrades_gracefully_on_tool_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def _raising_search_doctors(
        specialty: str | None = None, city: str | None = None
    ) -> list[dict[str, Any]]:
        raise RuntimeError("doctor-service unreachable")

    monkeypatch.setattr(doctor_client, "search_doctors", _raising_search_doctors)

    node = make_call_tools()
    state = _state(plan=["search_doctors"], entities={"specialty": "cardiologist"})

    result = await node(state)

    assert result["tool_results"][0]["results"] == []
