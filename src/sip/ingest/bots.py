"""Bot flags (SPEC §2): a list, a name heuristic, and a repetitive-body heuristic.

Bots are *flagged*, not deleted, so any later analysis can choose to keep them and the
row counts stay auditable.
"""

from __future__ import annotations

from pathlib import Path

import polars as pl

DEFAULT_BOT_LIST = Path("config/bots.txt")
BOT_SUFFIX = "bot"  # e.g. "...reminderbot", "..._bot", "...-bot"


def load_bot_list(path: Path = DEFAULT_BOT_LIST) -> frozenset[str]:
    if not path.exists():
        return frozenset({"automoderator"})
    names = (line.strip().lower() for line in path.read_text(encoding="utf-8").splitlines())
    return frozenset(n for n in names if n and not n.startswith("#"))


def is_bot_name(author: str | None, bot_list: frozenset[str]) -> bool:
    """True if the name is on the list or ends in "bot".

    The suffix rule has false positives (a human called "...abbot"); that's accepted because
    flagged rows are excluded from stance estimates, not destroyed.
    """
    if author is None:
        return False
    name = author.strip().lower()
    return name in bot_list or name.endswith(BOT_SUFFIX)


def repetitive_authors(
    comments: pl.LazyFrame, min_comments: int = 10, max_unique_share: float = 0.5
) -> pl.LazyFrame:
    """Authors whose bodies are mostly copies of each other: likely bots.

    An author is flagged if they have at least `min_comments` comments in the frame and
    fewer than `max_unique_share` of their bodies are distinct (i.e. > 50% identical).
    Returns one row per flagged author: (author_hash, n_comments, unique_share).
    """
    return (
        comments.filter(pl.col("author_hash").is_not_null() & ~pl.col("is_removed"))
        .group_by("author_hash")
        .agg(
            pl.len().alias("n_comments"),
            (pl.col("body").n_unique() / pl.len()).alias("unique_share"),
        )
        .filter((pl.col("n_comments") >= min_comments) & (pl.col("unique_share") < max_unique_share))
    )
