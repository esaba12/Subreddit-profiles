"""Turn one raw dump record into one row of COMMENT_SCHEMA.

This is the privacy boundary: the raw `author` string is read here, hashed, and never
copied into the output row. Every other module only ever sees `author_hash`.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sip.ingest.bots import is_bot_name
from sip.ingest.hashing import hash_author, is_deleted_author
from sip.ingest.schema import FLAIR_SUBREDDITS, REMOVED_BODIES


def _ts(value: Any) -> datetime | None:
    """Dump timestamps are epoch seconds as int, float or string (older dumps)."""
    if value is None or value == "":
        return None
    try:
        return datetime.fromtimestamp(int(float(value)), UTC)
    except (TypeError, ValueError, OverflowError):
        return None


def _int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _str(value: Any) -> str | None:
    return None if value is None else str(value)


def to_row(rec: dict[str, Any], salt: bytes, bot_list: frozenset[str]) -> dict[str, Any] | None:
    """Project, hash and flag one comment. Returns None if the record has no id or time."""
    cid = _str(rec.get("id"))
    created = _ts(rec.get("created_utc"))
    if not cid or created is None:
        return None

    author = _str(rec.get("author"))
    # Older dumps call the capture time `retrieved_on`; newer ones `retrieved_utc`.
    retrieved = _ts(rec.get("retrieved_utc", rec.get("retrieved_on")))
    body = _str(rec.get("body"))
    subreddit = _str(rec.get("subreddit"))
    edited = rec.get("edited")
    controversiality = _int(rec.get("controversiality"))

    return {
        "id": cid,
        "link_id": _str(rec.get("link_id")),
        "parent_id": _str(rec.get("parent_id")),
        "subreddit": subreddit,
        "subreddit_id": _str(rec.get("subreddit_id")),
        "author_hash": hash_author(author, salt),
        "created_utc": created,
        "retrieved_utc": retrieved,
        "score_age": int((retrieved - created).total_seconds()) if retrieved else None,
        "score": _int(rec.get("score")),
        "controversiality": controversiality if controversiality in (0, 1) else None,
        "body": body,
        # `edited` is false, or the edit time as a number (sometimes true in old dumps).
        "edited": edited not in (None, False, 0, "false"),
        "distinguished": _str(rec.get("distinguished")),
        "stickied": bool(rec.get("stickied") or False),
        "author_flair_text": (
            _str(rec.get("author_flair_text"))
            if subreddit is not None and subreddit.lower() in FLAIR_SUBREDDITS
            else None
        ),
        "is_bot": is_bot_name(author, bot_list),
        "is_deleted_author": is_deleted_author(author),
        "is_removed": body is not None and body.strip() in REMOVED_BODIES,
    }
