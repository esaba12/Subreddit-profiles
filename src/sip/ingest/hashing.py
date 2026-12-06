"""Author hashing (SPEC §2, CLAUDE.md privacy rule 2).

author_hash = HMAC_SHA256(SALT, lower(author))[:16]

Why HMAC with a secret salt and not a plain SHA-256? Reddit usernames are a small, public,
guessable set. Anyone could hash every known username and look ours up in a table. With a
secret key mixed in, the hashes can only be recomputed by someone who has the key, so they
still join across months but don't point back to a person.
"""

from __future__ import annotations

import hashlib
import hmac

HASH_BYTES = 16
DELETED_AUTHORS = frozenset({"[deleted]", "[removed]", ""})


def is_deleted_author(author: str | None) -> bool:
    return author is None or author.strip().lower() in DELETED_AUTHORS


def hash_author(author: str | None, salt: bytes) -> bytes | None:
    """16-byte HMAC of the lower-cased username, or None for deleted / missing authors."""
    if not salt:
        raise ValueError("empty salt")
    if is_deleted_author(author):
        return None
    assert author is not None
    return hmac.new(salt, author.strip().lower().encode("utf-8"), hashlib.sha256).digest()[:HASH_BYTES]
