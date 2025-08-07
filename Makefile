# Makefile for Agentic AI Boilerplate

.PHONY: help install install-dev test lint format clean run example

help:
	@echo "Agentic AI Boilerplate - Available Commands:"
	@echo ""
	@echo "  install      Install dependencies with pip"
	@echo "  install-dev  Install with development dependencies"
	@echo "  test         Run tests"
	@echo "  lint         Run linting checks"
	@echo "  format       Format code with black and isort"
	@echo "  clean        Clean up generated files"
	@echo "  run          Run with example goal"
	@echo "  example      Run example script"
	@echo ""

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install pytest pytest-cov black isort mypy

test:
	python -m pytest tests/ -v

test-coverage:
	python -m pytest tests/ --cov=agents --cov=tools --cov=memory --cov-report=html

lint:
	python -m mypy agents/ tools/ memory/ config/ --ignore-missing-imports
	python -m black --check agents/ tools/ memory/ config/ run.py example.py
	python -m isort --check-only agents/ tools/ memory/ config/ run.py example.py

format:
	python -m black agents/ tools/ memory/ config/ run.py example.py
	python -m isort agents/ tools/ memory/ config/ run.py example.py

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	rm -rf data/
	rm -rf logs/
	rm -f example.py

run:
	python run.py "Research the latest trends in AI and create a summary" --agent researcher --verbose

example:
	python example.py

# Poetry versions (if using Poetry)
poetry-install:
	poetry install

poetry-test:
	poetry run pytest tests/ -v

poetry-lint:
	poetry run mypy agents/ tools/ memory/ config/ --ignore-missing-imports
	poetry run black --check agents/ tools/ memory/ config/ run.py example.py
	poetry run isort --check-only agents/ tools/ memory/ config/ run.py example.py

poetry-format:
	poetry run black agents/ tools/ memory/ config/ run.py example.py
	poetry run isort agents/ tools/ memory/ config/ run.py example.py
