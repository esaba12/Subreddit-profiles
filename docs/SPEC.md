# SPEC v2: Subreddit Issue Profiles

Status: draft v2 (Dec 2026). Literature references R1–R4 = docs/research/01–04. Replaces the v1 spec from the planning chat. Companion docs: [RESEARCH_PLAN.md](RESEARCH_PLAN.md) for the research questions and experiments; [ROADMAP.md](ROADMAP.md) for the order of work; [QUESTIONS.md](QUESTIONS.md) for open decisions; [research/](research/) for cited literature.

Notation: a **cell** is one (subreddit *s*, issue *k*, period *t*). A **comment** is *i*. Stance labels are ordinal y ∈ {−2,−1,0,+1,+2} plus `not_about` (∅).

---

## 0. Goals and non-goals

**Goals**
1. For the top N (2,000–5,000) subreddits, estimate per-issue stance for 5 core issues (then 11) per month, from 2023 onward, **with calibrated uncertainty**.
2. Report two quantities per cell: **said** (what commenters write) and **endorsed** (what the community upvotes), and their gap.
3. Produce research artifacts: a multi-issue, community-stratified gold dataset; a distilled classifier; a statistically valid aggregation method; a paper.
4. Public website with subreddit profiles and an opt-in, in-browser self-analysis.

**Non-goals**
- Any stance for an identifiable individual other than a user analyzing their own export.
- A hard-coded left/right axis or political compass. (Whether low-dimensional structure exists is tested, not assumed: RQ5.)
- Real-time scoring. Monthly batch is enough.
- Moderation tooling (ban bots, "brigader" lists). We will not build tools that act on individuals.

---

## 1. Data sources

Details, dates and verification: [research/04-data-access.md](research/04-data-access.md). Summary of the plan, subject to that doc:

