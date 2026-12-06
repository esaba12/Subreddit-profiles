"""`sip ingest`: dump files → Parquet partitioned by month (SPEC §3 step 1).

Output layout under `out_dir`:
    comments/month=YYYY-MM/part-<file stem>-<n>.parquet     zstd, sorted by (subreddit, created_utc)
    flags/repetitive_authors/month=YYYY-MM/flags.parquet    authors posting mostly identical bodies

Idempotent per input file: re-ingesting RC_2026-07.zst first deletes every part that file
wrote before, so a rerun never doubles rows.

Memory: rows are buffered per month and flushed every `batch_rows`, so a whole month is never
held in memory (the home PC has 16 GB RAM; SPEC §12.1).
"""

from __future__ import annotations

import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import polars as pl

from sip.ingest.bots import repetitive_authors
from sip.ingest.reader import BAD_LINE_KEY, iter_records
from sip.ingest.schema import COMMENT_SCHEMA, FORBIDDEN_COLUMNS
from sip.ingest.transform import to_row
from sip.manifest import write_manifest

DEFAULT_BATCH_ROWS = 500_000


@dataclass
class IngestStats:
    files: int = 0
    read: int = 0
    written: int = 0
    bad_lines: int = 0
    missing_id_or_time: int = 0
    duplicates: int = 0
    filtered_out: int = 0
    deleted_authors: int = 0
    bots: int = 0
    removed: int = 0
    repetitive_authors: int = 0
    rows_per_month: dict[str, int] = field(default_factory=lambda: dict[str, int]())

    def counts(self) -> dict[str, int]:
        out = {k: v for k, v in asdict(self).items() if isinstance(v, int)}
        out.update({f"rows_{m}": n for m, n in sorted(self.rows_per_month.items())})
        return out


def file_stem(path: Path) -> str:
    """RC_2026-07.zst → RC_2026-07 (also strips .ndjson / .jsonl)."""
    name = path.name
    for suffix in (".zst", ".ndjson", ".jsonl", ".json"):
        name = name.removesuffix(suffix)
    return name


def ingest_files(
    paths: list[Path],
    out_dir: Path,
    salt: bytes,
    *,
    bot_list: frozenset[str],
    subreddits: frozenset[str] | None = None,
    batch_rows: int = DEFAULT_BATCH_ROWS,
    runs_dir: Path | None = None,
) -> IngestStats:
    """Ingest dump files. `subreddits` (lower-case names) keeps only those communities.

    Duplicate ids are dropped within one run (kept: first seen). Across separate runs the
    same id could appear twice if it's in two different files; `sip universe` dedupes on read.
    """
    started = time.perf_counter()
    stats = IngestStats()
    comments_dir = out_dir / "comments"
    seen: set[str] = set()
    months_touched: set[str] = set()

    for path in paths:
        stats.files += 1
        stem = file_stem(path)
        for old in comments_dir.glob(f"month=*/part-{stem}-*.parquet"):
            old.unlink()

        writer = _PartWriter(comments_dir, stem)

        for rec in iter_records(path):
            stats.read += 1
            if BAD_LINE_KEY in rec:
                stats.bad_lines += 1
                continue
            if subreddits is not None and str(rec.get("subreddit", "")).lower() not in subreddits:
                stats.filtered_out += 1
                continue
            row = to_row(rec, salt, bot_list)
            if row is None:
                stats.missing_id_or_time += 1
                continue
            if row["id"] in seen:
                stats.duplicates += 1
                continue
            seen.add(row["id"])

            stats.deleted_authors += row["is_deleted_author"]
            stats.bots += row["is_bot"]
            stats.removed += row["is_removed"]
            month = row["created_utc"].strftime("%Y-%m")
            stats.rows_per_month[month] = stats.rows_per_month.get(month, 0) + 1
            stats.written += 1
            if writer.add(month, row) >= batch_rows:
                writer.flush(month)

        writer.flush_all()
        months_touched.update(writer.months_written)

    for month in sorted(months_touched):
        stats.repetitive_authors += _write_repetitive_flags(out_dir, month)

    if runs_dir is not None:
        write_manifest(
            stage="ingest",
            runs_dir=runs_dir,
            config={
                "out_dir": str(out_dir),
                "batch_rows": batch_rows,
                "subreddit_filter": sorted(subreddits) if subreddits is not None else None,
                "bot_list_size": len(bot_list),
                "salt_set": True,  # never the salt itself
            },
            inputs=[str(p) for p in paths],
            counts=stats.counts(),
            wall_seconds=time.perf_counter() - started,
        )
    return stats


