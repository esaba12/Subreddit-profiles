# Questions for Ethan

Decisions only you can make. Each has options and a recommendation (**Rec**). Answer inline (edit this file or text Blobert) and the answer gets copied into the "Decided" log at the bottom; CLAUDE.md tells agents to stop when a task depends on an open one.

Top 7 first (these block Phase 0–2); the rest can wait until the phase that needs them.

---

## Top 7

### Q1. Paper-first or product-first?
- **A. Paper-first:** the website is the demo and dataset viewer; scope, timeline and rigor are set by Paper A (methods + dataset).
- B. Product-first: ship a public site in ~6 weeks; research comes after if it comes.
- C. Both at once, equal weight.
- **Rec: A.** The methods work (valid estimates + gold sets) is what makes the site trustworthy anyway, and it's what reads as "important ML work". The site still ships in Phase 6.

### Q2. Which deadline and venue are we aiming at?
- A. ICWSM (computational social science; several submission rounds a year).
- B. ACL / EMNLP via ACL Rolling Review (NLP; ARR cycles every ~2 months).
- C. NeurIPS Datasets & Benchmarks (typically late spring/summer deadline).
- D. A workshop first (e.g. NLP+CSS), then a main venue.
- **Rec: B for Paper A (aim for an ARR cycle around April–June 2027), ICWSM for Paper B.** Check exact 2027 dates first; Phase 5 needs to finish ~6 weeks before the chosen deadline.

### Q3. Faculty sponsor / advisor?
Needed for IRB, free GPUs (UMich Great Lakes), credibility, and possibly independent-study credit (EECS 499 or similar).
- A. Email UMich School of Information faculty who work on Reddit / political communication / computational social science (e.g. David Jurgens, Ceren Budak).
- B. CSE NLP faculty.
- C. No advisor; go solo.
- **Rec: A, this week.** Send one short email with the RESEARCH_PLAN pitch to 2–3 people; ask about IRB, compute, and independent study. Blobert can draft it (you send it).

### Q4. Who is annotator #2, and is paying for labels OK?
Gold labeling is ~50–60 coder-hours total and includes upsetting content.
- A. A friend, unpaid, ~25 h.
- B. A paid student annotator (~$15–20/h → ~$400–600).
- C. Only you + LLMs (no second human).
- **Rec: B if a sponsor can fund it, else A.** C kills the inter-annotator agreement that reviewers require.

### Q5. Spending cap and compute?
- A. ≤ $150 cash total (LLM labels only; GPUs from Great Lakes).
- B. ≤ $500 (adds cloud GPU fallback + a stronger LLM on a subset).
- C. ≤ $1,000 (adds paid annotation).
- **Rec: B**, with every paid run still needing your OK (`--approve`). LLM labels are cheap (~$28 list for 300k comments on Haiku 5.5); GPUs and humans are the real costs.

### Q6. Scope of the first release?
- A. 5 core issues × top 2,000 subreddits × monthly from Jan 2023.
- B. 5 issues × top 5,000 subreddits.
- C. 3 issues (Israel/Palestine, Ukraine/Russia, guns) × top 2,000 first, add 2 later.
- **Rec: A.** 5,000 mostly adds small cells that fall below the 50-author floor; 3 issues weakens the "multi-issue" contribution. Add 2016–2018 data only for validating the Waller & Anderson reproduction.

### Q7. Which research direction is the flagship?
- **A. Valid community-level estimates (cascaded PPI) + the 5-issue benchmark** (RESEARCH_PLAN C1+C2): most "ML", cleanest evaluation.
- B. Behavior vs text, issue by issue, and "is there a compass?" (C3): most interesting to a general audience, cheapest.
- C. Said vs upvoted / brigading (C4): most novel, riskiest data.
- **Rec: A as Paper A, B as Paper B**; C is a section of B if the vote data holds up.

---

## Later

### Q8. Public launch: when, and under what name/domain?
Options: launch after Paper A is submitted / launch at Phase 6 / keep private until published. **Rec:** launch after submission (avoids anonymity issues with double-blind review), on a neutral name that doesn't sound partisan. Also decide whether the repo stays **public** (it's currently public on GitHub; Blob can't change that, you can in Settings → Danger Zone). **Rec:** make it private until submission, then open it.

### Q9. Labeling models?
Options: Claude Haiku 5.5 only / Haiku + an open-weights model (Qwen or Llama class, run on our GPU) / add GPT-class as a third family. **Rec:** Haiku 5.5 + one open-weights model on everything, a stronger Claude model on a 10k subset. Open weights make the paper reproducible.

### Q10. Time range.
Options: Jan 2023 → latest / 2020 → latest / 2016 → latest. **Rec:** Jan 2023 → latest for the main panel (covers Oct 7 2023, the 2024 US election, Ukraine aid fights), plus 2016–2018 only for the embedding validation.

### Q11. Self-analysis feature: community mix only, or also a model run on your own comments in-browser?
**Rec:** both, behind a clear explanation; the in-browser model (~70 MB) is lazy-loaded only if the user opts in. Nothing leaves the browser either way.

### Q12. Extended issues: which 6 come next, and is trans policy in?
Current list: economy/taxes, US role abroad, climate/energy, trans policy, policing, healthcare. Trans policy has the highest harm risk (support communities could get mislabeled as "opposed"). **Rec:** keep it but last, with an extra pilot and a rule that support/identity subreddits get no stance score unless stance-bearing comments clear a higher floor.

### Q13. Bluesky or X for phase 2?
**Rec:** Bluesky: open firehose, research-friendly, while X charges per post read. Communities = custom feeds / lists / starter packs (needs its own spec).

### Q14. Data storage location.
Downloads are ~1.9 TB (2023–2026 Arctic Shift), plus ~1–1.4 TB filtered Parquet; ~4 TB working disk is comfortable. Options: external SSD on your Mac / university storage (Turbo/Data Den via a sponsor) / cloud bucket (~$20–60/month). **Rec:** a 4 TB external SSD now for preservation (or download to a Blob cloud computer and keep only filtered Parquet), university storage once you have a sponsor. This one is urgent: the data may stop being available after March 2027.

### Q15. Apply to Reddit for Researchers?
Free BigQuery access with hashed IDs, but needs your sponsor, an ethics-board letter and a named subreddit list; no redistribution; 6-month lag. **Rec:** yes, as a legitimacy and backup route once a sponsor is on board; keep Arctic Shift as the primary source.

---

## Decided
_(none yet)_
