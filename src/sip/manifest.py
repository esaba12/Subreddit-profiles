"""Run manifests: every stage records what it did (SPEC §3: config hash, git SHA, inputs,
row counts, wall time, $ cost). Written to `<runs_dir>/<stage>-<timestamp>.json`."""

from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def git_sha() -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    sha = out.stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
    return f"{sha}-dirty" if dirty else sha


def config_hash(config: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()[:16]


def write_manifest(
    *,
    stage: str,
    runs_dir: Path,
    config: dict[str, Any],
    inputs: list[str],
    counts: dict[str, int],
    wall_seconds: float,
    cost_usd: float = 0.0,
) -> Path:
    """Write one manifest. `config` must not contain secrets (pass the salt's absence, not it)."""
    now = datetime.now(UTC)
    doc = {
        "stage": stage,
        "created_at": now.isoformat(),
        "git_sha": git_sha(),
        "config": config,
        "config_hash": config_hash(config),
        "inputs": inputs,
        "counts": counts,
        "wall_seconds": round(wall_seconds, 3),
        "cost_usd": cost_usd,
    }
    runs_dir.mkdir(parents=True, exist_ok=True)
    path = runs_dir / f"{stage}-{now:%Y%m%dT%H%M%S%fZ}.json"
    path.write_text(json.dumps(doc, indent=2, default=str), encoding="utf-8")
    return path
