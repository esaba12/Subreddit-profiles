# ROADMAP v2

Work top to bottom. 🛑 = stop and get Ethan's explicit OK (money, big downloads, hand-labeling, anything public, anything touching individuals). Each phase ends with a short `reports/phase-N.md` (what was done, numbers, surprises). Dates assume the Winter 2027 semester; adjust in QUESTIONS Q2.

Legend: **[A]** feeds Paper A (methods + dataset), **[B]** feeds Paper B (CSS), **[W]** website.

---

## Phase 0: Foundations (Dec 2026)
- [ ] 🛑 Answer docs/QUESTIONS.md (at least Q1–Q6).
- [ ] 🛑 **Data preservation (~1.9 TB):** download Arctic Shift monthly RC/RS files 2023-01 → latest (2026-11 lands ~Dec 10–15) and, if seeded, the 2016–2018 months for embedding validation; see research/04-data-access.md "What to do in December". Record checksums in `data/raw/MANIFEST.tsv`. Time one month of ingest first.
- [ ] Check whether 2023-07…10 files carry real scores (sample); record result in research/04.
- [ ] Ethan: check API credits and rate limits (tracked in `private/`, never committed).
- [ ] Set up the home PC (CUDA, uv env, data drive) and the Mac (MPS) with the same code path.
- [x] Repo scaffolding: `uv` project, `src/sip` package, `sip` CLI (Typer), ruff, pyright, pytest, pre-commit, GitHub Actions (lint, types, tests, privacy scan).
- [x] `config/budget.yaml` + budget guard module (estimate → approve id → run) with tests.
- [x] Fixture: 2 subreddits × 1 month sample in `tests/fixtures/` (synthetic or tiny real sample with hashed authors) and `make reproduce-small`. (Synthetic: `scripts/make_fixture.py`.)

## Phase 1: Ingest + baseline map (Jan, weeks 1–2) [W][B]
- [x] `sip ingest`: zst NDJSON → Parquet, HMAC author hashing, bot/deleted flags, `score_age`. Tests: schema, no raw `author` column, hash determinism, throughput benchmark. (Tested on the synthetic fixture only. Benchmark: ~138k rows/s single process on the M4, below the 200k/core target; parallelize over files and re-measure on real data.)
- [ ] `sip universe`: top-N selection + English filter + activity stats.
- [ ] Load Waller & Anderson's released 2005–2018 embeddings + scores; export a baseline "2018 partisan map" JSON.
- [ ] Minimal web skeleton (Next.js static) showing the baseline map with a clear "2018 data, interaction-based" label. 🛑 before deploying publicly.

## Phase 2: Relevance + sampling (Jan, weeks 3–4) [A]
- [ ] `sip relevance` 3a (lexical) and 3b (embedding prototypes); per-issue candidate counts by subreddit/month.
- [ ] `sip sample` with strata + inclusion probabilities; samples table.
- [ ] Annotation tool (`sip annotate`, Streamlit or Label Studio config) with subreddit hidden, timer, skip, wellbeing breaks.
- [ ] 🛑 **Pilot labeling:** Ethan + annotator 2 label 100 items per core issue; compute α; revise ANNOTATION_GUIDE + issue definitions; repeat until α ≥ 0.6.
- [ ] Draw `gold_dev` (~500).

## Phase 3: Teacher labels (Feb, weeks 1–3) [A]
- [ ] Prompt development on `gold_dev` only; freeze `prompts/stance_label_v2.md` + model IDs.
- [ ] Bias-probe suite ("IssueCheck": party names, subreddit names, entity swaps, negation, quoting, sarcasm) and runner.
- [ ] 🛑 `sip label --estimate` on 1k → approve → pilot run on 5k with ≥2 model families; report agreement with `gold_dev`, flip rates, cost.
- [ ] 🛑 Draw + label `gold_infer` (~3–4k, 500 double-coded). Human hours: ~30–40.
- [ ] 🛑 Full LLM labeling run (100k–300k) after pilot metrics pass SPEC §5 acceptance rule.
- [ ] Dawid–Skene / Snorkel label model → soft labels.

## Phase 4: Students (Feb week 4 – Mar week 2) [A]
- [ ] Training runs on the home PC (RTX 2080); cloud GPU only if needed 🛑.
- [ ] Train architectures A, B, C (SPEC §6.2) on soft labels, 3 seeds; thread-split, out-of-community, out-of-time evals.
- [ ] Ablations A1–A6, A8 (RESEARCH_PLAN §6).
- [ ] Learning curves + routing comparison (E3).
- [ ] Calibration (temperature scaling, multicalibration); model card.
- [ ] `sip infer` over all candidates + 1% random recall audit.

## Phase 5: Aggregation + the methods paper core (Mar) [A]
- [ ] Implement estimators: CC, PCC, ACC, PACC, SLD (QuaPy), inverse-confusion, PPI, PPI++, stratified PPI, DSL, cascaded multi-group PPI, HB small-area model.
- [ ] Semi-synthetic simulation harness (E1) with tests for unbiasedness on known truth.
- [ ] 🛑 Label `gold_audit` (~10 subreddits × ~300). Human hours: ~25.
- [ ] Run E1, E2, E4. Write `reports/estimators.md` with coverage tables.
- [ ] Choose production estimator; `sip aggregate` writes `cells`.

## Phase 6: Embeddings, endorsement, website (Apr) [B][W]
- [ ] `sip embed`: reproduce W&A on 2016–2018 (validate vs released vectors), then 2023, 2024, 2025, 2026 windows; issue axes.
- [ ] E5 (behavior vs text, dimensionality) and E6 (said vs endorsed, mobilization validation).
- [ ] `sip validate` blocking checks; `sip export --web`.
- [ ] Website v1: profiles, issue pages, map, compare, methods; editorial design; Lighthouse ≥ 90.
- [ ] `/me` self-analysis: in-browser export parsing + community-mix view; optional ONNX student (int8) on own comments; CSP + no-network test.
- [ ] 🛑 Public launch decision (QUESTIONS Q8).

## Phase 7: Papers + extensions (May →)
- [ ] Paper A draft (C1 + C2 + RQ3/RQ4); dataset card + gated release (gold labels under a data-use agreement; aggregates open).
- [ ] Paper B draft (C3 + C4).
- [ ] 🛑 Submission targets confirmed (QUESTIONS Q2).
- [ ] Stretch: E7 (Oct 7 decomposition; ban-bot natural experiment).
- [ ] Extended issues (6 more) via target-conditioned student + 100-item pilots.
- [ ] Bluesky extension (feeds/lists as communities) — separate spec.
