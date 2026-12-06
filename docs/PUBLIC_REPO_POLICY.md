# Public repo policy

This repository is **public**. Anything committed, including in old commits, can be read, cloned and archived by anyone. Deleting a file later does not remove it from history. This policy applies to Ethan, collaborators and every AI agent working in the repo.

## Never commit

| Category | Examples | Where it goes instead |
|---|---|---|
| **Other people's details** | names of contacts, recruiters, professors, account managers; anything they wrote to Ethan | `private/` |
| **Correspondence and connector content** | anything read from email, calendar, Drive, Slack or chat ("checked from my email…", "X replied asking…") | `private/` |
| **Financial and account details** | credit balances or grants, account tiers, usage caps, org/account IDs, billing info, invoices | `private/` (caps for the budget guard go in `config/budget.yaml` as plain numbers) |
| **Secrets** | API keys, tokens, salts, passwords, `.env` contents, private keys | `.env` (gitignored) or a password manager |
| **Personal contact info** | emails, phone numbers, addresses (other than public maintainer contact placed on purpose) | nowhere |
| **Reddit user data** | usernames, `u/name` mentions, author hashes, verbatim comments, per-comment labels keyed to IDs | `data/` (gitignored); releases only via the gated process in RESEARCH_PLAN §8 |
| **Data files** | `.zst`, `.parquet`, `.duckdb`, model weights, anything > 5 MB | `data/`, `models/` (gitignored) |

## OK to commit
- Hardware specs, public list prices, cost estimates, budget caps as numbers.
- Model names, public datasets, citations.
- Synthetic examples (clearly made up, no real usernames).
- Decisions, written without the private context behind them ("decided: no faculty sponsor" is fine; who was asked and what they said is not).

## The `private/` folder
- Gitignored except `private/README.md`. Keep credit notes, contacts, to-dos involving other people, and `private/denylist.txt` here.
- `private/denylist.txt`: one term per line (names, account IDs, anything sensitive). The safety check blocks any commit containing these terms. It lives in `private/` because a public denylist would itself leak the names.

## Enforcement (three layers)
1. **Pre-commit hook** (`.pre-commit-config.yaml`): runs `scripts/check_public_safety.py --staged` (generic patterns + your private denylist), `gitleaks` (secrets) and a large-file check on every commit.
2. **CI** (`.github/workflows/public-safety.yml`): runs the same check (generic patterns) plus gitleaks on every push and PR. A failing check means the change does not merge.
3. **Agent rules**: CLAUDE.md "Public repo rules", and `.claude/settings.json` denies `--no-verify` commits and force-pushes for Claude Code.

False positive? Add `public-safety: allow` in a comment on that line, and explain why in the commit message. Never use `git commit --no-verify`.

## If something slips through
1. Stop. Don't just delete it in a new commit: it stays in history.
2. Rotate it if it's a secret (revoke the key first).
3. Rewrite history (`git filter-repo --replace-text` or squash) and force-push. That is the one sanctioned force-push; Ethan does it himself.
4. Ask GitHub Support to purge cached views if it was sensitive ("Removing sensitive data from a repository" in GitHub docs).
5. Add the term to `private/denylist.txt` or a pattern to the checker so it can't happen again.
