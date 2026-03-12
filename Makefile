PYTHON ?= python3
VENV ?= .venv
PIP := $(VENV)/bin/pip
PYTEST := $(VENV)/bin/pytest
FLAKE8 := $(VENV)/bin/flake8
BLACK := $(VENV)/bin/black
ISORT := $(VENV)/bin/isort
MYPY := $(VENV)/bin/mypy
BUILD := $(VENV)/bin/python -m build

.PHONY: install-dev lint typecheck test build check clean

install-dev:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -e .[dev]

lint:
	$(BLACK) --check src tests
	$(ISORT) --check-only src tests
	$(FLAKE8) src tests

typecheck:
	$(MYPY) src

test:
	$(PYTEST) -q

build:
	$(BUILD)

check: lint typecheck test build

clean:
	trash-put $(VENV) dist build *.egg-info .mypy_cache .pytest_cache .ruff_cache 2>/dev/null || true
