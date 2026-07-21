# ai-conversation-service

**Status**: Milestone 0 — a real LangGraph state machine (real LLM calls against local Ollama, one
real tool wrapper, Postgres persistence for conversations/messages, a minimal MCP server) is
implemented end to end. Multi-service tool orchestration (booking, family-member resolution,
lab search, recommendations, multi-step plans) is deferred to Milestone 3 — see
[../../milestones/roadmap.md](../../milestones/roadmap.md) and "Scoped down in Milestone 0" below.

Package name under `src/`: **`ai_conversation_service`**.

## Owns

LangGraph conversation orchestration, intent detection, entity resolution, tool-calling planning,
conversation memory, and the platform's MCP tool server (its A2A surface). Full graph design in
[../../architecture/09-langgraph-workflows.md](../../architecture/09-langgraph-workflows.md).

## Database

`ai_conversation_db` — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#ai-conversation-service-ai_conversation_db-pgvector-enabled).
Milestone 0's single Alembic migration (`alembic/versions/0001_initial.py`) creates `conversations`
and `messages` only — **no** `embedding` vector column on `messages` and **no**
`langgraph_checkpoints` table yet (see "Scoped down in Milestone 0").

## The graph (`conversation_graph`)

```
[*] -> classify_intent -> resolve_entities -> plan
plan -> ask_clarification -> [*]                      (missing a required slot)
plan -> call_tools -> call_tools -> respond -> [*]     (enough info to act; loops while plan has steps)
```

State shape (`src/ai_conversation_service/graph/state.py`), verbatim from the architecture doc:

```python
class ConversationState(TypedDict):
    messages: list[dict[str, str]]
    user_id: str
    family_context: dict | None
    intent: str | None
    entities: dict
    plan: list[str] | None
    tool_results: list[dict]
    clarification_needed: str | None
    final_response: str | None
```

Nodes (`src/ai_conversation_service/graph/nodes.py`):

| Node | What it does | LLM call? |
|---|---|---|
| `classify_intent` | Classifies the latest user message into `BOOK_APPOINTMENT` \| `FIND_DOCTOR` \| `OTHER`, parsed from a JSON completion | Yes |
| `resolve_entities` | Extracts `specialty` / `city` / `date_hint` / `time_hint` slots as JSON | Yes |
| `plan` | Rule-based: asks a clarifying question if a required slot (only `specialty`, in Milestone 0) is missing for the classified intent; otherwise builds a tool-call plan (`["search_doctors"]` or `[]`) | No |
| `ask_clarification` | Formats a clarifying question from the missing slot and ends the turn | No |
| `call_tools` | Pops and executes the next step of `plan` (only `search_doctors` exists today), loops back to itself while steps remain | No (calls the tool wrapper, not an LLM) |
| `respond` | Composes the final natural-language reply from `tool_results`, or a friendly fallback if the tool call/LLM call failed | Yes |

`classify_intent`, `resolve_entities`, and `respond` all call `shared_py.llm.get_llm_provider(settings)`
— switching `LLM_PROVIDER` (ollama/openai/gemini/azure_openai) is an env var change, never a code
change (see the architecture doc's "Provider switching" section). They're built as factory
functions (`make_classify_intent(llm)`, etc.) closing over the provider instance, so
`graph/build.py` wires the real provider in `main.py` and tests wire a deterministic fake with zero
monkeypatching of `shared_py`.

Compiled with LangGraph's in-memory `MemorySaver` checkpointer
(`src/ai_conversation_service/graph/build.py`), keyed by `thread_id = str(conversation_id)`.

## The one real tool: `search_doctors`

`src/ai_conversation_service/tools/doctor_client.py`:

```python
async def search_doctors(specialty: str | None = None, city: str | None = None) -> list[dict]
```

Calls `GET {settings.doctor_service_url}/api/v1/doctors?specialty=...&city=...` via
`httpx.AsyncClient`, coded against doctor-service's documented contract (`Page[DoctorOut]` — see
`services/doctor-service/src/doctor_service/api/v1/{doctors_router,schemas}.py`), and returns the
`items` list. Any connection/HTTP error is caught and logged as a warning; the function returns
`[]` rather than raising, so a not-yet-deployed or momentarily-down doctor-service degrades the
conversation ("sorry, couldn't find anything, try again") instead of crashing the graph.

The same function backs both the LangGraph `call_tools` node and the MCP server below — one
capability, exposed two ways (chat vs. A2A/MCP).

### MCP server (A2A surface)

`src/ai_conversation_service/mcp_server.py` exposes `search_doctors` as an MCP tool via the `mcp`
Python SDK's `FastMCP`. It is **not** mounted into the FastAPI app — run it as its own process:

```bash
uv run --package ai-conversation-service python -m ai_conversation_service.mcp_server
```

The remaining tools listed in the architecture doc (`search_labs`, `get_family_members`,
`book_appointment`, `get_recommendations`, `reschedule_appointment`, `cancel_appointment`) will be
added here once their backing services exist and multi-service orchestration is in scope
(Milestone 3).

## API

- `POST /api/v1/conversations` — `{"user_id": "<uuid>"}` -> creates and returns a `Conversation`.
- `POST /api/v1/conversations/{id}/messages` — `{"content": "<text>"}` -> persists the user
  message, reloads the full message history from Postgres, invokes the compiled graph
  (`thread_id=str(conversation_id)`), persists the resulting assistant message, and returns
  `{"message": {...}, "clarification_needed": "<slot name>" | null}`.

