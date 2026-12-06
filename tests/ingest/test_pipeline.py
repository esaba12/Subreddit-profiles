"""`sip ingest` on the synthetic fixture. Privacy tests first."""

import json
from pathlib import Path

import polars as pl
import pytest
from typer.testing import CliRunner

from sip.cli import app
from sip.ingest.bots import load_bot_list, repetitive_authors
from sip.ingest.hashing import hash_author
from sip.ingest.pipeline import IngestStats, discover_files, ingest_files, parse_months
from sip.ingest.schema import COMMENT_SCHEMA, FORBIDDEN_COLUMNS
from tests.conftest import FIXTURE_NDJSON, REPO

SALT = b"fixture-salt"
BOTS = load_bot_list(REPO / "config" / "bots.txt")
RAW_AUTHORS = {json.loads(line)["author"] for line in FIXTURE_NDJSON.read_text().splitlines()}


@pytest.fixture(scope="module")
def ingested(fixture_zst: Path, tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, IngestStats]:
    out = tmp_path_factory.mktemp("parquet")
    stats = ingest_files([fixture_zst], out, SALT, bot_list=BOTS, runs_dir=out / "_runs")
    return out, stats


def read_comments(out: Path) -> pl.DataFrame:
    return pl.read_parquet(out / "comments" / "**" / "*.parquet", hive_partitioning=True)


# ---------------------------------------------------------------- privacy


