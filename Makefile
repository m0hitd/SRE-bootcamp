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