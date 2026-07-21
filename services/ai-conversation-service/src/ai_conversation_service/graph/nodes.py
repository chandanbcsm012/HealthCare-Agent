"""Node functions for `conversation_graph`
(docs/architecture/09-langgraph-workflows.md#graph-conversation_graph-ai-conversation-service).

`classify_intent`, `resolve_entities`, and `respond` each need an `LLMProvider` instance, so they
are exposed as factory functions (`make_classify_intent(llm)`, etc.) that close over it and return
the actual async node function `graph.add_node(...)` registers — this is what lets `graph/build.py`
wire real `shared_py.llm.get_llm_provider(settings)` in `main.py` while tests wire a deterministic
fake (see `tests/fakes.py`) without any monkeypatching. `plan`, `ask_clarification`, and the
routing predicates are pure/rule-based per the spec and need no LLM, so they're plain module-level
functions.

`call_tools` is the exception: it calls `ai_conversation_service.tools.doctor_client.search_doctors`
via the module object (`doctor_client.search_doctors(...)`, not a bound reference captured at
import time) specifically so tests can `monkeypatch.setattr(doctor_client, "search_doctors", fake)`
without needing to thread a tool-fn parameter through `build_conversation_graph`.
"""

from __future__ import annotations

import json
import re
from collections.abc import Awaitable, Callable
from typing import Any

import structlog
from shared_py.llm.base import LLMProvider

from ai_conversation_service.graph.state import ConversationState
from ai_conversation_service.tools import doctor_client

logger = structlog.get_logger()

VALID_INTENTS = ("BOOK_APPOINTMENT", "FIND_DOCTOR", "OTHER")

# Required slots per intent that `plan` will ask a clarifying question about if missing. Only
# `specialty` is required in Milestone 0 (the only tool wired up is `search_doctors`); Milestone 3
# (family member resolution, date/time slot-locking, ...) will grow this table alongside the
# additional tool wrappers listed in the LangGraph doc.
REQUIRED_SLOTS: dict[str, tuple[str, ...]] = {
    "BOOK_APPOINTMENT": ("specialty",),
    "FIND_DOCTOR": ("specialty",),
}

CLARIFICATION_PROMPTS: dict[str, str] = {
    "specialty": (
        "Which specialty are you looking for — e.g. cardiologist, dermatologist, pediatrician?"
    ),
}

NodeFn = Callable[[ConversationState], Awaitable[dict[str, Any]]]


def _last_user_content(messages: list[dict[str, str]]) -> str:
    for message in reversed(messages):
        if message.get("role") == "user":
            return message.get("content", "")
    return ""


def _extract_json(text: str) -> dict[str, Any]:
    """Best-effort JSON object extraction from an LLM completion, tolerant of markdown code
    fences or a little surrounding prose — real LLMs (even when instructed to return only JSON)
    don't always comply exactly."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    candidate = match.group(0) if match else text
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def make_classify_intent(llm: LLMProvider) -> NodeFn:
    """Single LLM call classifying the user's latest message into the fixed intent set."""

    system_prompt = (
        "You are an intent Classifier for a healthcare appointment assistant. Classify the "
        "user's latest message into exactly one of: BOOK_APPOINTMENT, FIND_DOCTOR, OTHER. "
        'Respond with ONLY a JSON object of the form {"intent": "<INTENT>"} — no prose, no '
        "markdown."
    )

    async def classify_intent(state: ConversationState) -> dict[str, Any]:
        last_message = _last_user_content(state.get("messages", []))
        try:
            raw = await llm.generate(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": last_message},
                ],
                temperature=0.0,
            )
            intent = _extract_json(raw).get("intent")
        except Exception as exc:  # noqa: BLE001 - a flaky LLM call must not crash the graph
            logger.warning("classify_intent_llm_call_failed", error=str(exc))
            intent = None

        if intent not in VALID_INTENTS:
            intent = "OTHER"
        return {"intent": intent}

    return classify_intent


def make_resolve_entities(llm: LLMProvider) -> NodeFn:
    """LLM structured-output call extracting slots (specialty, city, date/time hints) from the
    user's latest message."""

    system_prompt = (
        "Extract structured slots from the user's latest message for a healthcare appointment "
        "assistant. Respond with ONLY a JSON object with exactly these keys: "
        '"specialty" (string or null), "city" (string or null), "date_hint" (string or null, '
        'e.g. "next Friday"), "time_hint" (string or null, e.g. "after 5pm"). Use null for '
        "anything not mentioned. No prose, no markdown."
    )

    async def resolve_entities(state: ConversationState) -> dict[str, Any]:
        last_message = _last_user_content(state.get("messages", []))
        try:
            raw = await llm.generate(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": last_message},
                ],
                temperature=0.0,
            )
            entities = _extract_json(raw)
        except Exception as exc:  # noqa: BLE001 - a flaky LLM call must not crash the graph
            logger.warning("resolve_entities_llm_call_failed", error=str(exc))
            entities = {}

        # Drop explicit nulls so `entities.get("specialty")` reads the same as "not present".
        entities = {k: v for k, v in entities.items() if v is not None}
        return {"entities": entities}

    return resolve_entities


