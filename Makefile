override UV_PROJECT_ENVIRONMENT := $(CURDIR)/.venv
override VIRTUAL_ENV := $(UV_PROJECT_ENVIRONMENT)
export UV_PROJECT_ENVIRONMENT VIRTUAL_ENV

PYTHON_WARNINGS := -W error::DeprecationWarning

.PHONY: setup format test compatibility check build smoke release

setup: ## Install project and development dependencies
	uv sync --all-groups

format: ## Format Python and fix lint violations
	uv run ruff format .
	uv run ruff check . --fix

test: ## Run the unittest suite
	uv run python $(PYTHON_WARNINGS) -m unittest discover -s tests

compatibility: ## Test the minimum and current Sentry SDK contracts
	PYTHONPATH=src uv run --isolated --no-project --with . --with "sentry-sdk==2.0.0" python $(PYTHON_WARNINGS) -m unittest tests.test_sdk tests.test_sentry_contract
	uv run python $(PYTHON_WARNINGS) -m unittest tests.test_sdk tests.test_sentry_contract

check: ## Check formatting, lint, and tests
	uv run ruff format --check .
	uv run ruff check .
	uv run python $(PYTHON_WARNINGS) -m unittest discover -s tests

build: ## Build wheel and source distributions
	uv build --clear

smoke: check build ## Verify the installed wheel's no-network workflow
	uv run python scripts/smoke_installed.py $$(ls dist/sump-*.whl)

# args: version?=
release: ## Release the next version (from the changelog) or the given one
	./scripts/release.sh "$(VERSION)"