# ai-conversation-service

**Status**: Milestone 0 skeleton only — the full LangGraph graph, MCP tool server, and
memory/checkpointing land in Milestone 3. See
[../../milestones/roadmap.md](../../milestones/roadmap.md).

## Owns

LangGraph conversation orchestration, intent detection, entity resolution, tool-calling planning,
conversation memory, and the platform's MCP tool server (its A2A surface). Full graph design in
[../../architecture/09-langgraph-workflows.md](../../architecture/09-langgraph-workflows.md).

## Database

`ai_conversation_db` (pgvector enabled) — see
[../../architecture/10-database-schema.md](../../architecture/10-database-schema.md#ai-conversation-service-ai_conversation_db-pgvector-enabled).

## Depends on

`auth-service` (JWT verification, family member resolution), `doctor-service`, `lab-service`,
`appointment-service`, `recommendation-service` (all called via MCP tool wrappers over REST — see
the LangGraph doc's "Tool wrappers" section). Consumes `healthcare.appointment.booked.v1` /
`.cancelled.v1` to narrate outcomes back into chat.

## LLM Provider

Uses `shared_py.llm.get_llm_provider()` — Ollama by default (no API key required locally).
Switching to OpenAI/Gemini/Azure OpenAI is a `LLM_PROVIDER` env var change only, per
[../../architecture/09-langgraph-workflows.md](../../architecture/09-langgraph-workflows.md#provider-switching).

## Run standalone

```bash
make dev SERVICE=ai-conversation-service
make setup-ollama   # first time only
make test SERVICE=ai-conversation-service
```

## Troubleshooting / Runbook

Follow [../../runbooks/TEMPLATE.md](../../runbooks/TEMPLATE.md). Graph tests should run against a
fake `LLMProvider` (no Ollama dependency); only the smaller integration suite needs a live Ollama
model.
