# LangGraph Workflows

Only **ai-conversation-service** owns a LangGraph state machine — it is the single place
conversational planning/tool-calling happens. Other services that use an LLM (e.g.
recommendation-service composing a natural-language explanation) call the LLM Factory directly
for a single-shot generation; they do not need their own graph, and should call
ai-conversation-service via A2A/REST if they need multi-turn planning rather than duplicating
graph logic.

## Graph: `conversation_graph` (ai-conversation-service)

```mermaid
stateDiagram-v2
    [*] --> classify_intent
    classify_intent --> resolve_entities
    resolve_entities --> plan
    plan --> ask_clarification: ambiguous / missing info
    ask_clarification --> [*]: wait for user reply
    plan --> call_tools: enough info to act
    call_tools --> call_tools: multi-step plan (e.g. search then book)
    call_tools --> respond
    respond --> [*]
```

### State

```python
class ConversationState(TypedDict):
    messages: list[dict]              # full chat history (LangGraph checkpointer persists this)
    user_id: str
    family_context: dict | None        # resolved family member, if the request is on their behalf
    intent: str | None                 # BOOK_APPOINTMENT | FIND_DOCTOR | CANCEL | RESCHEDULE | ...
    entities: dict                     # extracted slots: specialty, date, time_window, location, ...
    plan: list[str] | None             # ordered tool-call plan, e.g. ["search_doctors", "book_appointment"]
    tool_results: list[dict]
    clarification_needed: str | None
    final_response: str | None
```

### Nodes

| Node | Responsibility | Uses |
|---|---|---|
| `classify_intent` | Single LLM call classifying the user's message into one of a fixed intent set | `shared_py.llm.get_llm_provider` |
| `resolve_entities` | Extract structured slots (specialty, relative date, time window, family member reference) from the message + prior turns | LLM structured-output call (Pydantic schema as the response format) |
| `plan` | Decide: ask a clarifying question, or proceed with a tool-call plan. Only asks when genuinely ambiguous (>1 strong candidate, missing required slot) — never asks for information already available in context | Rule-based + LLM fallback |
| `ask_clarification` | Formats a clarifying question and ends the turn, waiting for the user's next message (graph resumes from a LangGraph checkpoint) | — |
| `call_tools` | Executes the planned tool calls in order via MCP tool wrappers (below); loops back to itself if the plan has more steps | Tool wrappers |
| `respond` | Composes the final natural-language reply from `tool_results` | LLM |

### Memory / checkpointing

LangGraph's checkpointer persists `ConversationState` per `thread_id` (= conversation id) into
`ai_conversation_db` (a Postgres-backed checkpointer), so a multi-turn conversation — including a
paused `ask_clarification` turn — survives across requests/process restarts, and prior
conversation history is available for entity resolution ("book the same doctor as last time").

### Tool wrappers (MCP)

`call_tools` invokes a set of MCP-exposed tools, each a thin wrapper over another service's REST
API (never a direct DB call):

- `search_doctors(specialty, city, available_after, female_only, ...)` → doctor-service
- `search_labs(test_name, city, max_price, home_collection)` → lab-service
- `get_family_members(relation)` → auth-service
- `book_appointment(doctor_id | lab_id, slot, family_member_id)` → appointment-service
- `get_recommendations(context)` → recommendation-service
- `reschedule_appointment(appointment_id, new_slot)` / `cancel_appointment(appointment_id)` →
  appointment-service

ai-conversation-service runs a minimal MCP server exposing these same tools, so external
agents/A2A callers can invoke platform capabilities through the standard MCP protocol rather than
only through the chat UI — this is the platform's A2A surface.

### Provider switching

`classify_intent`, `resolve_entities`, and `respond` all call `shared_py.llm.get_llm_provider()` —
switching from Ollama to OpenAI/Gemini/Azure is a `LLM_PROVIDER` env var change, never a code
change in any node.

### Testing

Graph tests run each node function in isolation with a fake `LLMProvider` (deterministic
canned responses) and fake tool wrappers (no real HTTP calls) to assert routing logic
(classify → plan → clarify-or-act) without depending on Ollama being up; a smaller set of
integration tests runs the full graph against a real local Ollama model for one or two golden
conversations.