Unauthenticated in Milestone 0, matching every other service's Milestone 0 scope (real JWT
issuance/verification lands in Milestone 1).

## Testing — no live Ollama required

Per the architecture doc's "Testing" section, graph tests run every node in isolation with a fake
`shared_py.llm.base.LLMProvider` (`tests/fakes.py::FakeLLMProvider`) — it looks at the *system*
prompt to tell which node is calling (`classify_intent`'s prompt contains "Classifier",
`resolve_entities`'s contains "Extract") and returns whatever canned intent/entities/reply it was
constructed with, so each scenario is just "construct one `FakeLLMProvider`". `search_doctors` is
monkeypatched over `ai_conversation_service.tools.doctor_client.search_doctors` wherever a test
needs it (`call_tools` calls it via the module object specifically so this works without threading
a tool-fn parameter through `build_conversation_graph`).

- `tests/unit/test_graph_nodes.py` — `classify_intent` for a few canned intents;
  `plan`/`route_after_plan` routing to `ask_clarification` vs. `call_tools`; `call_tools`
  executing (and gracefully degrading on a failing) `search_doctors`.
- `tests/unit/test_graph_end_to_end.py` — the full compiled graph, fake LLM + monkeypatched
  `search_doctors`, asserting `final_response` for the happy path, the clarification path, and the
  `OTHER`-intent (no tool call) path.
- `tests/api/test_health.py`, `tests/api/test_conversations.py` — real Postgres via
  `shared_py.testing.postgres_container` + `shared_py.testing.build_async_client`, with
  `app.state.graph` replaced by a graph built against `FakeLLMProvider` (see `tests/conftest.py`)
  so the API test suite doesn't need Ollama either.

### Manually testing against live Ollama

1. `make setup-ollama` (first time only) to pull the default model (`llama3.2:3b`).
2. `make dev SERVICE=ai-conversation-service` (or run `uvicorn ai_conversation_service.main:app`
   directly with `.env` pointing `OLLAMA_BASE_URL` at a running Ollama instance).
3. `POST /api/v1/conversations` with a `user_id`, then `POST .../messages` with e.g.
   `{"content": "I need to find a cardiologist in Bengaluru"}` and inspect the assistant reply —
   this exercises `classify_intent`, `resolve_entities`, and `respond` against the real model, and
   `call_tools` against whatever `DOCTOR_SERVICE_URL` points at (returns `[]` gracefully if
   doctor-service isn't up).

## Scoped down in Milestone 0

- **Checkpointer**: LangGraph's in-memory `MemorySaver`, not a Postgres-backed checkpointer. A
  `TODO(milestone-3)` in `graph/build.py` and `infra/db/models.py` marks where a
  `LANGGRAPH_CHECKPOINTS`-backed checkpointer (per the ERD in
  [10-database-schema.md](../../architecture/10-database-schema.md)) would replace it — needed so
  a paused `ask_clarification` turn survives a process restart, which in-memory doesn't.
  Cross-turn history in the meantime is just the `messages` table, reloaded per request.
- **No `embedding` column** on `messages` — semantic recall over long history isn't needed until
  the graph does more than single-turn tool planning.
- **One tool wrapper** (`search_doctors`) instead of the full set in the architecture doc
  (`search_labs`, `get_family_members`, `book_appointment`, `get_recommendations`,
  `reschedule_appointment`, `cancel_appointment`) — those need lab-service, auth-service's
  family-member endpoints, and appointment-service to exist first.
- **`plan` is pure rule-based logic**, no LLM fallback for genuinely ambiguous cases (e.g. picking
  between two strong candidate doctors) — the architecture doc calls for "rule-based + LLM
  fallback"; the fallback path is deferred alongside multi-step plans.
- **No family-member resolution** — `family_context` exists in the state shape but nothing
  populates it yet (needs auth-service's family-member endpoints).
- **Unauthenticated API** — no JWT verification dependency wired in yet, consistent with every
  other service's Milestone 0 scope.

## Depends on

`doctor-service` (via `search_doctors`, the one real tool wrapper — called over REST, never a
direct DB call). Future milestones add `auth-service` (JWT verification, family member
resolution), `lab-service`, `appointment-service`, `recommendation-service` — all via MCP tool
wrappers over REST, per the "Tool wrappers" section of
[../../architecture/09-langgraph-workflows.md](../../architecture/09-langgraph-workflows.md).
Will consume `healthcare.appointment.booked.v1` / `.cancelled.v1` to narrate outcomes back into
chat once appointment-service and the event bus wiring exist.

## LLM Provider

Uses `shared_py.llm.get_llm_provider()` — Ollama by default (no API key required locally).
Switching to OpenAI/Gemini/Azure OpenAI is a `LLM_PROVIDER` env var change only, per
[../../architecture/09-langgraph-workflows.md#provider-switching](../../architecture/09-langgraph-workflows.md).

## Run standalone

```bash
make dev SERVICE=ai-conversation-service
make setup-ollama   # first time only
make test SERVICE=ai-conversation-service
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Graph tests run against a fake
`LLMProvider` (no Ollama dependency); only manual testing (above) needs a live Ollama model.
