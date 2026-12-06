"""Stream records out of a (zstd-compressed) NDJSON dump without loading it into memory."""

from __future__ import annotations

import io
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import zstandard

# Arctic Shift / Pushshift dumps are compressed with a long window; the default limit rejects them.
MAX_WINDOW_SIZE = 2**31


def iter_records(path: Path) -> Iterator[dict[str, Any]]:
    """Yield one dict per line. Reads `.zst` as a stream; plain `.ndjson`/`.jsonl` also work.

    A line that isn't a JSON object yields `{BAD_LINE_KEY: True}` instead of raising, so one
    corrupt line can't kill a 50 GB file; the pipeline counts these.
    """
    if path.suffix == ".zst":
        with path.open("rb") as raw:
            dctx = zstandard.ZstdDecompressor(max_window_size=MAX_WINDOW_SIZE)
            with dctx.stream_reader(raw) as reader:
                text = io.TextIOWrapper(reader, encoding="utf-8", errors="replace")
                yield from _parse_lines(text)
    else:
        with path.open(encoding="utf-8", errors="replace") as text:
            yield from _parse_lines(text)


BAD_LINE_KEY = "__bad_line__"


def _parse_lines(lines: Iterator[str] | io.TextIOBase) -> Iterator[dict[str, Any]]:
    for line in lines:
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            yield {BAD_LINE_KEY: True}
            continue
        if isinstance(rec, dict):
            yield rec  # pyright: ignore[reportUnknownArgumentType]
        else:
            yield {BAD_LINE_KEY: True}
