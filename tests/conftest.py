"""Shared test fixtures."""

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
FIXTURE_NDJSON = REPO / "tests" / "fixtures" / "synthetic_RC_2026-07.ndjson"


@pytest.fixture(scope="session")
def fixture_zst(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The synthetic fixture compressed as a .zst dump, like a real Arctic Shift file."""
    dest = tmp_path_factory.mktemp("raw") / "RC_2026-07.zst"
    subprocess.run(
        [
            sys.executable,
            str(REPO / "scripts" / "make_fixture.py"),
            "compress",
            str(FIXTURE_NDJSON),
            str(dest),
        ],
        check=True,
    )
    return dest
