PYTHON ?= python

# Database settings, used to build the default TEST_DB_URL.
-include .env
DB_HOST_PORT ?= 5432
TEST_DB_URL ?= postgresql://$(POSTGRES_USER):$(POSTGRES_PASSWORD)@localhost:$(DB_HOST_PORT)/students_test

.PHONY: install migrate run test test-db lint

install:
	$(PYTHON) -m pip install -r code/requirements.txt -r code/requirements-dev.txt

migrate:
	$(PYTHON) migrate.py

run:
	$(PYTHON) code/app.py

test-db test: export TEST_DB_URL := $(TEST_DB_URL)

# Does not use db-up, whose env step needs bash, so this also works in PowerShell.
test-db: ## Recreate the test database and apply migrations to it
	$(COMPOSE) up -d --wait db
	$(PYTHON) scripts/setup_test_db.py

test: test-db ## Run the tests against the test database
	cd code && $(PYTHON) -m pytest -v

lint: ## Check the Python code with ruff
	$(PYTHON) -m ruff check code scripts migrate.py

IMAGE_NAME ?= sre-bootcamp-api
VERSION    ?= 1.0.0
ENV_FILE   ?= .env.docker
MAJOR      := $(word 1,$(subst ., ,$(VERSION)))
MINOR      := $(word 2,$(subst ., ,$(VERSION)))

# docker-compose.yml uses these to name the API image.
export IMAGE_NAME VERSION

.PHONY: docker-check-version docker-push

docker-check-version:
	$(PYTHON) -c "import re,sys; sys.exit(0 if re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', '$(VERSION)') else 'VERSION must be semver X.Y.Z, got $(VERSION)')"

SHELL := /bin/bash
.DEFAULT_GOAL := help

COMPOSE := docker compose

.PHONY: help tools env db-up db-migrate api-build api-run down logs reset

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "} {printf "  %-12s %s\n", $$1, $$2}'

tools: ## Install docker, docker compose and make if they are missing
	bash scripts/install-tools.sh

env: ## Create .env from .env.example if it does not exist
	@if [ ! -f .env ]; then cp .env.example .env && echo "created .env from .env.example"; fi

db-up: env ## Start Postgres and wait until it is healthy
	$(COMPOSE) up -d --wait db

db-migrate: db-up ## Apply pending SQL migrations
	bash scripts/migrate.sh

api-build: ## Build the REST API image
	$(COMPOSE) build api

docker-push: docker-check-version api-build ## Build the API image and push it to its registry
	docker push $(IMAGE_NAME):$(VERSION)

api-run: db-migrate ## Start the DB, apply migrations, then start the API container
	$(COMPOSE) up -d --build --wait api

down: ## Stop all containers and keep the database data
	$(COMPOSE) down

logs: ## Follow the logs for all containers
	$(COMPOSE) logs -f

reset: ## Stop all containers and delete the database volume
	$(COMPOSE) down -v