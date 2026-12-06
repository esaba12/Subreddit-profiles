"""Author hashing: deterministic, keyed, case-insensitive, 16 bytes, None for deleted."""

import hashlib
import hmac

import pytest

from sip.ingest.hashing import HASH_BYTES, hash_author, is_deleted_author

SALT = b"fixture-salt"


def test_matches_the_spec_formula() -> None:
    expected = hmac.new(SALT, b"fixture_user_001", hashlib.sha256).digest()[:16]
    assert hash_author("fixture_user_001", SALT) == expected


def test_deterministic() -> None:
    assert hash_author("fixture_user_002", SALT) == hash_author("fixture_user_002", SALT)


def test_case_and_whitespace_insensitive() -> None:
    assert hash_author("Fixture_User_001", SALT) == hash_author(" fixture_user_001 ", SALT)


def test_salt_changes_the_hash() -> None:
    assert hash_author("fixture_user_001", SALT) != hash_author("fixture_user_001", b"other-salt")


def test_different_authors_differ_and_length() -> None:
    a, b = hash_author("fixture_user_001", SALT), hash_author("fixture_user_002", SALT)
    assert a != b
    assert a is not None
    assert len(a) == HASH_BYTES


@pytest.mark.parametrize("name", [None, "", "[deleted]", "[removed]", " [Deleted] "])
def test_deleted_authors_get_no_hash(name: str | None) -> None:
    assert is_deleted_author(name)
    assert hash_author(name, SALT) is None


def test_empty_salt_refused() -> None:
    with pytest.raises(ValueError, match="salt"):
        hash_author("fixture_user_001", b"")
