#!/usr/bin/env python3
"""Block private details from entering this public repo.

Usage:
  check_public_safety.py --staged   # pre-commit: check files staged for commit
  check_public_safety.py --all      # CI / audit: check every tracked file
  check_public_safety.py FILE...    # check specific files

Checks (see docs/PUBLIC_REPO_POLICY.md):
  - forbidden paths (private/, data/, .env, dumps, parquet, model weights)
  - files larger than MAX_BYTES
  - generic patterns: emails, phone numbers, API keys/tokens, private-key blocks,
    account/credit/balance language, email-provenance phrases, Reddit usernames
  - terms in private/denylist.txt (local only; missing file = skipped)

Suppress a single line with the marker `public-safety: allow` (explain in the commit).
Stdlib only, so it runs anywhere without installing anything.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 5 * 1024 * 1024
ALLOW_MARKER = "public-safety: allow"
REPO = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip() or ".")
DENYLIST = REPO / "private" / "denylist.txt"

# Files that legitimately describe the patterns themselves.
SELF_EXEMPT = {"scripts/check_public_safety.py", "docs/PUBLIC_REPO_POLICY.md", "private/README.md", ".gitignore"}

FORBIDDEN_PATH = re.compile(
    r"^(private/(?!README\.md$)|data/|models/|checkpoints/|wandb/)"
    r"|(^|/)\.env($|\.)(?!example$)"
    r"|\.(zst|parquet|duckdb|duckdb\.wal|safetensors|bin|pt|ckpt|onnx|pem|key|p12)$"
)

EMAIL_ALLOW = re.compile(r"(noreply@anthropic\.com|@example\.(com|org)|@users\.noreply\.github\.com)$", re.I)

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("email address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("phone number", re.compile(r"(?<!\d)(\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)")),
    ("API key / token", re.compile(
        r"\b(sk-(ant-|proj-)?[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
        r"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[baprs]-[A-Za-z0-9-]{10,}|hf_[A-Za-z0-9]{30,})")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("secret assignment", re.compile(r"(?i)\b(api[_-]?key|secret|salt|token|password)\s*[:=]\s*['\"]?[A-Za-z0-9/+_-]{16,}")),
    ("account/credit details", re.compile(
        r"(?i)(\$[\d,]+(\.\d+)?\s*(in\s+)?(credits?\s+)?(granted|remaining|left|balance)"
        r"|credits?\s+(balance|granted|remaining)"
        r"|(usage|spend(ing)?|monthly)\s+cap\s+(of|at)\s+\$"
        r"|capped at \*{0,2}\$"
        r"|\$[\d,]+\s*/\s*month\s+(usage\s+)?cap"
        r"|\b(org|organization|account|customer)\s+id\s*[:=]"
        r"|\btier\s+\d\b.*\b(cap|limit|org)\b)")),
    ("private-source provenance", re.compile(
        r"(?i)\b(from|in|checked)\s+(my|his|her|their|ethan'?s)\s+(e-?mail|inbox|gmail|calendar|drive|dms?|texts?)\b"
        r"|\b(replied|wrote back|emailed|texted)\s+(asking|saying|that)\b")),
    ("Reddit username", re.compile(r"(?<![\w/])/?u/(?!\[)[A-Za-z0-9_-]{3,20}\b")),
]


def git_lines(*args: str) -> list[str]:
    out = subprocess.run(["git", *args], capture_output=True, text=True, cwd=REPO)
    return [l for l in out.stdout.splitlines() if l]


def load_denylist() -> list[re.Pattern[str]]:
    if not DENYLIST.exists():
        return []
    terms = [t.strip() for t in DENYLIST.read_text(encoding="utf-8").splitlines()]
    return [re.compile(r"(?i)(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])") for t in terms if t and not t.startswith("#")]


def staged_content(path: str) -> str | None:
    out = subprocess.run(["git", "show", f":{path}"], capture_output=True, cwd=REPO)
    return out.stdout.decode("utf-8", "replace") if out.returncode == 0 else None


def scan(path: str, text: str, size: int, deny: list[re.Pattern[str]]) -> list[str]:
    problems: list[str] = []
    if FORBIDDEN_PATH.search(path):
        problems.append(f"{path}: forbidden path for a public repo (see docs/PUBLIC_REPO_POLICY.md)")
        return problems
    if size > MAX_BYTES:
        problems.append(f"{path}: {size/1e6:.1f} MB exceeds {MAX_BYTES/1e6:.0f} MB limit")
    if "\x00" in text[:8000]:
        return problems  # binary: path/size checks only
    exempt = path in SELF_EXEMPT
    for n, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARKER in line:
            continue
        for rx in deny:
            if rx.search(line):
                problems.append(f"{path}:{n}: private denylist term {rx.pattern!r}")
        if exempt:
            continue
        for label, rx in PATTERNS:
            for m in rx.finditer(line):
                if label == "email address" and EMAIL_ALLOW.search(m.group(0)):
                    continue
                problems.append(f"{path}:{n}: {label}: {m.group(0)[:60]!r}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--staged", action="store_true")
    g.add_argument("--all", action="store_true")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args()
    deny = load_denylist()
    problems: list[str] = []

    if a.staged:
        paths = git_lines("diff", "--cached", "--name-only", "--diff-filter=ACMR")
        for p in paths:
            text = staged_content(p) or ""
            problems += scan(p, text, len(text.encode()), deny)
    else:
        paths = a.files or git_lines("ls-files")
        for p in paths:
            fp = REPO / p
            if not fp.is_file():
                continue
            data = fp.read_bytes()
            problems += scan(p, data.decode("utf-8", "replace"), len(data), deny)

    if problems:
        print("✗ public-safety check failed. This repo is PUBLIC (docs/PUBLIC_REPO_POLICY.md):\n")
        print("\n".join("  " + p for p in problems))
        print(f"\nMove private material to private/, or mark a false positive with `{ALLOW_MARKER}`.")
        print("Do NOT bypass with --no-verify.")
        return 1
    where = "staged files" if a.staged else f"{len(paths)} files"
    print(f"✓ public-safety: {where} clean" + ("" if deny else " (no private/denylist.txt: generic checks only)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
