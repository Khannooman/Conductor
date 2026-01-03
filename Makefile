.PHONY: install test lint format clean build

install:
	pip install -r requirements-dev.txt

test:
	pytest tests/ -v --cov=agentic

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

lint:
	ruff check agentic/
	mypy agentic/

format:
	black agentic/ tests/ examples/
	ruff check --fix agentic/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info .pytest_cache/ .coverage htmlcov/

build:
	python -m build

dev:
	pip install -e .

setup: install dev
	pre-commit install