class _PartWriter:
    """Buffers rows per month for one input file and writes them as numbered Parquet parts."""

    def __init__(self, comments_dir: Path, stem: str) -> None:
        self.comments_dir = comments_dir
        self.stem = stem
        self.buffers: dict[str, list[dict[str, Any]]] = {}
        self.part_no: Counter[str] = Counter()

    @property
    def months_written(self) -> set[str]:
        return set(self.part_no)

    def add(self, month: str, row: dict[str, Any]) -> int:
        """Buffer a row; return how many rows that month now has waiting."""
        buf = self.buffers.setdefault(month, [])
        buf.append(row)
        return len(buf)

    def flush(self, month: str) -> None:
        rows = self.buffers.pop(month, [])
        if not rows:
            return
        df = pl.from_dicts(rows, schema=COMMENT_SCHEMA).sort(["subreddit", "created_utc"])
        _assert_no_forbidden_columns(df)
        name = f"part-{self.stem}-{self.part_no[month]:05d}.parquet"
        dest = self.comments_dir / f"month={month}" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        df.write_parquet(dest, compression="zstd")
        self.part_no[month] += 1

    def flush_all(self) -> None:
        for month in list(self.buffers):
            self.flush(month)


def _write_repetitive_flags(out_dir: Path, month: str) -> int:
    month_glob = out_dir / "comments" / f"month={month}" / "*.parquet"
    flagged = repetitive_authors(pl.scan_parquet(month_glob)).collect()
    dest = out_dir / "flags" / "repetitive_authors" / f"month={month}" / "flags.parquet"
    dest.parent.mkdir(parents=True, exist_ok=True)
    flagged.write_parquet(dest, compression="zstd")
    return flagged.height


def _assert_no_forbidden_columns(df: pl.DataFrame) -> None:
    bad = FORBIDDEN_COLUMNS & set(df.columns)
    if bad:  # unreachable with COMMENT_SCHEMA; a tripwire if someone edits the schema
        raise RuntimeError(f"refusing to write identifying columns: {sorted(bad)}")


def parse_months(spec: str) -> list[str]:
    """'2026-07' → ['2026-07']; '2023-11..2024-02' → ['2023-11', '2023-12', '2024-01', '2024-02']."""
    start_s, _, end_s = spec.partition("..")
    end_s = end_s or start_s
    try:
        y0, m0 = (int(x) for x in start_s.split("-"))
        y1, m1 = (int(x) for x in end_s.split("-"))
    except ValueError as e:
        raise ValueError(f"bad month spec {spec!r}; use YYYY-MM or YYYY-MM..YYYY-MM") from e
    if not (1 <= m0 <= 12 and 1 <= m1 <= 12) or (y0, m0) > (y1, m1):
        raise ValueError(f"bad month range {spec!r}")
    out: list[str] = []
    y, m = y0, m0
    while (y, m) <= (y1, m1):
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def discover_files(raw_dir: Path, months: list[str]) -> list[Path]:
    """Find comment dumps named like Arctic Shift's (RC_YYYY-MM*.zst) anywhere under raw_dir."""
    found: list[Path] = []
    for month in months:
        found.extend(sorted(raw_dir.rglob(f"RC_{month}*.zst")))
    return found