def plan_node(state: ConversationState) -> dict[str, Any]:
    """Rule-based routing: ask a clarifying question only when a required slot for the
    classified intent is genuinely missing; otherwise build the tool-call plan. No LLM call in
    Milestone 0 — see docs/architecture/09-langgraph-workflows.md ("Rule-based + LLM fallback");
    the LLM fallback (for genuinely ambiguous cases rule-based logic can't resolve, e.g. picking
    between two strong candidate doctors) is deferred to Milestone 3 alongside multi-step plans.
    """
    intent = state.get("intent") or "OTHER"
    entities = state.get("entities") or {}
    required = REQUIRED_SLOTS.get(intent, ())
    missing = [slot for slot in required if not entities.get(slot)]

    if missing:
        return {"plan": None, "clarification_needed": missing[0]}

    if intent in REQUIRED_SLOTS:
        return {"plan": ["search_doctors"], "clarification_needed": None}

    return {"plan": [], "clarification_needed": None}


def route_after_plan(state: ConversationState) -> str:
    return "ask_clarification" if state.get("clarification_needed") else "call_tools"


def ask_clarification_node(state: ConversationState) -> dict[str, Any]:
    """Formats a clarifying question from the missing slot and ends the turn (the graph edges to
    END from here) — the user's next message resumes via a fresh `classify_intent` invocation
    against the same `thread_id`, see `graph/build.py`."""
    slot = state.get("clarification_needed") or "a few more details"
    question = CLARIFICATION_PROMPTS.get(slot, f"Could you clarify the {slot}?")
    return {"final_response": question}


def make_call_tools() -> NodeFn:
    """Executes the next step of `state["plan"]` and pops it, looping back to itself (via
    `route_after_call_tools`) while steps remain — Milestone 0 only ever plans a single
    `search_doctors` step, but the loop-until-empty shape matches the multi-step plan
    (search-then-book) Milestone 3 will add more tool wrappers to."""

    async def call_tools(state: ConversationState) -> dict[str, Any]:
        plan = list(state.get("plan") or [])
        tool_results = list(state.get("tool_results") or [])

        if not plan:
            return {"tool_results": tool_results, "plan": []}

        tool_name, *remaining = plan
        entities = state.get("entities") or {}

        if tool_name == "search_doctors":
            try:
                results = await doctor_client.search_doctors(
                    specialty=entities.get("specialty"), city=entities.get("city")
                )
            except Exception as exc:  # noqa: BLE001 - a tool failure must not crash the graph
                logger.warning("search_doctors_tool_failed", error=str(exc))
                results = []
            tool_results.append({"tool": "search_doctors", "results": results})
        else:
            logger.warning("unsupported_tool_in_plan", tool=tool_name)
            tool_results.append({"tool": tool_name, "results": [], "error": "unsupported_tool"})

        return {"tool_results": tool_results, "plan": remaining}

    return call_tools


def route_after_call_tools(state: ConversationState) -> str:
    return "call_tools" if state.get("plan") else "respond"


def make_respond(llm: LLMProvider) -> NodeFn:
    """Composes the final natural-language reply from `tool_results`, or a friendly fallback if
    the tool call failed/returned nothing / the LLM call itself fails."""

    system_prompt = (
        "You are a friendly healthcare appointment assistant. Compose a concise, natural "
        "language reply to the user using ONLY the tool results JSON provided as fact — never "
        "invent doctors, availability, or details not present in it. If the tool results are "
        "empty or indicate a failure, apologize briefly and suggest trying again or rephrasing."
    )

    async def respond(state: ConversationState) -> dict[str, Any]:
        last_message = _last_user_content(state.get("messages", []))
        tool_results = state.get("tool_results") or []
        user_content = (
            f"User request: {last_message}\nTool results (JSON): {json.dumps(tool_results)}"
        )
        try:
            reply = await llm.generate(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.3,
            )
            reply = reply.strip()
        except Exception as exc:  # noqa: BLE001 - a flaky LLM call must not crash the graph
            logger.warning("respond_llm_call_failed", error=str(exc))
            reply = ""

        if not reply:
            reply = (
                "Sorry, I'm having trouble reaching the assistant right now. Please try again "
                "in a moment."
            )
        return {"final_response": reply}

    return respond
