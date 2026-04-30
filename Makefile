SHELL := /bin/sh

COMPOSE_DEV ?= docker-compose.dev.yml
COMPOSE_PROD ?= docker-compose.yml

API_HOST ?= 127.0.0.1
API_PORT ?= 8000
WEB_PORT ?= 5173

API_URL ?= http://$(API_HOST):$(API_PORT)
WEB_URL ?= http://localhost:$(WEB_PORT)
PUBLIC_BASE_URL ?= $(API_URL)
VITE_PROXY_TARGET ?= $(API_URL)
VITE_API_BASE_URL ?= $(API_URL)

API_UV := uv run --project apps/api --extra dev
WEB_DIR := apps/web

.DEFAULT_GOAL := help

.PHONY: help
help: ## Show available make targets
	@grep -E '^[a-zA-Z0-9_.-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "%-24s %s\n", $$1, $$2}'

.PHONY: dev
dev: ## Run API and web dev servers together; override API_PORT=8001 when 8000 is busy
	$(MAKE) -j2 dev-api dev-web API_PORT=$(API_PORT) WEB_PORT=$(WEB_PORT) PUBLIC_BASE_URL=$(PUBLIC_BASE_URL) VITE_PROXY_TARGET=$(VITE_PROXY_TARGET)

.PHONY: dev-8001
dev-8001: ## Run local dev servers with API on 8001 to avoid port 8000 conflicts
	$(MAKE) dev API_PORT=8001 PUBLIC_BASE_URL=http://127.0.0.1:8001 VITE_PROXY_TARGET=http://127.0.0.1:8001

.PHONY: dev-api
dev-api: ## Run the FastAPI server locally
	PUBLIC_BASE_URL=$(PUBLIC_BASE_URL) $(API_UV) uvicorn --app-dir apps/api app.main:app --host $(API_HOST) --port $(API_PORT)

.PHONY: dev-web
dev-web: ## Run the Vite dev server locally
	cd $(WEB_DIR) && VITE_PROXY_TARGET=$(VITE_PROXY_TARGET) npm run dev -- --host 0.0.0.0 --port $(WEB_PORT)

.PHONY: docker-dev-up
docker-dev-up: ## Start the development Docker Compose stack in the foreground
	API_PORT=$(API_PORT) WEB_PORT=$(WEB_PORT) PUBLIC_BASE_URL=$(PUBLIC_BASE_URL) VITE_API_BASE_URL=$(VITE_API_BASE_URL) docker compose -f $(COMPOSE_DEV) up --build

.PHONY: docker-dev-up-d
docker-dev-up-d: ## Start the development Docker Compose stack in the background
	API_PORT=$(API_PORT) WEB_PORT=$(WEB_PORT) PUBLIC_BASE_URL=$(PUBLIC_BASE_URL) VITE_API_BASE_URL=$(VITE_API_BASE_URL) docker compose -f $(COMPOSE_DEV) up --build -d

.PHONY: docker-dev-down
docker-dev-down: ## Stop the development Docker Compose stack
	docker compose -f $(COMPOSE_DEV) down

.PHONY: docker-dev-logs
docker-dev-logs: ## Follow development Docker Compose logs
	docker compose -f $(COMPOSE_DEV) logs -f

.PHONY: docker-dev-ps
docker-dev-ps: ## Show development Docker Compose service status
	docker compose -f $(COMPOSE_DEV) ps

.PHONY: docker-up
docker-up: ## Start the production-like Docker Compose stack in the foreground
	docker compose -f $(COMPOSE_PROD) up --build

.PHONY: docker-up-d
docker-up-d: ## Start the production-like Docker Compose stack in the background
	docker compose -f $(COMPOSE_PROD) up --build -d

.PHONY: docker-down
docker-down: ## Stop the production-like Docker Compose stack
	docker compose -f $(COMPOSE_PROD) down

.PHONY: docker-logs
docker-logs: ## Follow production-like Docker Compose logs
	docker compose -f $(COMPOSE_PROD) logs -f

.PHONY: docker-ps
docker-ps: ## Show production-like Docker Compose service status
	docker compose -f $(COMPOSE_PROD) ps

.PHONY: compose-dev-config
compose-dev-config: ## Validate/render the development Docker Compose config
	API_PORT=$(API_PORT) WEB_PORT=$(WEB_PORT) PUBLIC_BASE_URL=$(PUBLIC_BASE_URL) VITE_API_BASE_URL=$(VITE_API_BASE_URL) docker compose -f $(COMPOSE_DEV) config

.PHONY: compose-config
compose-config: ## Validate/render the production-like Docker Compose config
	docker compose -f $(COMPOSE_PROD) config

.PHONY: test
test: test-api test-web ## Run backend and frontend tests

.PHONY: test-api
test-api: ## Run backend tests
	$(API_UV) python -m pytest -q

.PHONY: test-api-cov
test-api-cov: ## Run backend tests with coverage gate
	$(API_UV) python -m pytest --cov=app --cov-report=term-missing --cov-fail-under=85

.PHONY: test-web
test-web: ## Run frontend tests with coverage gate
	cd $(WEB_DIR) && npm run test:coverage

.PHONY: typecheck-web
typecheck-web: ## Run frontend TypeScript checks
	cd $(WEB_DIR) && npm run typecheck

.PHONY: build-web
build-web: ## Build the frontend
	cd $(WEB_DIR) && npm run build

.PHONY: verify-api
verify-api: ## Run API smoke verification against API_URL
	./scripts/verify-api.sh $(API_URL)

.PHONY: ports
ports: ## Show listeners for API_PORT and WEB_PORT
	@lsof -nP -iTCP:$(API_PORT) -sTCP:LISTEN || true
	@lsof -nP -iTCP:$(WEB_PORT) -sTCP:LISTEN || true
