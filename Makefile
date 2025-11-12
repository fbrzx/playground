# Root Makefile for PAT App Monorepo
COMPOSE_FILE = docker-compose.yml
DOCKER_COMPOSE = docker-compose -f $(COMPOSE_FILE)

.PHONY: build lint test dev up down clean help

# ==================================
# Development & Orchestration Targets
# ==================================

up: ## Start all services in detached mode
	@echo "Starting PAT App services..."
	$(DOCKER_COMPOSE) up -d

down: ## Stop and remove all running services
	@echo "Stopping PAT App services..."
	$(DOCKER_COMPOSE) down --remove-orphans -v

dev: ## Build and run services (default watch/hot-reload mode)
	@echo "Building and running PAT App in dev mode..."
	$(DOCKER_COMPOSE) up --build

# ==================================
# Quality & Coverage Targets
# ==================================

build: ## Build final production-ready docker images (without running)
	@echo "Building production-ready images..."
	$(DOCKER_COMPOSE) build

lint: ## Run linters for both Frontend and Backend
	@echo "Running backend and frontend linters..."
	# Run FastAPI lint
	$(DOCKER_COMPOSE) exec pat-backend /bin/sh -c "flake8 app/ && mypy app/"
	# Run React lint (assumes a 'lint' script in package.json)
	$(DOCKER_COMPOSE) exec pat-frontend /bin/sh -c "npm run lint"

test: ## Run tests and calculate coverage (Target >= 80%)
	@echo "Running tests and checking coverage..."
	# Run FastAPI tests with coverage
	$(DOCKER_COMPOSE) exec pat-backend /bin/sh -c "pytest --cov=app --cov-report term-missing --cov-fail-under=80"
	# Run React tests
	$(DOCKER_COMPOSE) exec pat-frontend /bin/sh -c "npm test -- --coverage"

clean: ## Remove all containers, volumes, and temporary files
	@echo "Cleaning up..."
	$(DOCKER_COMPOSE) down -v --remove-orphans
	@echo "Removing temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true

help: ## Display this help message
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
