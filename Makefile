.PHONY: help install lint fmt types test check clean-tmp

help:  ## list targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | sed 's/:.*## /\t/'

install:  ## create the env with dev tools (add --extra ml on training machines)
	uv sync

lint:  ## ruff lint + format check
	uv run ruff check .
	uv run ruff format --check .

fmt:  ## auto-format and auto-fix lint
	uv run ruff format .
	uv run ruff check --fix .

types:  ## pyright (strict on src/)
	uv run pyright

test:  ## pytest with coverage
	uv run pytest --cov=sip --cov-report=term-missing

check: lint types test  ## everything CI runs

clean-tmp:  ## delete debug samples (CLAUDE.md privacy rule 6)
	rm -rf data/tmp/
