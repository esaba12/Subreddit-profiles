"""Throughput benchmark (SPEC §3 target: ≥ 200k rows/s/core). Run: uv run pytest -m benchmark -s"""

import json
import random
import time
from pathlib import Path

import pytest
import zstandard

from sip.ingest.pipeline import ingest_files

N_ROWS = 200_000


@pytest.mark.benchmark
def test_ingest_throughput(tmp_path: Path) -> None:
    rng = random.Random(0)
    base = 1782864000
    lines = [
        json.dumps(
            {
                "id": f"b{i:07d}",
                "link_id": f"t3_b{i % 5000}",
                "parent_id": f"t3_b{i % 5000}",
                "subreddit": f"sipfixture_{i % 50}",
                "subreddit_id": f"t5_{i % 50}",
                "author": f"fixture_user_{rng.randrange(20000)}",
                "created_utc": base + i,
                "retrieved_utc": base + i + 129600,
                "score": rng.randrange(-5, 100),
                "body": "synthetic benchmark body text " * rng.randrange(1, 8),
                "edited": False,
                "distinguished": None,
                "stickied": False,
                "controversiality": 0,
            }
        )
        for i in range(N_ROWS)
    ]
    src = tmp_path / "RC_2026-07.zst"
    src.write_bytes(zstandard.ZstdCompressor().compress(("\n".join(lines) + "\n").encode()))

    t0 = time.perf_counter()
    stats = ingest_files([src], tmp_path / "out", b"bench-salt", bot_list=frozenset())
    rate = stats.written / (time.perf_counter() - t0)
    print(f"\ningest throughput: {rate:,.0f} rows/s (single process; SPEC target 200,000)")
    assert stats.written == N_ROWS
