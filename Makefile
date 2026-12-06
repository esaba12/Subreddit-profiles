.PHONY: help install lint fmt types test check reproduce-small clean-tmp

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

SMALL := build/reproduce-small
FIXTURE := tests/fixtures/synthetic_RC_2026-07.ndjson

reproduce-small:  ## run every built stage on the synthetic fixture (CPU; outputs in build/)
	python3 scripts/make_fixture.py check
	rm -rf $(SMALL)
	uv run python scripts/make_fixture.py compress $(FIXTURE) $(SMALL)/raw/RC_2026-07.zst
	# Fixture-only salt: the data is fake. Real runs read SIP_AUTHOR_SALT from .env.
	SIP_AUTHOR_SALT=fixture-only-salt uv run sip ingest --input $(SMALL)/raw/RC_2026-07.zst \
		--out-dir $(SMALL)/parquet --runs-dir $(SMALL)/_runs
	@echo "reproduce-small: done (stages built: ingest). Outputs in $(SMALL)/"

clean-tmp:  ## delete debug samples (CLAUDE.md privacy rule 6)
	rm -rf data/tmp/
