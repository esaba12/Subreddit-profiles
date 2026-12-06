#!/usr/bin/env python3
"""Synthetic fixture: 2 fake subreddits × 1 month of fake comments.

Everything here is made up: subreddit names, usernames ("fixture_user_###"), and comment
text built from templates. Nothing comes from Reddit. The rows imitate the shape of an
Arctic Shift monthly comments dump (one JSON object per line), including the messy parts
ingest has to handle: deleted authors, AutoModerator, a bot, removed bodies, a duplicate
id, `edited` as either false or a timestamp, `retrieved_on` vs `retrieved_utc`, a
missing score, and fields we must drop (like `author_fullname`).

Usage:
  python3 scripts/make_fixture.py generate            # rewrite tests/fixtures/synthetic_RC_2026-07.ndjson
  python3 scripts/make_fixture.py check               # fail if the committed fixture is stale
  python3 scripts/make_fixture.py compress SRC DEST   # write DEST as zstd (what real dumps look like)

The committed fixture is plain NDJSON because the repo's safety check blocks .zst files;
tests and `make reproduce-small` compress it on the fly.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import zlib
from datetime import UTC, datetime
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "synthetic_RC_2026-07.ndjson"
SEED = 20260701
MONTH_START = int(datetime(2026, 7, 1, tzinfo=UTC).timestamp())
MONTH_SECONDS = 31 * 24 * 3600
RETRIEVAL_LAG = 36 * 3600  # Arctic Shift re-fetches ~36 h after posting (SPEC §1)

SUBREDDITS = {
    "sipfixture_alpha": "t5_fxalpha",
    "sipfixture_beta": "t5_fxbeta",
}
N_AUTHORS_PER_SUB = 70  # above the 50-author publish floor, so later stages have a publishable cell
N_SHARED_AUTHORS = 15  # authors who post in both subs (for co-commenting / embeddings)
COMMENTS_PER_SUB = 320
N_THREADS_PER_SUB = 12

# Made-up, policy-level sentences (no real people, no party names). {x} gets a filler phrase.
TEMPLATES: dict[str, list[str]] = {
    "guns": [
        "Universal background checks seem like a reasonable step to me {x}.",
        "I don't think more firearm restrictions would change much {x}.",
        "Concealed carry permits should be easier to get {x}.",
        "An assault weapon ban is overdue in my opinion {x}.",
    ],
    "immigration": [
        "We need more legal immigration pathways, not fewer {x}.",
        "Border enforcement should come before any new visa programs {x}.",
        "Asylum cases take far too long to process {x}.",
        "Deportation numbers are not the right goal here {x}.",
    ],
    "healthcare": [
        "A public option would help people stuck between jobs {x}.",
        "Single payer sounds nice but the transition costs worry me {x}.",
        "My deductible went up again this year {x}.",
        "Drug prices are the part nobody seems able to fix {x}.",
    ],
    "off_topic": [
        "Does anyone have a good recipe for lentil soup {x}?",
        "The bike trail by the river finally reopened {x}.",
        "I finished the puzzle in about four hours {x}.",
        "This thread is a lot more civil than I expected {x}.",
        "Thanks, that answered my question {x}.",
    ],
}
FILLERS = ["", "honestly", "at least where I live", "if you look at the numbers", "for what it's worth"]
TOPIC_MIX = {
    "sipfixture_alpha": ["guns"] * 3 + ["healthcare"] * 2 + ["off_topic"] * 5,
    "sipfixture_beta": ["immigration"] * 3 + ["healthcare"] * 2 + ["off_topic"] * 5,
}


def b36(n: int) -> str:
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while True:
        n, r = divmod(n, 36)
        out = digits[r] + out
        if n == 0:
            return out


def generate() -> list[dict[str, object]]:
    rng = random.Random(SEED)
    shared = [f"fixture_user_{i:03d}" for i in range(N_SHARED_AUTHORS)]
    rows: list[dict[str, object]] = []
    next_id = 36**5  # 6-char base36 ids, like real ones

    for s_idx, (sub, sub_id) in enumerate(SUBREDDITS.items()):
        own = [
            f"fixture_user_{100 * (s_idx + 1) + i:03d}" for i in range(N_AUTHORS_PER_SUB - N_SHARED_AUTHORS)
        ]
        authors = shared + own
        threads = [f"t3_fx{s_idx}{t:02d}" for t in range(N_THREADS_PER_SUB)]
        thread_comments: dict[str, list[str]] = {t: [] for t in threads}

        for c in range(COMMENTS_PER_SUB):
            cid = b36(next_id)
            next_id += 1
            thread = rng.choice(threads)
            siblings = thread_comments[thread]
            parent = f"t1_{rng.choice(siblings)}" if siblings and rng.random() < 0.6 else thread
            siblings.append(cid)
            topic = rng.choice(TOPIC_MIX[sub])
            body = rng.choice(TEMPLATES[topic]).format(x=rng.choice(FILLERS)).replace(" .", ".")
            body = body.replace(" ?", "?").replace("  ", " ")
            created = MONTH_START + rng.randrange(MONTH_SECONDS - RETRIEVAL_LAG)
            author = rng.choice(authors)
            row: dict[str, object] = {
                "id": cid,
                "link_id": thread,
                "parent_id": parent,
                "subreddit": sub,
                "subreddit_id": sub_id,
                "author": author,
                "author_fullname": f"t2_fx{zlib.crc32(author.encode()) % 10**6:06d}" if c % 2 else None,
                "author_flair_text": None,
                "created_utc": created,
                "retrieved_utc": created + RETRIEVAL_LAG + rng.randrange(600),
                "score": max(-5, int(rng.gauss(4, 6))),
                "body": body,
                "edited": False,
                "distinguished": None,
                "stickied": False,
                "controversiality": int(rng.random() < 0.05),
                "gilded": 0,  # extra field: ingest must drop fields it doesn't know
            }
            rows.append(row)

    # ---- the messy rows ingest has to handle, placed deterministically
    rows[3]["author"] = "[deleted]"
    rows[3]["body"] = "[deleted]"
    rows[3]["author_fullname"] = None
    rows[10]["body"] = "[removed]"
    rows[17]["author"] = "AutoModerator"
    rows[17]["distinguished"] = "moderator"
    rows[17]["stickied"] = True
    rows[17]["body"] = "Reminder: keep it civil. This is an automated message."
    rows[25]["author"] = "fixture_reminder_bot"
    rows[25]["body"] = "I will remind you in 3 days."
    rows[40]["edited"] = int(rows[40]["created_utc"]) + 120  # type: ignore[arg-type]
    rows[41]["retrieved_on"] = rows[41].pop("retrieved_utc")  # older dumps use this name
    del rows[42]["score"]  # a row missing a field
    rows[350]["author"] = "Fixture_User_001"  # case variant: must hash like fixture_user_001
    rows.append(dict(rows[60]))  # exact duplicate id: ingest keeps one

    rows.sort(key=lambda r: (int(r["created_utc"]), str(r["id"])))  # type: ignore[arg-type]
    return rows


def render(rows: list[dict[str, object]]) -> str:
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)


def compress(src: Path, dest: Path) -> None:
    import zstandard  # only needed here; generate/check stay stdlib-only

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(zstandard.ZstdCompressor(level=10).compress(src.read_bytes()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("generate")
    sub.add_parser("check")
    c = sub.add_parser("compress")
    c.add_argument("src", type=Path)
    c.add_argument("dest", type=Path)
    args = ap.parse_args()

    if args.cmd == "compress":
        compress(args.src, args.dest)
        return 0
    text = render(generate())
    if args.cmd == "generate":
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(text, encoding="utf-8")
        print(f"wrote {FIXTURE} ({text.count(chr(10))} rows)")
        return 0
    if FIXTURE.read_text(encoding="utf-8") != text:
        print("fixture is stale: run `python3 scripts/make_fixture.py generate`", file=sys.stderr)
        return 1
    print("fixture up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