| Source | Use | Notes |
|---|---|---|
| Arctic Shift monthly dumps (whole-Reddit RC/RS files, zst NDJSON) | **primary** 2023→2026-10 (2026-11 due mid-Dec) | ~1.82 TB of comment files for 2023–2026 (~14B comments); filter to our universe at ingest. Scores re-fetched ~36 h after posting since 2023-11. From 2026-10, comments only ~90–95% complete (Reddit ID change). Future after March 2027 uncertain. |
| Arctic Shift API + per-subreddit download tool | spot checks, small backfills | dynamic rate limits, no uptime guarantee |
| Academic Torrents | 2005–2024-12 bundle (2016–2018 for Waller & Anderson validation) | Watchful1 removed all his torrents incl. per-subreddit top-40k at Reddit's request (Jul 2026); older bundles may be unseeded |
| Reddit for Researchers (BigQuery) | not used (needs a faculty sponsor; personal project) | free, needs university affiliation + ethics letter + sponsor + named subreddits; hashed IDs, 6-month lag, no redistribution; scores not confirmed |
| Waller & Anderson (2021) release (`github.com/CSSLab/social-dimensions`) | baseline community embeddings + scores (≤2018) | 150-d, 10k subreddits; no license file: cite, don't redistribute |
| Public stance datasets (P-Stance, SemEval-2016, VAST, Ali et al. 2025 Reddit I/P set: 9,969 comments) | out-of-domain baselines, I/P test set | Ali et al. repo has no license (Kaggle source is ODC-By): use for evaluation, ask authors before redistributing |
| r/PoliticalCompassMemes flairs | weak, self-reported labels (rough) | Colacrai et al. (WWW '24) set is 2020–22 with anonymized users, so not joinable; rebuild from `author_flair_text` in the dumps, in memory, aggregates only |
| Bluesky (Jetstream) | phase 7 cross-platform | AT Protocol; feeds/lists as "communities" |

**Fields kept** (comments): `id, link_id, parent_id, subreddit, subreddit_id, author → author_hash, created_utc, score, body, edited, distinguished, stickied, controversiality, retrieved_on/retrieved_utc` (needed for score-snapshot timing), `author_flair_text` (PCM only, aggregated). Submissions: `id, subreddit, title, selftext (truncated), url_domain, score, num_comments, created_utc, over_18, link_flair_text`.

**2023 score caveat:** Arctic Shift's original Jul–Oct 2023 files recorded scores at posting time (mean ≈ 1); some months were re-scored later. Sample those months before using scores; exclude if still unscored (R4).

**Score caveat:** dump scores are snapshots and Reddit fuzzes displayed votes. Since Nov 2023 Arctic Shift re-fetches items ~36 h after creation and overwrites the score (R3 §1.3), giving a near-fixed retrieval lag; earlier data has variable lag. Store `score_age = retrieved_utc − created_utc`. All "endorsed" metrics use within-thread comparisons at harmonised lag (§7.3); RQ6 analyses default to post-2023-11 data.

---

## 2. Storage layout and schema

```
data/
  raw/{source}/{YYYY-MM}/...zst            # untouched downloads, checksummed in data/raw/MANIFEST.tsv
  parquet/comments/month=YYYY-MM/*.parquet # zstd, row groups ~128MB, sorted by (subreddit, created_utc)
  parquet/submissions/month=YYYY-MM/*.parquet
  derived/
    subreddits.parquet                      # selection universe + activity stats
    relevance/{issue}/month=.../*.parquet   # stage-1 scores for every comment in universe
    samples/{sample_id}.parquet             # what was sent to LLM/humans, with stratum + inclusion prob
    labels_llm/{labeler}/{prompt_ver}/*.parquet
    labels_gold/{issue}/{batch}.parquet
    preds/{model_id}/month=.../*.parquet    # per comment × issue: p(∅), p(y) vector
    cells/{model_id}/{method}/scores.parquet
    embeddings/{window}/community_vectors.parquet
  sip.duckdb                                # views over all of the above
```

Core tables (DuckDB views):

```sql
comments(id TEXT PK, link_id TEXT, parent_id TEXT, subreddit TEXT, author_hash BLOB,
         created_utc TIMESTAMP, retrieved_utc TIMESTAMP, score INT, controversiality INT,
         body TEXT, is_bot BOOL, is_removed BOOL, month TEXT)
submissions(id TEXT PK, subreddit TEXT, title TEXT, selftext TEXT, domain TEXT, score INT,
            num_comments INT, created_utc TIMESTAMP, flair TEXT, month TEXT)
samples(sample_id TEXT, comment_id TEXT, issue_scope TEXT, stratum TEXT, incl_prob DOUBLE, purpose TEXT)
          -- purpose ∈ {llm_train, llm_dev, gold_test, gold_rectifier, gold_agreement, active_round_n}
labels_llm(comment_id, labeler, prompt_version, issue, stance SMALLINT NULL, not_about BOOL,
           uncertain BOOL, hostile BOOL, inherits_parent BOOL, p_json TEXT, rationale TEXT,
           input_tokens INT, output_tokens INT, cost_usd DOUBLE, created_at TIMESTAMP)
labels_gold(comment_id, issue, annotator_id, stance, not_about, uncertain, sarcasm, hostile,
            adjudicated BOOL, batch TEXT, guide_version TEXT)
preds(comment_id, model_id, issue, p_not_about REAL, p_m2 REAL, p_m1 REAL, p_0 REAL, p_p1 REAL, p_p2 REAL)
cells(subreddit, issue, period, method, n_comments, n_authors, n_on_topic,
      salience, said_mean, said_lo, said_hi, endorsed_mean, endorsed_lo, endorsed_hi,
      gap, gap_lo, gap_hi, share_pos, share_neg, share_neutral, published BOOL, model_id, run_sha)
```

**Author hashing:** `author_hash = HMAC_SHA256(SALT, lower(author))[:16]`. Salt in `.env` (`SIP_AUTHOR_SALT`), rotated never during a study (rotation breaks joins), destroyed at project end. `[deleted]`, `AutoModerator`, and a bot list (`config/bots.txt` + heuristics: >50% identical bodies, known bot name suffixes) are flagged at ingest.

---

## 3. Pipeline

Each step is a `sip` subcommand, idempotent, and writes a manifest (`config hash, git SHA, inputs, row counts, wall time, $ cost`) to `data/derived/_runs/`.

### Step 1: `sip ingest`
Stream zst NDJSON (`zstandard` with `max_window_size=2**31`), project fields, hash authors, drop exact-duplicate IDs, write Parquet partitioned by month. Target throughput ≥ 200k rows/s/core; parallel over files. Tests: schema, hash determinism, no raw `author` column anywhere (a test greps Parquet schemas).

### Step 2: `sip universe`
Select subreddits: ≥ X comments and ≥ 500 distinct authors in the study window, not NSFW-only, not primarily non-English (fastText lid on a 1k sample; English share ≥ 80%). Output `subreddits.parquet` with activity stats and rank. N target: top 5,000 by distinct authors, plus every seed subreddit from `issues.yaml`.

### Step 3: `sip relevance` (stage-1 issue detection)
Purpose: cheaply find candidate on-topic comments per issue. Recall matters more than precision here.
- **3a Lexical:** keyword/regex from `issues.yaml` (case-folded, word boundaries, multiword) on body + parent + post title. Fast (DuckDB `regexp_matches`).
- **3b Semantic:** embed comments with a small sentence encoder (e.g. `bge-small`/`e5-small`, 384-d, ONNX on CPU/GPU) and score cosine similarity to issue prototype vectors (mean of issue description + 50 LLM-confirmed on-topic examples). 
- **3c Learned:** after the first labeling round, a distilled relevance head (part of the step-6 model) replaces 3b.
- Candidate set = 3a ∪ (3b ≥ τ_k), τ_k set so that estimated recall ≥ 0.95 on a gold random sample (measured, reported). **Recall of the relevance stage is an explicit evaluation target** because missed on-topic comments bias salience and stance.

### Step 4: `sip sample`
Draw labeling samples with **known inclusion probabilities** (needed for unbiased estimation, §7). Strata: issue × relevance-score decile × subreddit-size tier × period. Over-sample high-relevance and rare communities; always include a slice of low-relevance comments (to measure missed recall). Every sampled row records `stratum` and `incl_prob`.

Purposes and sizes (core 5 issues):
| Purpose | Size | Labeled by |
|---|---|---|
| `llm_train` | 100k–300k | LLM |
| `llm_dev` | 5k | LLM |
| `gold_dev` | ~500 | humans; prompt development ONLY, never used for inference |
| `gold_infer` | ~3,000–4,000, stratified over issue × LLM class × LLM-confidence decile × community cluster, oversampling low-confidence and cross-LLM-disagreement strata | humans; 500 double-coded. Doubles as test set and PPI rectifier |
| `gold_audit` | ~10 audit subreddits × ~300 on-topic comments | humans; used ONLY to measure CI coverage (§9.2) |

Freeze prompt + model IDs **before** drawing `gold_infer` (R2 §5).

### Step 5: `sip label` (LLM annotation)
- One request per comment covering all active issues (prompt `prompts/stance_label_v1.md`), JSON schema output, temperature 0, prompt caching on the static system prompt, Batch API.
- **Probabilities, not just labels:** request the label distribution via (a) K=5 samples at T=0.7 on a 10% subset for calibration study, and/or (b) a verbalized confidence field; store as `p_json`. Soft labels are used in distillation (§6.3).
- **Labelers (paid from API credits, docs/BUDGET.md):** primary `gpt-6.1-terra`, cheap `gpt-6-luna`, reference `gpt-6.2-sol` (models and batch prices in `config/issues.yaml`). Optional second family: Claude Haiku 5.5 (if Anthropic credits remain) or an open-weights 7–8B instruct model on the home PC.
- **Multi-labeler subset:** 10k comments labeled by ≥3 labelers (terra, sol, and the second family) to study disagreement and to enable a Dawid–Skene label model.
- **Budget guard:** `sip label --estimate` counts tokens with the provider's token counter on a 1k sample, extrapolates, prints $ with ±20%, and exits. `--run` requires `--approve <estimate_id>`. Hard cap from `config/budget.yaml`. 🛑 Ethan approves every paid run.
- **Bias probes** (cheap, run on 1k): counterfactual rewrites that (i) insert/remove party names, (ii) add the subreddit name, (iii) swap target entities (Israel↔Palestine, Russia↔Ukraine) in symmetric templates. Report label flip rates (RQ3).

### Step 6: `sip train` (student models)
See §6.

### Step 7: `sip infer`
Run the student on the full candidate set (and on a random 1% of non-candidates for recall auditing). Mixed-precision, sorted by length for packing, ONNX/TensorRT optional. Output per-comment probabilities. Estimate throughput: DeBERTa-v3-base ≈ 800–1,500 comments/s on one A100-class GPU at 256 tokens → 50M comments ≈ 10–17 GPU-hours.

### Step 8: `sip aggregate`
See §7.

### Step 9: `sip embed` (community embeddings)
Rebuild Waller & Anderson-style community embeddings on 2023–26 data (§8). Produces per-window community vectors and seed-pair axes.

### Step 10: `sip validate`
Runs every check in §9 and writes `reports/validation_{run}.md` with tables and plots. A run cannot be exported unless all **blocking** checks pass.

### Step 11: `sip export`
Writes the website bundle (`web/public/data/`): `subreddits.json`, per-subreddit `profiles/{s}.json`, per-issue leaderboards, time series, method metadata. Applies the publish floor and drops suppressed cells. Also exports `selfcheck_bundle.bin` for the in-browser self-analysis (§10.2).

---

## 4. Issues

Defined in `config/issues.yaml` (v2, 18 issues). `tier: poc` (6) = israel_palestine, guns, abortion, immigration, healthcare, capitalism_socialism. `tier: mvp` (12 more) = ukraine_russia, china, us_role_abroad, taxes_spending, labor_unions, housing, climate_energy, ai_regulation, policing, drug_policy, free_speech, trans_rights. PoC issues get the full human gold set; MVP additions get a lighter one (~100 labels each) until promoted. Earlier docs' "core 5" now means the PoC 6. Each has two positions in policy terms (no party names), keywords, and expected-lean seed subreddits used only for validation and axis seeding.

Adding an issue requires: definitions, 100-item pilot with α ≥ 0.6, prompt examples, and relevance recall ≥ 0.9 measured. The target-conditioned student (§6.2 option C) is what makes adding issues cheap.

---

## 5. Labels: taxonomy and quality

- Ordinal stance −2..+2, plus `not_about`; flags `uncertain, hostile, sarcasm, inherits_parent`; optional `rationale_tag` per issue (e.g. Ukraine: isolationist / pro_russia / peace_now).
- Human gold per [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md). Agreement: Krippendorff's α (ordinal) per issue, and Cohen's κ on 3-way direction (neg/neutral/pos).
- LLM vs human: per-issue confusion matrices, macro-F1 (3-way and 5-way), ordinal MAE, relevance precision/recall, calibration (ECE) of LLM confidences.
- **Accept the LLM labeler for an issue only if** LLM–human agreement ≥ human–human agreement − 0.1 (α). Otherwise fix the prompt or definitions; do not proceed.

---

## 6. Models

### 6.1 Inputs
`[ISSUE?] <sep> r/<subreddit>? <sep> TITLE: <post title> <sep> PARENT: <parent, ≤128 tok> <sep> COMMENT: <body, ≤256 tok>`. Whether to include the subreddit name and the parent are ablations (A2, A3). Default: title + parent included, subreddit name **excluded** (to avoid learning "r/Conservative ⇒ right" shortcuts that would make community aggregates circular).

### 6.2 Architectures (compare; pick by validation)
| ID | Architecture | Why |
|---|---|---|
| A | Per-issue DeBERTa-v3-base, 6-way softmax (∅ + 5 ordinal) | simplest baseline |
| B | **Multi-task encoder**: shared DeBERTa-v3 (base/large), per-issue heads = relevance (sigmoid) + ordinal stance (CORAL/CORN cumulative logits) | shares signal across issues; ordinal-aware; one forward pass for all issues |
| C | **Target-conditioned cross-encoder**: input prefixed with the issue's natural-language definition; one head (∅ + ordinal). | zero/few-shot to new issues; tests cross-target transfer (RQ4) |
| D | Small LLM student: Qwen/Llama 1–8B + LoRA, generative labels | upper bound for "how much does the student lose"; too slow for 50M comments, used for analysis |
| E | Context model: thread-aware (parent chain via hierarchical encoder) | tests value of conversational context (A3) |

Default production model: **B with DeBERTa-v3-large if budget allows, else base.**

### 6.3 Training objective
- Soft-label distillation: cross-entropy to the LLM label distribution (from samples / multi-labeler / Dawid–Skene posterior), temperature-scaled; vs hard labels (ablation A4).
- Ordinal loss for stance (CORN) + BCE for relevance; loss on stance only when relevant.
- Noise-robust variants: generalized cross-entropy, label smoothing, co-teaching (A5).
- Class imbalance: `not_about` dominates. Train relevance on all, stance on relevant; report per-class metrics.
- Calibration: temperature scaling on `gold_test`-disjoint dev; report ECE before/after.
- Splits: **by thread** (link_id) to avoid leakage; additional **out-of-community** split (held-out subreddits) and **out-of-time** split (train ≤ 2024-06, test ≥ 2025-01).
- Hyperparameters: lr 1e-5–3e-5, batch 32, 3 epochs, warmup 6%, max_len 384, bf16, seeds ×3. Track with Weights & Biases or MLflow (local).

### 6.4 Label-efficiency and active learning
- Learning curves on LLM labels: 5k, 10k, 25k, 50k, 100k, 200k, 300k.
- Human-only (≈2k) vs LLM-only vs LLM + human fine-tune vs LLM with human-rectified loss.
- Active selection for the next LLM batch: uncertainty, BALD (MC-dropout), and community-coverage sampling (prioritize under-covered communities); compare to random at equal $.
- Report results as **community-level error per dollar** (the quantity we care about), not only comment-level F1.

---

## 7. Aggregation and scoring

The scientific core. Naive "average the classifier's predictions per subreddit" is biased under **label shift**: the classifier's errors differ by community (a pro-Israel sub's sarcastic comments, a debate sub's quoting). We implement and compare:

### 7.1 Estimators (per cell, issue k)
Let ŷ_i be the student's prediction / probability vector for on-topic comments in the cell.
1. **CC** (classify & count): mean of argmax labels.
2. **PCC** (probabilistic classify & count): mean of expected stance E[y|x_i].
3. **ACC / PACC** (adjusted counts): correct using the confusion matrix estimated on gold (Forman). Requires a stable confusion matrix; we estimate it per stratum.
4. **PPI / PPI++** (prediction-powered inference): θ̂ = mean_unlabeled(f(x)) − mean_gold(f(x) − y), with power tuning; gives valid CIs with a small gold set. Applied per stratum, not per cell (too little gold per cell).
5. **Cascaded multi-group PPI (our method, RESEARCH_PLAN C1):** humans rectify the LLM within community clusters (clusters from text embeddings, not an ideology axis); LLM labels rectify the student within each subreddit; sparse cells shrink via prediction-powered smoothing / multi-task PPI. Requires the transport assumption (LLM–human error stable within cluster), tested on `gold_audit`.
6. **Hierarchical Bayesian (HB) small-area model** (strong competitor): cell true mean θ_{s,k,t} with a multilevel prior (community, issue, time random effects + **graph prior from community embeddings**: neighbours in co-commenting space share strength), classifier error modelled with a confusion matrix whose parameters vary by stratum and are informed by the gold/rectifier set. Fit with NumPyro (NUTS or SVI). Output posterior mean + 90% intervals.

Metrics per cell:
- **salience** = share of comments on-topic (relevance-corrected).
- **said** = mean stance over on-topic comments, each comment weight 1 (or 1/author-count to prevent single prolific authors dominating: "author-balanced said", default).
- **endorsed** = score-weighted mean stance with weights w_i = g(score_i, score_age_i) where g = max(0, score−1) baseline, and a model-based variant: E[stance] under a model of upvotes conditional on thread and position (§7.3).
- **gap** = endorsed − said with CI; flag if CI excludes 0 and |gap| > δ.
- **polarization within cell** = share at ±2 vs 0; bimodality index.

### 7.2 Publish rule
Publish a cell iff n_authors ≥ 50 **and** CI width ≤ w_max (default 1.0 on the −2..+2 scale) **and** validation passes. Otherwise "not enough data".

### 7.3 Endorsement modelling
Scores depend on time-of-posting, thread position, parent score, and score age. Fit a within-thread model (R3 §5.1): rank-normalised score_i ~ thread FE + depth + log(minutes after parent) + sibling count at entry + length + score_hidden + retrieval lag + stance_i·β_{s,k}; β_{s,k} is the cell's *conditional endorsement* of positive stance. Report this alongside the simple weighted mean. Compare gaps against known mobilization events (RQ6).

### 7.4 Time
Monthly cells; smoothed series with a local-level state-space model (Kalman) for display. Event studies (Oct 7 2023, US 2024 election, Dobbs anniversaries) use unsmoothed estimates.

---

## 8. Community embeddings (interaction signal)

Reproduce Waller & Anderson (2021): community × community co-commenting matrix from author overlap (hashed authors), PMI-weighted, word2vec-style factorization (or their released code), 150-d vectors per window (yearly 2023, 2024, 2025, 2026). Axes from seed pairs (their method: average of difference vectors over seed pairs matched by similarity). We build **issue axes** using `seed_subreddits` from `issues.yaml` and auto-expanded pairs, then project all communities.

Uses:
- **Baseline** (week-1 map with 2018 scores; then 2023–26 re-estimates).
- **Convergent validity:** correlate interaction-based issue axis vs text-based said score (RQ2).
- **Graph prior** for the HB aggregator (§7.1.5).
- **Divergence analysis:** communities where interaction and text disagree (debate subs, hate-watching subs, brigade targets).

Privacy: author hashes are used only to count overlaps; no author vectors are saved.

---

## 9. Validation and evaluation

### 9.1 Comment level
Gold test per issue: macro-F1 (3-way direction), 5-way ordinal MAE, Krippendorff α vs gold, relevance P/R, ECE. Out-of-community and out-of-time splits. Error analysis by subreddit tier, comment length, sarcasm flag, hostile flag.

### 9.2 Community level (the main evaluation)
- **Audit subreddits (`gold_audit`):** ~10 communities chosen to span predicted stance and size, ~300 human-labeled on-topic comments each (sampled uniformly within the cell) → human estimate of said with CI. Compare every estimator's cell estimate: MAE, rank correlation (Spearman), **CI coverage** (target 90% intervals cover ≥ 85–95%).
- **Simulation study:** semi-synthetic communities with controlled label shift and known truth (resample gold comments to target prevalences) to measure estimator bias/variance and coverage. Cheap, decisive for the methods paper.
- **External validity:**
  - Seed-subreddit sign test (expected lean recovered).
  - Correlation with Waller & Anderson partisan scores where issue is partisan-aligned (expect high but not 1).
  - PCM flair aggregates (rough).
  - Known-event response (e.g. r/worldnews I/P said shifts after Oct 7 2023; Ukraine aid votes).
- **Stability:** test–retest across random seeds, prompt versions, labelers; month-to-month noise floor.

### 9.3 Blocking checks before any export
relevance recall ≥ 0.9; LLM–human α within 0.1 of human–human; community-gold coverage ≥ 0.8; no individual-level outputs present in export (automated scan); publish floor applied.

### 9.4 Fairness and robustness
Per-issue error parity across (a) dialect (AAE detection on a sample), (b) communities of different predicted stance (does the model under-detect one side?), (c) hostile vs civil. Counterfactual entity-swap tests. Report as a model card.

---

## 10. Website

Direction: **editorial** (newspaper data desk: serif display type, tight grid, one strong accent per issue). Not a SaaS dashboard.

### 10.1 Pages
- `/` intro + search + "most polarized this month".
- `/r/{subreddit}` profile: one row per issue: salience bar, said (dot + CI), endorsed (dot + CI), gap callout, sparkline over time, "not enough data" states.
- `/issue/{issue}` leaderboard / beeswarm of communities on the issue axis, size by activity, filter by salience.
- `/map` 2-D projection of community embeddings colored by a chosen issue's said score.
- `/compare?a=&b=` two subreddits side by side.
- `/methods` everything about data, models, accuracy, limits, and what we don't do (no user lookup).
- `/me` self-analysis.

### 10.2 Self-analysis (`/me`)
User downloads their own Reddit data export (reddit.com/settings/data-request), drops the zip on the page. A Web Worker parses `comments.csv`/`posts.csv` locally; computes (a) which profiled subreddits they participate in, weighted by activity, and shows their "community mix" on each issue (weighted average of the communities' said scores); optionally (b) runs a quantized ONNX student (int8 DeBERTa-small, ~70MB, onnxruntime-web/WebGPU) on their own comments to show their own text-based profile. Nothing leaves the browser (enforced: no network calls after load, CSP `connect-src 'self'`, documented). No accounts, no storage.

### 10.3 Stack
Next.js static export, TypeScript, D3/Observable Plot for charts, onnxruntime-web, Cloudflare Pages or Vercel (free tier). Data bundle precomputed; no server.

---

## 11. Engineering standards
- `uv`, `ruff`, `pyright --strict` on `src/`, `pytest` with ≥ 80% coverage on `aggregate/` and `ingest/`.
- Config via `pydantic-settings` + YAML; every artifact stamped with config hash + git SHA + prompt version.
- Reproducibility: `make reproduce-small` runs the whole pipeline on a 2-subreddit, 1-month fixture in < 10 min on CPU (CI).
- GitHub Actions: lint, types, tests, fixture pipeline, privacy scan (no `author` column, no usernames in exports).
- Secrets only in `.env` (`ANTHROPIC_API_KEY`, `SIP_AUTHOR_SALT`, optional `OPENAI_API_KEY`, `WANDB_API_KEY`).

---

## 12. Budget (estimates, to be confirmed by `--estimate` runs)

Personal project: no university resources. Budget rules in [BUDGET.md](BUDGET.md).

| Item | Estimate | Paid by |
|---|---|---|
| LLM labels, PoC (50k terra + 50k luna + 5k sol) | ≈ $30–110 | OpenAI credits |
| LLM labels, MVP (300k terra + 2M luna + 20k sol + prompt variants) | ≈ $310–1,060 | API credits |
| GPU: training (≈20 runs) + bulk inference | home PC (RTX 2080 8 GB, CUDA fp16): main trainer + bulk inference; M4 MacBook Pro 24 GB: dev + small runs; cloud GPU on AWS credits only if needed | $0 |
| Storage | per-subreddit, month-by-month downloads, filtered Parquet on the home PC's data drive | $0 unless more disk is needed |
| Hosting | free tier | $0 |
| Human labeling | PoC ~14 h total; MVP ~50–60 h total (Ethan + a friend, unpaid) | time |

**Cash: $0 out of pocket.**

### 12.1 Compute notes
- Home PC: Turing GPU, so fp16 (no bf16). DeBERTa-v3-base fits at batch ~8–16, max_len 256; use gradient accumulation and gradient checkpointing; watch for fp16 overflow in DeBERTa (fall back to fp32 for the attention if loss goes NaN). ModernBERT-base is the faster alternative (SDPA attention; no flash-attn on Turing). 16 GB system RAM: stream Parquet in batches with polars/pyarrow, never load a full month into memory.
- Mac: PyTorch MPS for small runs and debugging; same code path with `device` auto-detect.
- The large-model student (option D) is out of scope on this hardware except as a tiny LoRA experiment.

---

## 13. Ethics, legal, IRB
See RESEARCH_PLAN §8 and research/03. Summary: public data, community-level outputs only, author hashing, publish floor, no raw text redistribution (aggregates open; comment-level gold labels only under a data-use agreement, since IDs re-link to authors), opt-in browser-only self-analysis, IRB determination from UMich HRPP before collecting human annotations or publishing, and a takedown/opt-out route for moderators of small communities.