def test_no_identifying_column_in_any_parquet_file(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    files = list(out.rglob("*.parquet"))
    assert files
    for f in files:
        cols = set(pl.read_parquet_schema(f))
        assert not cols & FORBIDDEN_COLUMNS, f"{f} has {cols & FORBIDDEN_COLUMNS}"


def test_no_raw_username_anywhere_in_the_output(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    names = {n.lower() for n in RAW_AUTHORS if n not in {"[deleted]"}}
    for f in out.rglob("*"):
        if not f.is_file():
            continue
        if f.suffix == ".parquet":
            df = pl.read_parquet(f)
            text = "\n".join(
                str(v).lower() for c in df.columns if df.schema[c] == pl.String for v in df[c].to_list()
            )
        else:  # manifests
            text = f.read_text().lower()
        leaked = {n for n in names if n in text}
        assert not leaked, f"{f} contains raw usernames: {sorted(leaked)[:3]}"


def test_author_fullname_is_dropped(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    assert "author_fullname" not in read_comments(out).columns


def test_manifest_has_no_salt(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    (manifest,) = (out / "_runs").glob("ingest-*.json")
    text = manifest.read_text()
    assert SALT.decode() not in text
    doc = json.loads(text)
    assert doc["counts"]["written"] == 640
    assert doc["git_sha"]


# ---------------------------------------------------------------- schema + content


def test_schema_is_exactly_the_spec(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    for f in (out / "comments").rglob("*.parquet"):
        assert dict(pl.read_parquet_schema(f)) == COMMENT_SCHEMA


def test_partitioned_by_month(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    assert [p.name for p in (out / "comments").iterdir()] == ["month=2026-07"]
    assert read_comments(out)["month"].unique().to_list() == ["2026-07"]


def test_counts_and_dedupe(ingested: tuple[Path, IngestStats]) -> None:
    out, stats = ingested
    df = read_comments(out)
    assert stats.read == 641
    assert stats.duplicates == 1
    assert df.height == 640 == stats.written
    assert df["id"].n_unique() == df.height


def test_flags(ingested: tuple[Path, IngestStats]) -> None:
    out, stats = ingested
    df = read_comments(out)
    assert df.filter(pl.col("is_deleted_author")).height == 1 == stats.deleted_authors
    assert df.filter(pl.col("is_deleted_author"))["author_hash"].to_list() == [None]
    assert df.filter(pl.col("is_bot")).height == 2 == stats.bots  # AutoModerator + fixture_reminder_bot
    assert df.filter(pl.col("is_removed")).height == 2 == stats.removed  # [deleted] + [removed] bodies


def test_case_variant_author_joins(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    h = hash_author("fixture_user_001", SALT)
    rows = read_comments(out).filter(pl.col("author_hash") == h)
    assert rows.height >= 2  # includes the "Fixture_User_001" row


def test_score_age_and_retrieved_on(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    df = read_comments(out)
    assert df["retrieved_utc"].null_count() == 0  # the retrieved_on row was read too
    assert df["score_age"].min() >= 36 * 3600  # type: ignore[operator]
    assert df["score"].null_count() == 1  # the row with no score field


def test_edited_is_boolean(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    assert read_comments(out)["edited"].sum() == 1


def test_sorted_within_part(ingested: tuple[Path, IngestStats]) -> None:
    out, _ = ingested
    for f in (out / "comments").rglob("*.parquet"):
        df = pl.read_parquet(f)
        assert df.equals(df.sort(["subreddit", "created_utc"]))


# ---------------------------------------------------------------- behaviour


def test_rerun_is_idempotent(fixture_zst: Path, tmp_path: Path) -> None:
    ingest_files([fixture_zst], tmp_path, SALT, bot_list=BOTS)
    first = sorted(p.name for p in tmp_path.rglob("*.parquet"))
    ingest_files([fixture_zst], tmp_path, SALT, bot_list=BOTS)
    assert sorted(p.name for p in tmp_path.rglob("*.parquet")) == first
    assert read_comments(tmp_path).height == 640


def test_small_batches_split_into_parts(fixture_zst: Path, tmp_path: Path) -> None:
    ingest_files([fixture_zst], tmp_path, SALT, bot_list=BOTS, batch_rows=100)
    assert len(list((tmp_path / "comments").rglob("*.parquet"))) == 7
    assert read_comments(tmp_path).height == 640


def test_subreddit_filter(fixture_zst: Path, tmp_path: Path) -> None:
    stats = ingest_files(
        [fixture_zst], tmp_path, SALT, bot_list=BOTS, subreddits=frozenset({"sipfixture_alpha"})
    )
    df = read_comments(tmp_path)
    assert df["subreddit"].unique().to_list() == ["sipfixture_alpha"]
    assert stats.filtered_out > 0


def test_bad_lines_are_counted_not_fatal(tmp_path: Path) -> None:
    src = tmp_path / "RC_2026-07.ndjson"
    good = FIXTURE_NDJSON.read_text().splitlines()[:5]
    src.write_text("\n".join([good[0], "{not json", "[1, 2]", *good[1:]]) + "\n")
    stats = ingest_files([src], tmp_path / "out", SALT, bot_list=BOTS)
    assert stats.bad_lines == 2
    assert stats.written == 5


def test_repetitive_author_heuristic() -> None:
    h_bot, h_human = b"b" * 16, b"h" * 16
    df = pl.DataFrame(
        {
            "author_hash": [h_bot] * 12 + [h_human] * 12,
            "body": ["same text"] * 11 + ["other"] + [f"comment {i}" for i in range(12)],
            "is_removed": [False] * 24,
        }
    )
    flagged = repetitive_authors(df.lazy()).collect()
    assert flagged["author_hash"].to_list() == [h_bot]


def test_parse_months() -> None:
    assert parse_months("2026-07") == ["2026-07"]
    assert parse_months("2023-11..2024-02") == ["2023-11", "2023-12", "2024-01", "2024-02"]
    for bad in ["2026-13", "2026-07..2026-01", "July"]:
        with pytest.raises(ValueError, match="bad month"):
            parse_months(bad)


def test_discover_files(tmp_path: Path) -> None:
    (tmp_path / "comments").mkdir()
    for name in ["RC_2026-06.zst", "RC_2026-07.zst", "RS_2026-07.zst"]:
        (tmp_path / "comments" / name).write_bytes(b"")
    assert [p.name for p in discover_files(tmp_path, ["2026-07"])] == ["RC_2026-07.zst"]


# ---------------------------------------------------------------- CLI


def test_cli_refuses_without_salt(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, fixture_zst: Path) -> None:
    monkeypatch.chdir(tmp_path)  # no .env here
    monkeypatch.delenv("SIP_AUTHOR_SALT", raising=False)
    result = CliRunner().invoke(app, ["ingest", "--input", str(fixture_zst), "--out-dir", "out"])
    assert result.exit_code == 1
    assert "SIP_AUTHOR_SALT" in result.output
    assert not (tmp_path / "out").exists()


def test_cli_ingests_fixture(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, fixture_zst: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SIP_AUTHOR_SALT", SALT.decode())
    args = [
        "ingest",
        "--input",
        str(fixture_zst),
        "--out-dir",
        "out",
        "--runs-dir",
        "runs",
        "--bots",
        str(REPO / "config" / "bots.txt"),
    ]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 0, result.output
    assert "640" in result.output
    assert read_comments(tmp_path / "out").height == 640
