"""The Parquet schema for comments (SPEC §2 `comments` table).

`month` is not stored in the files: it's the Hive partition directory (`month=YYYY-MM/`),
and DuckDB / polars add it back as a column when reading with hive partitioning.
"""

from __future__ import annotations

import polars as pl

UTC_TS = pl.Datetime("us", "UTC")

COMMENT_SCHEMA: dict[str, pl.DataType] = {
    "id": pl.String(),
    "link_id": pl.String(),
    "parent_id": pl.String(),
    "subreddit": pl.String(),
    "subreddit_id": pl.String(),
    "author_hash": pl.Binary(),  # HMAC-SHA256(salt, lower(author))[:16]; null for deleted authors
    "created_utc": UTC_TS,
    "retrieved_utc": UTC_TS,  # when the dump captured the row (score snapshot time)
    "score_age": pl.Int64(),  # seconds from created_utc to retrieved_utc (SPEC §1 score caveat)
    "score": pl.Int64(),
    "controversiality": pl.Int8(),
    "body": pl.String(),
    "edited": pl.Boolean(),
    "distinguished": pl.String(),
    "stickied": pl.Boolean(),
    "author_flair_text": pl.String(),  # only kept for FLAIR_SUBREDDITS, else null
    "is_bot": pl.Boolean(),
    "is_deleted_author": pl.Boolean(),
    "is_removed": pl.Boolean(),
}

# Raw dump fields that identify a person. None may ever appear as a Parquet column.
FORBIDDEN_COLUMNS = frozenset({"author", "author_fullname", "author_id", "author_name", "username"})

# Flair is self-reported ideology; kept only where it's the point (SPEC §1), aggregated later.
FLAIR_SUBREDDITS = frozenset({"politicalcompassmemes"})

REMOVED_BODIES = frozenset({"[removed]", "[deleted]"})

assert not FORBIDDEN_COLUMNS & COMMENT_SCHEMA.keys()
