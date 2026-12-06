# Research plan

What makes this more than an app: a measurement problem with a real ML core. **How do you estimate what thousands of communities think about specific issues, from noisy machine labels, with error bars you can trust?** This doc lists the research questions, the claimed contributions, the experiments that test them, baselines, ablations, budget, ethics and target venues. The build spec is [SPEC.md](SPEC.md); the literature behind every claim is in [research/](research/) (cited below as R1–R4).

> Status: proposal (Dec 2026). Novelty claims are provisional until the "prior-work checks" in §7 are done.

---

## 1. One-paragraph pitch

LLMs can label political stance about as well as crowd workers, and those labels can be distilled into small models that run over millions of comments. But almost every paper stops at **comment-level F1**, while what people actually want is a **community-level number** ("how pro-Ukraine is r/worldnews this month?"). Turning per-comment predictions into community estimates is biased whenever classifier error differs between communities, which is exactly what happens in politics: sarcasm, in-group slang and party cues change how labelers err from one community to the next. Egami et al. (NeurIPS 2023) show downstream estimates are biased even at 80–90% label accuracy (R2, R3). We build a **three-tier estimator (human → LLM → distilled student) with valid confidence intervals for thousands of community × issue × month cells**, show where naive aggregation fails, and use the resulting panel to answer two substantive questions: does *who is in* a community (Waller & Anderson's interaction embeddings) predict *what it says* issue by issue, and how do communities' said vs upvoted stances diverge?

---

## 2. Research questions

| ID | Question | Type | Priority |
|---|---|---|---|
| **RQ1** | How biased is classify-and-count community stance under between-community label shift, and how much do quantification (ACC/PACC/SLD), PPI/PPI++, DSL, and our **cascaded multi-group PPI** reduce error and restore CI coverage? How many human labels per stratum are needed for a target CI width? | ML / statistics | ★ flagship |
| **RQ2** | **Behavior vs text, issue by issue.** How well does a subreddit's position in co-commenting space (Waller & Anderson partisan axis and our issue axes) predict its text-measured stance on each issue? Which communities and issues are off-axis? | CSS | ★ flagship |
| **RQ3** | **Community-dependent annotator error.** Does LLM labeling error vary systematically with a community's lean and dialect (party-cue bias, entity bias)? Does it survive distillation into the student? Does stratified rectification / multicalibration remove it where inverse-confusion correction doesn't? | ML / fairness | high |
| **RQ4** | **Label efficiency.** Error per dollar of community estimates as a function of LLM-label count, human-label count, label-routing strategy (random vs confidence-driven vs active vs multi-LLM disagreement), soft vs hard targets, and student size. | ML | high |
| **RQ5** | **Dimensionality.** What is the effective dimensionality of the subreddit × issue stance matrix? Does a 2-axis compass fit, or do issues decouple (esp. Israel/Palestine, Ukraine)? | CSS | medium (cheap once RQ1 data exist) |
| **RQ6** | **Said vs endorsed.** Is there a measurable, within-thread, lag-harmonised gap between the stance communities write and the stance they upvote (vote–text divergence, VTD)? Does it respond to cross-community mobilization events, separating brigading from lurker effects and herding? | CSS / causal | medium |
| **RQ7** | **Shocks and composition.** After Oct 7 2023, how much of each community's Israel/Palestine shift is within-incumbent change vs entry/exit vs volume? (Aggregate-only decomposition.) | causal | stretch |
| **RQ8** | **Natural experiment.** Did Reddit's March 2026 removal of "guilt-by-association" ban bots change measured lean or dispersion in communities that used them (synthetic DiD)? | causal | stretch, needs feasibility check |

---

## 3. Claimed contributions (provisional)

**C1 — Cascaded multi-group prediction-powered inference for community stance (RQ1, RQ3).**
- Tier 1, humans: a stratified gold set with known inclusion probabilities rectifies the **LLM** within community clusters.
- Tier 2, LLM: cheap, plentiful labels rectify the **student** within each subreddit.
- Tier 3, student: covers every comment.
- Sparse cells: shrink with prediction-powered smoothing / multi-task PPI or a hierarchical model with a community-graph prior.
- Deliverables: estimator, variance decomposition across tiers, a **testable transport assumption** (LLM–human error is stable within a cluster), and **empirical CI coverage on fully-labeled audit subreddits**. Prior work covers pieces (AM-PPI, multi-task PPI, PP-smoothing; R2 §3, §6) but we found nothing that combines all three with a distilled student; re-check before claiming.

**C2 — SubStance-5 benchmark (all RQs).** First double-coded, multi-issue Reddit stance gold set (5 issues, ~3–4k comments) **plus fully-labeled audit subreddits** for community-level evaluation, plus multi-LLM labels and bias probes. Existing Reddit stance sets are single-issue (R1 §1.4). Released under a data-use agreement (labels keyed to comment IDs re-link to authors through the public dumps, so no open release); aggregates open; no text redistribution.

**C3 — Behavior–text crosswalk and dimensionality (RQ2, RQ5).** First issue-by-issue comparison of interaction-based community ideology against text-measured stance at thousands-of-communities scale, and a direct test of whether a compass fits communities (R1 §5 gap 1).

**C4 — Vote–text divergence as a validated construct (RQ6).** Within-thread endorsement premium at fixed retrieval lag, validated against mobilization events and dual-snapshot vote accrual (R3 §5.1–5.2). We found no paper using Arctic Shift's ~36h re-fetch for this.

**C5 — The public artifact.** A maintained, multi-issue community stance map with error bars and a privacy-by-design self-analysis, built around CJEU C-252/21 constraints (R3 §6).

Paper plan:
- **Paper A (ML/methods + dataset):** C1 + C2 + RQ3/RQ4. Venues: ACL/EMNLP via ARR, NAACL, or NeurIPS Datasets & Benchmarks; ICWSM as the CSS-flavoured alternative.
- **Paper B (CSS):** C3 + C4 (+ RQ7). Venues: ICWSM, CSCW, or PNAS Nexus / EPJ Data Science.
- Workshop first if timing needs it (e.g. NLP+CSS, WOAH for the fairness piece).
Check deadlines before committing (QUESTIONS Q2).

---

## 4. Methods

### 4.1 Estimands
For subreddit *s*, issue *k*, month *t*:
- Salience r_{skt} = P(on-topic for k).
- Net stance θ_{skt} = P(pro-pos | on-topic) − P(pro-neg | on-topic); also mean ordinal stance on −2..+2.
- Both comment-weighted and **author-balanced** (each hashed author weight 1, computed in memory).
- Endorsement premium β_{skt} (§4.6).
θ is a ratio, so CIs use PPI++ M-estimation with the delta method (R2 §5).

### 4.2 Labeling (teacher)
- Frozen, versioned prompt developed **only** on ~500 dev gold comments; inferential gold drawn after freezing (avoids the prompt-selection leakage in Oded 2026, R2 §4).
- ≥2 model families (e.g. Claude Haiku 5.5 + an open-weights model) on all LLM-labeled items; a stronger model on a 10k subset. Dawid–Skene / Snorkel label model → soft labels. Disagreement = uncertainty signal.
- Counterfactual bias probes: party-name insertion, subreddit-name insertion, symmetric entity swaps (Israel↔Palestine, Russia↔Ukraine), negation and quoting templates ("IssueCheck", R3 §5.3).

### 4.3 Student models
See SPEC §6. Main comparison: multi-task DeBERTa-v3 (relevance + ordinal heads per issue) vs NLI-style target-conditioned cross-encoder (input = issue hypothesis + parent + comment; R1 §4) vs per-issue baseline. Soft-label distillation, temperature scaling, then **multicalibration over community-cluster features** (R2 §5 step 3).

### 4.4 Aggregation estimators compared
CC, PCC, ACC, PACC, SLD/EMQ (QuaPy), Oded-style inverse-confusion correction, classical PPI, PPI++, stratified PPI, DSL, **cascaded multi-group PPI (ours)**, and a **hierarchical Bayesian small-area model** with a graph prior over community embeddings (NumPyro) as a strong Bayesian competitor.

### 4.5 Community embeddings
Reproduce Waller & Anderson on 2023–26 data from hashed co-commenting; use their public 2005–2018 vectors (R1 §2.1) to validate the reproduction on overlapping years. Issue axes from `issues.yaml` seed pairs. Used for RQ2/RQ5, as clusters for rectification, and as the HB graph prior.

### 4.6 Endorsement (RQ6)
Within-thread regression of rank-normalised score on calibrated stance, thread fixed effects, timing, depth, sibling count, retrieval lag; β_{skt} on the stance scale (R3 §5.1). Validation: Kumar-style cross-links as mobilization events (event-time DiD on linked vs unlinked threads), late accrual between the two Arctic Shift snapshots, score-hiding as a herding moderator, synthetic vote-injection recovery (R3 §5.2).

---

## 5. Experiments

### E1 — Estimator bias & coverage (RQ1) ★
- **Semi-synthetic:** resample gold comments into synthetic communities with controlled prevalence and controlled community-specific error (label shift + concept shift). Grid over shift size, gold size n ∈ {100, 250, 500, 1k, 2k}, LLM error ε. Measure bias, RMSE, 90% CI coverage, width.
- **Real:** ~10 **audit subreddits** × ~300 human-labeled on-topic comments per issue present (R2 §5 step 1); compare every estimator's cell estimate to the human estimate. Primary metric: **coverage** and **|error|**; secondary: Spearman across communities.
- Expected: CC/PCC under-cover badly in lopsided communities (minority stance under-detected); PPI-family restores coverage; cascaded PPI gives narrower intervals at equal human cost.

### E2 — Community-dependent annotator error (RQ3)
Regress LLM-vs-human disagreement on community features (embedding position, lean, dialect markers) with the gold set; bias-probe flip rates by issue; repeat for the student. Show which corrections remove the dependence (E1 harness).

### E3 — Label efficiency (RQ4)
Learning curves: LLM labels {10k, 30k, 100k, 300k} × human labels {0, 500, 2k}; routing {random, confidence-driven, BALD, multi-LLM disagreement, community-coverage}; soft vs hard; base vs large. Report **community-level error per dollar** and per human-hour, not only F1.

### E4 — Multiverse robustness
3 prompts × 2–3 labelers × 3 seeds. Naive subreddit scores should swing; rectified ones should agree within CIs (R2 §6 item 5).

### E5 — Behavior vs text (RQ2) and dimensionality (RQ5)
Correlate interaction-axis projections with θ per issue; list off-axis communities; factor analysis / ordinal IRT on the s × k matrix with measurement error propagated (posterior draws from E1's estimator); compare 1-, 2-, k-factor fits by held-out likelihood.

### E6 — Said vs endorsed (RQ6)
Estimate β_{skt}; validate per §4.6; report the share of cells with credible gaps and how they cluster.

### E7 (stretch) — Oct 7 event study (RQ7) and ban-bot natural experiment (RQ8)
Within-subreddit cross-issue DiD (other issues as controls); shift-share decomposition computed in memory; synthetic DiD for RQ8 if bot-using subreddits are identifiable from dumps (R3 §5.4–5.5).

---

## 6. Baselines and ablations

**Comment-level baselines:** keyword lexicon; zero-shot NLI (DeBERTa-MNLI / BART-MNLI); zero-shot LLM (the teacher itself); fine-tuned on public sets (P-Stance; Ali et al. 2025 I/P Reddit set, R1 §1.4); human-only student.

**Community-level baselines:** all estimators in §4.4; Waller & Anderson projection alone; subreddit-name prior (what a "vibes" guess gets).

**Ablations:**
| ID | Ablation |
|---|---|
| A1 | soft vs hard teacher labels |
| A2 | subreddit name in student input (shortcut risk) and in teacher prompt (cue bias) |
| A3 | parent/title context vs comment only |
| A4 | single teacher vs 2-family label model |
| A5 | noise-robust loss (GCE, co-teaching) vs CE |
| A6 | multi-task vs per-issue vs target-conditioned |
| A7 | relevance threshold τ (recall vs precision effect on θ) |
| A8 | training window (out-of-time drift: train ≤2024-06, test 2025+) |
| A9 | author-balanced vs comment-weighted estimands |
| A10 | with vs without multicalibration |

---

## 7. Prior-work checks before claiming novelty
- Read Coscia & Hohmann's Zenodo dataset + any companion paper (user-level, 7 issues, Llama-3, political subs) (R1 §5).
- Read PairScale (NAACL Findings 2025) (R1).
- Re-check 2026 preprints arXiv:2605.08429, 2605.29249, 2609.20758 against C1 (R2 §6).
- Search for any use of Arctic Shift's dual retrieval for vote dynamics (R3 §7).

---

## 8. Ethics, legal, IRB
- **No individual-level outputs**, ever (CLAUDE.md). User-level computations (author-balanced weights, composition decompositions, flair validation) happen in memory; only aggregates persist.
- **GDPR / C-252/21:** inferring political opinion is Art. 9 processing whether or not it's correct (R3 §6). Aggregates with a 50-author floor are the defensible design; any EU-facing user feature is opt-in and local only.
- **IRB (optional while this is a personal project; do it if it becomes a paper):** request a UMich HRPP determination (likely "not regulated" or exempt for public aggregate data), covering: archive data use, human annotators (students labeling distressing content: wellbeing protocol in ANNOTATION_GUIDE), the self-analysis tool (no data collected). Do it **before** gold labeling and before any public release.
- **Data release:** aggregates open. Comment-level gold labels shared on request under a data-use agreement (no re-identification, no individual-level use), because comment IDs re-link to authors through the public dumps. No text, no author hashes. Dataset card with intended-use and misuse statement (no ban lists).
- **Dual use:** don't publish per-subreddit "lean lists" in a format that plugs into ban bots; no API for bulk lookups.
- **Moderator opt-out** for small communities.

---

## 9. Compute and cost

| Item | Estimate | Source |
|---|---|---|
| LLM labels, 300k comments, Claude Haiku 5.5 (list $0.10/$0.50 per MTok), ~700 in / 50 out tokens | ≈ $28 before 50% batch discount | R2 §5 (re-confirm price with `--estimate`) |
| Second model family on same 300k | $0 (open weights on our GPU) to ~$40 | R2 |
| Stronger model on 10k subset + bias probes | ~$20–80 | estimate |
| GPU (training ~20 runs × 2–4 h; inference ~10–20 h; embeddings; open-weights teacher) | 100–150 GPU-h | estimate; Ethan's home PC (RTX 2080), cloud on AWS credits only if needed |
| Human gold: ~3–4k comments + audit subreddits (~3k) at ~30 s each | **~50–60 coder-hours** — the binding cost | R2 §5 |
| Storage | 1–3 TB depending on scope (see R4) | R4 |
| Hosting | $0–25/month | |

**Cash: $0 out of pocket**: LLM labels on API credits, GPU at home (see BUDGET.md). Human time is the real budget.

---

## 10. Risks
| Risk | Mitigation |
|---|---|
| Data access closes (API shutdown, archive takedowns) | Mirror needed months now (R4); per-subreddit files; document provenance |
| Novelty scooped | Prior-work checks (§7); C3/C4 are differentiated even if C1 overlaps |
| Gold labeling too slow | Start with 3 issues; recruit a paid/second annotator; audit subreddits only for 2 issues first |
| LLM–human agreement too low on I/P | Treat as finding (RQ3); 3-way direction instead of 5-way; more human rectification |
| Scores unusable for RQ6 (fuzzing, lag) | Restrict to post-2023-11 data with fixed lag; rank-normalise within thread |
| Misuse of outputs | No user lookup, floors, no bulk API, dataset card |
