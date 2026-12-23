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

docker-build: docker-check-version
	docker build --target runtime -t $(IMAGE_NAME):$(VERSION) .
	docker tag $(IMAGE_NAME):$(VERSION) $(IMAGE_NAME):$(MAJOR).$(MINOR)
	docker tag $(IMAGE_NAME):$(VERSION) $(IMAGE_NAME):$(MAJOR)

docker-migrate:
	docker run --rm --env-file $(ENV_FILE) $(IMAGE_NAME):$(VERSION) python migrate.py

docker-run:
	docker run --rm -p 5000:5000 --env-file $(ENV_FILE) $(IMAGE_NAME):$(VERSION)