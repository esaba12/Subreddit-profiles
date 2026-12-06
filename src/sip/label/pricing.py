"""Read labeler model ids and Batch API prices from config/issues.yaml (`labeling:` block)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import yaml

from sip.budget import Prices

PRICED_ROLES = ("primary", "cheap", "reference")


def load_labeler(issues_config: Path, role: str) -> tuple[str, Prices]:
    """Return (model id, prices) for a labeler role. Only roles with prices can be estimated."""
    if role not in PRICED_ROLES:
        raise ValueError(f"unknown labeler role {role!r}; expected one of {PRICED_ROLES}")
    with issues_config.open(encoding="utf-8") as f:
        doc = cast(dict[str, Any], yaml.safe_load(f))
    entry = cast(dict[str, Any], doc["labeling"][role])
    return str(entry["model"]), Prices.model_validate(entry["batch_usd_per_mtok"])
