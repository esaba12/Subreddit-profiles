# CLAUDE.md — Subreddit Issue Profiles

Read this every session. docs/PAPER.md is the plain-English overview of the method and the proof-of-concept scope. Then read docs/ROADMAP.md for what's next, docs/SPEC.md for how to build it, and docs/RESEARCH_PLAN.md for why (the research questions every component serves). Open decisions are in docs/QUESTIONS.md: if a task depends on an unanswered question, stop and ask.

## What this is
Per-issue stance profiles of subreddits ("r/worldnews: strongly pro-Israel, moderately pro-Ukraine, neutral on guns"). LLM labels a sample of comments → small classifier labels everything → aggregate to subreddit × issue × month scores with uncertainty. Public site + opt-in self-analysis of your own Reddit export.

This is a **research project first** (target: a methods + dataset paper and a CSS paper; see RESEARCH_PLAN §3) and a website second. The scientific core is *valid community-level estimates from noisy machine labels*: every pipeline stage must keep what the estimators need (inclusion probabilities, soft labels, provenance).

## Privacy rules (non-negotiable)
1. **No lookup of other users.** No page, API, CLI command, notebook output or export may show a stance, score or profile for a named or hashed individual other than the person running the opt-in self-analysis on their own data.
2. **Usernames are hashed at ingest** (HMAC-SHA256 with a secret salt in `.env`, never committed). Raw usernames never reach Parquet, DuckDB, logs, or model inputs. `[deleted]` / AutoModerator / known bots are dropped or flagged at ingest.
3. **Publish floor:** nothing is shown for a (subreddit, issue, period) cell with fewer than **50 distinct authors**; show "not enough data".
4. Comment text is used for labeling and training only. The website never shows raw comments. Example quotes, if any, are paraphrased or synthetic, never verbatim.
5. Self-analysis runs in the browser on the user's uploaded export; nothing is uploaded or stored server-side.
6. No user-level stance model outputs are saved to disk except aggregates. Debug samples go to `data/tmp/` and are deleted by `make clean-tmp`.

## Public repo rules (non-negotiable)
This repo is **public**. Read docs/PUBLIC_REPO_POLICY.md. In short:
1. **Never write into the repo** anything from email, calendar, Drive, chats or other connectors; names or messages of other people (contacts, recruiters, professors); credit amounts, grants, account tiers, usage caps or account IDs; secrets; real Reddit usernames or verbatim comments. If a task needs that context, keep it in the conversation or tell Ethan to put it in `private/` himself. Agents do not read or write `private/`.
2. Write decisions without their private backstory ("no faculty sponsor" is fine; who was asked and what they said is not).
3. Every commit passes `python3 scripts/check_public_safety.py --staged` (the pre-commit hook runs it). If it flags something, remove the content. Do not add `public-safety: allow` to real private details, and **never** use `--no-verify`, `git add -f`, or force-push.
4. Before opening a PR, run `python3 scripts/check_public_safety.py --all`.

## Stack
- Python 3.12, `uv` for env, `ruff` + `pyright`, `pytest`.
- Data: zstd NDJSON dumps → Parquet (partitioned by month) → DuckDB for queries; `polars` for transforms.
- ML: PyTorch, Hugging Face `transformers`, DeBERTa-v3 (base, then large); `sentence-transformers` (bge/e5-small) for relevance; `numpyro` for the hierarchical model; `ppi_py` / own code for PPI estimators; `quapy` for quantification baselines; Weights & Biases or MLflow for tracking.
- Labeling: OpenAI Batch API via the `openai` SDK, paid from API credits (models in `config/issues.yaml`, budget rules in docs/BUDGET.md); optional second family via `anthropic` or a local open-weights model. Prompts in `prompts/`, versioned.
- Compute: home PC (RTX 2080 8 GB, CUDA fp16) is the main trainer and bulk-inference box and holds the data drive; M4 MacBook Pro (MPS) for dev and small runs. Code must auto-detect cuda/mps/cpu. No university resources.
- Web: Next.js (static export) + TypeScript; precomputed JSON/Parquet from the pipeline; self-analysis in a Web Worker. Hosted on Vercel or Cloudflare Pages.

## Layout (target)
```
config/issues.yaml          issue definitions
prompts/                    labeling prompts (versioned, never edited after a paid run)
src/sip/                    python package `sip`
  ingest/  universe/  relevance/  sample/  annotate/  label/  gold/  train/  infer/  aggregate/  embed/  validate/  export/
web/                        Next.js site
notebooks/                  exploration only; nothing the pipeline depends on
data/                       gitignored: raw/, parquet/, labels/, gold/, models/, exports/
experiments/                experiment configs (E1–E7, ablations A1–A10)
reports/                    generated results (tables, plots) per run
docs/                       SPEC, RESEARCH_PLAN, ROADMAP, QUESTIONS, ANNOTATION_GUIDE, RESEARCH, research/
tests/
```

## Commands
```
uv run sip ingest   --months 2023-01..2026-12
uv run sip universe && uv run sip relevance --issues core
uv run sip sample   --purpose llm_train --n 150000
uv run sip label    --estimate        # prints cost, then 🛑
uv run sip label    --run --approve <estimate_id>   # only after Ethan says yes
uv run sip annotate --batch pilot-1   # local labeling UI (subreddit hidden)
uv run sip train    --issue all
uv run sip infer
uv run sip aggregate --method cascaded_ppi
uv run sip embed    --window 2025
uv run sip experiment experiments/e1_estimators.yaml
uv run sip validate
uv run sip export --web
```

## Research-integrity rules
1. **Gold sets are sacred.** `gold_dev` is for prompt/model development; `gold_infer` and `gold_audit` are never looked at while tuning prompts, thresholds or hyperparameters. A test enforces that training/tuning code can't read them.
2. **Freeze before you measure.** Prompt version + model IDs are frozen and recorded before `gold_infer` is drawn. Changing either after that means a new version and re-running evaluation.
3. **Every sample has an inclusion probability.** No ad-hoc sampling: everything goes through `sip sample` so estimators stay unbiased.
4. **Keep probabilities, not just labels** (teacher distributions, student softmaxes). Aggregation needs them.
5. **Report community-level metrics** (bias, CI coverage, error per $) alongside comment-level F1. F1 alone is never the headline.
6. **Never invent citations or numbers.** Cite docs/research/ files or primary sources; mark anything unverified.
7. Experiments are configs in `experiments/` (YAML), results land in `reports/` with the git SHA; notebooks don't produce paper numbers.

## How to work
- Follow docs/ROADMAP.md in order. **🛑 means stop and ask Ethan** (paid API runs, downloads > 50 GB, hand-labeling, anything public).
- Small, scoped PRs; Ethan merges.
- Every paid call goes through one budget guard that prints an estimate and requires `--approve`.
- Determinism: fix seeds; log config + git SHA + prompt version with every artifact.
- Never hard-code a political compass or left/right axis into the scoring.
