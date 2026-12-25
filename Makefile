PYTHON ?= python

.PHONY: install migrate run test

install:
	$(PYTHON) -m pip install -r requirements.txt

migrate:
	$(PYTHON) migrate.py

run:
	$(PYTHON) app.py

test:
	$(PYTHON) -m pytest -v

IMAGE_NAME ?= sre-bootcamp-api
VERSION    ?= 1.0.0
ENV_FILE   ?= .env.docker
MAJOR      := $(word 1,$(subst ., ,$(VERSION)))
MINOR      := $(word 2,$(subst ., ,$(VERSION)))

.PHONY: docker-check-version docker-build docker-migrate docker-run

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

api-run: db-migrate ## Start the DB, apply migrations, then start the API container
	$(COMPOSE) up -d --build --wait api

down: ## Stop all containers and keep the database data
	$(COMPOSE) down

logs: ## Follow the logs for all containers
	$(COMPOSE) logs -f

reset: ## Stop all containers and delete the database volume
	$(COMPOSE) down -v