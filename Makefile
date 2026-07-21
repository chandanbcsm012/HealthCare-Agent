SHELL := /bin/bash
COMPOSE := docker compose -f infra/docker-compose/docker-compose.yml
COMPOSE_OBS := $(COMPOSE) -f infra/docker-compose/docker-compose.observability.yml
SERVICES := auth-service doctor-service lab-service appointment-service ai-conversation-service \
            notification-service payment-service recommendation-service admin-portal-service analytics-service

.PHONY: help up down dev logs ps setup-ollama up-observability down-observability \
        migrate test lint fmt sync generate-types

help:
	@echo "Common targets:"
	@echo "  make up                         - start core stack (db, cache, broker, ollama, gateway, all services, frontend)"
	@echo "  make down                       - stop core stack"
	@echo "  make dev SERVICE=doctor-service  - start infra deps + one service for inner-loop development"
	@echo "  make logs SERVICE=doctor-service - tail logs for one service"
	@echo "  make up-observability            - start Prometheus/Grafana/Loki/Jaeger/OTel collector"
	@echo "  make setup-ollama                - pull the default local LLM + embedding models once"
	@echo "  make migrate SERVICE=doctor-service - run alembic upgrade head for one service"
	@echo "  make test SERVICE=doctor-service    - run pytest for one service"
	@echo "  make sync                        - uv sync the whole workspace"
	@echo "  make generate-types               - regenerate shared-ts types from each service's OpenAPI"

up:
	$(COMPOSE) up -d

down:
	$(COMPOSE) down

ps:
	$(COMPOSE) ps

dev:
	@if [ -z "$(SERVICE)" ]; then echo "Usage: make dev SERVICE=<service-name>"; exit 1; fi
	$(COMPOSE) up -d postgres redis redpanda ollama traefik $(SERVICE) frontend

logs:
	@if [ -z "$(SERVICE)" ]; then $(COMPOSE) logs -f; else $(COMPOSE) logs -f $(SERVICE); fi

up-observability:
	$(COMPOSE_OBS) --profile observability up -d

down-observability:
	$(COMPOSE_OBS) --profile observability down

setup-ollama:
	docker compose -f infra/docker-compose/docker-compose.yml exec ollama ollama pull llama3.2:3b
	docker compose -f infra/docker-compose/docker-compose.yml exec ollama ollama pull nomic-embed-text

migrate:
	@if [ -z "$(SERVICE)" ]; then echo "Usage: make migrate SERVICE=<service-name>"; exit 1; fi
	cd services/$(SERVICE) && uv run alembic upgrade head

test:
	@if [ -z "$(SERVICE)" ]; then \
		for s in $(SERVICES); do echo "== $$s =="; (cd services/$$s && uv run pytest) || exit 1; done; \
	else \
		cd services/$(SERVICE) && uv run pytest; \
	fi

lint:
	uv run ruff check .
	uv run mypy .
	pnpm turbo lint

fmt:
	uv run ruff format .

sync:
	uv sync --all-packages

generate-types:
	pnpm run generate:types
