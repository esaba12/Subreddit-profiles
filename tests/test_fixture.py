"""The synthetic fixture is what every pipeline test runs on, so pin down its shape."""

import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

import zstandard

from tests.conftest import FIXTURE_NDJSON, REPO


def rows() -> list[dict[str, object]]:
    return [json.loads(line) for line in FIXTURE_NDJSON.read_text().splitlines()]


def test_fixture_is_up_to_date() -> None:
    result = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "make_fixture.py"), "check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_two_subreddits_one_month() -> None:
    data = rows()
    assert {r["subreddit"] for r in data} == {"sipfixture_alpha", "sipfixture_beta"}
    months = {datetime.fromtimestamp(int(r["created_utc"]), UTC).strftime("%Y-%m") for r in data}  # type: ignore[arg-type]
    assert months == {"2026-07"}


def test_enough_authors_for_the_publish_floor() -> None:
    authors: dict[object, set[object]] = defaultdict(set)
    for r in rows():
        authors[r["subreddit"]].add(r["author"])
    assert all(len(a) >= 50 for a in authors.values())


def test_contains_the_edge_cases_ingest_must_handle() -> None:
    data = rows()
    names = {r["author"] for r in data}
    assert {"[deleted]", "AutoModerator", "fixture_reminder_bot", "Fixture_User_001"} <= names
    assert any(r["body"] == "[removed]" for r in data)
    assert any("retrieved_on" in r for r in data)
    assert any("score" not in r for r in data)
    assert any(r["edited"] not in (False, None) for r in data)
    ids = [r["id"] for r in data]
    assert len(ids) == len(set(ids)) + 1  # exactly one duplicate id


def test_everything_is_obviously_synthetic() -> None:
    for r in rows():
        author = str(r["author"])
        assert author in {"[deleted]", "AutoModerator", "fixture_reminder_bot"} or author.lower().startswith(
            "fixture_user_"
        )
        assert not re.search(r"(?<![\w/])/?u/\w", str(r["body"]))  # no username mentions


def test_compressed_fixture_round_trips(fixture_zst: Path) -> None:
    raw = zstandard.ZstdDecompressor().decompress(fixture_zst.read_bytes(), max_output_size=10**8)
    assert raw == FIXTURE_NDJSON.read_bytes()
