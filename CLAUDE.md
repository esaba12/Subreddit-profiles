# CLAUDE.md — Subreddit Issue Profiles

Read this every session. Then read docs/SPEC.md for what to build and docs/ROADMAP.md for what's next.

## What this is
Per-issue stance profiles of subreddits ("r/worldnews: strongly pro-Israel, moderately pro-Ukraine, neutral on guns"). LLM labels a sample of comments → small classifier labels everything → aggregate to subreddit × issue × month scores with uncertainty. Public site + opt-in self-analysis of your own Reddit export.

## Privacy rules (non-negotiable)
1. **No lookup of other users.** No page, API, CLI command, notebook output or export may show a stance, score or profile for a named or hashed individual other than the person running the opt-in self-analysis on their own data.
2. **Usernames are hashed at ingest** (HMAC-SHA256 with a secret salt in `.env`, never committed). Raw usernames never reach Parquet, DuckDB, logs, or model inputs. `[deleted]` / AutoModerator / known bots are dropped or flagged at ingest.
3. **Publish floor:** nothing is shown for a (subreddit, issue, period) cell with fewer than **50 distinct authors**; show "not enough data".
4. Comment text is used for labeling and training only. The website never shows raw comments; example quotes (if any) are paraphrased or only from posts with high score and no username.
5. Self-analysis runs in the browser on the user's uploaded export; nothing is uploaded or stored server-side.
6. No user-level stance model outputs are saved to disk except aggregates. Debug samples go to `data/tmp/` and are deleted by `make clean-tmp`.

## Stack
- Python 3.12, `uv` for env, `ruff` + `pyright`, `pytest`.
- Data: zstd NDJSON dumps → Parquet (partitioned by month) → DuckDB for queries; `polars` for transforms.
- ML: PyTorch, Hugging Face `transformers`, DeBERTa-v3 (base, then large).
- Labeling: Anthropic Message Batches API via `anthropic` SDK; prompts in `prompts/`, versioned.
- Web: Next.js (static export) + TypeScript; precomputed JSON/Parquet from the pipeline; self-analysis in a Web Worker. Hosted on Vercel or Cloudflare Pages.

## Layout (target)
```
config/issues.yaml          issue definitions
prompts/                    labeling prompts (versioned, never edited after a paid run)
src/sip/                    python package `sip`
  ingest/  filter/  sample/  label/  gold/  train/  infer/  aggregate/  embed/  validate/  export/
web/                        Next.js site
notebooks/                  exploration only; nothing the pipeline depends on
data/                       gitignored: raw/, parquet/, labels/, gold/, models/, exports/
docs/                       SPEC, ROADMAP, RESEARCH, ANNOTATION_GUIDE, QUESTIONS, research/
tests/
```

## Commands
```
uv run sip ingest   --months 2023-01..2026-12
uv run sip filter   --issues core
uv run sip sample   --n 150000
uv run sip label    --estimate        # prints cost, then 🛑
uv run sip label    --run --approve   # only after Ethan says yes
uv run sip train    --issue all
uv run sip infer
uv run sip aggregate
uv run sip validate
uv run sip export --web
```

## How to work
- Follow docs/ROADMAP.md in order. **🛑 means stop and ask Ethan** (paid API runs, downloads > 50 GB, hand-labeling, anything public).
- Small, scoped PRs; Ethan merges.
- Every paid call goes through one budget guard that prints an estimate and requires `--approve`.
- Determinism: fix seeds; log config + git SHA + prompt version with every artifact.
- Never hard-code a political compass or left/right axis into the scoring.
