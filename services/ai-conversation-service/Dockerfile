FROM python:3.12-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /uvx /usr/local/bin/
WORKDIR /app
COPY . .
RUN uv sync --frozen --package ai-conversation-service --no-dev

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /app /app
ENV PATH="/app/.venv/bin:$PATH"
WORKDIR /app/services/ai-conversation-service
EXPOSE 8000
CMD ["uvicorn", "ai_conversation_service.main:app", "--host", "0.0.0.0", "--port", "8000"]

# The MCP server (the platform's A2A surface, src/ai_conversation_service/mcp_server.py) is a
# separate process, not started by this image's CMD — run it via:
#   uv run --package ai-conversation-service python -m ai_conversation_service.mcp_server
