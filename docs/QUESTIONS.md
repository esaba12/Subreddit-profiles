# Questions for Ethan

Decisions only you can make. Each has options and a recommendation (**Rec**). Answer inline (edit this file or tell the agent) and the answer gets copied into the "Decided" log at the bottom; CLAUDE.md tells agents to stop when a task depends on an open one.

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

### Q3. ~~Faculty sponsor / advisor?~~ Decided: no (for now)
Ethan wants this to stay a personal project: no sponsor, no university compute. Compute is his home PC (RTX 2080) + M4 MacBook, labeling on API credits (docs/BUDGET.md). Revisit only if it turns into a paper that needs IRB or co-authors.

### Q4. Who is annotator #2?
Gold labeling is ~14 h for the PoC (~7 h each) and includes upsetting content.
- **A. A friend, unpaid.**
- B. Only Ethan + LLMs (no second human).
- C. *(Optional, not planned)* a paid annotator.
- **Rec: A.** B kills the agreement check that makes the human labels trustworthy.

### Q5. Spending cap?
- **A. $0 out of pocket**: OpenAI credits for labels (PoC ≈ $30–110 of credits, MVP ≈ $310–1,060), home PC for GPU.
- B. Allow a small cash budget (e.g. ≤ $150) for a data drive or cloud GPU if needed.
- **Rec: A**, with every credit-spending run still needing your OK (`--approve`). Confirm provider rate limits allow the MVP volume (details in private notes, not in this repo).

### Q6. Scope of the PoC and MVP?
- **PoC:** 6 issues (Israel/Palestine, guns, abortion, immigration, healthcare, capitalism vs socialism) × ~300 subreddits × Jul–Sep 2026.
- **MVP:** all 18 issues × top 2,000 subreddits × monthly from Jan 2023; 6 issues fully human-checked, 12 lighter-checked.
- **Rec: as above.** More issues cost little on the LLM side; human checking is the limit.

### Q7. Which research direction is the flagship?
- **A. Valid community-level estimates (cascaded PPI) + the 5-issue benchmark** (RESEARCH_PLAN C1+C2): most "ML", cleanest evaluation.
- B. Behavior vs text, issue by issue, and "is there a compass?" (C3): most interesting to a general audience, cheapest.
- C. Said vs upvoted / brigading (C4): most novel, riskiest data.
- **Rec: A as Paper A, B as Paper B**; C is a section of B if the vote data holds up.

---

## Later

### Q8. Public launch: when, and under what name/domain?
Options: launch after Paper A is submitted / launch at Phase 6 / keep private until published. **Rec:** launch after submission (avoids anonymity issues with double-blind review), on a neutral name that doesn't sound partisan. Repo visibility: **decided, public.** Everything committed follows docs/PUBLIC_REPO_POLICY.md. If Paper A goes to a double-blind venue, submit with an anonymized mirror (e.g. anonymous.4open.science).

### Q9. Labeling models?
Options: Claude Haiku 5.5 only / Haiku + an open-weights model (Qwen or Llama class, run on our GPU) / add GPT-class as a third family. **Rec:** Haiku 5.5 + one open-weights model on everything, a stronger Claude model on a 10k subset. Open weights make the paper reproducible.

### Q10. Time range.
Options: Jan 2023 → latest / 2020 → latest / 2016 → latest. **Rec:** Jan 2023 → latest for the main panel (covers Oct 7 2023, the 2024 US election, Ukraine aid fights), plus 2016–2018 only for the embedding validation.

### Q11. Self-analysis feature: community mix only, or also a model run on your own comments in-browser?
**Rec:** both, behind a clear explanation; the in-browser model (~70 MB) is lazy-loaded only if the user opts in. Nothing leaves the browser either way.

### Q12. Is the 18-issue list right, and is trans policy in?
Current list in config/issues.yaml (PoC 6 + MVP 12: Ukraine/Russia, China, US role abroad, taxes & spending, labor & unions, housing, climate, AI regulation, policing, drug policy, speech & moderation, trans policy). Trans policy has the highest harm risk (support communities could get mislabeled as "opposed"). **Rec:** keep it but last, with an extra pilot and a rule that support/identity subreddits get no stance score unless stance-bearing comments clear a higher floor.

### Q13. Bluesky or X for phase 2?
**Rec:** Bluesky: open firehose, research-friendly, while X charges per post read. Communities = custom feeds / lists / starter packs (needs its own spec).

### Q14. Data storage location.
Downloads are ~1.9 TB (2023–2026 Arctic Shift), plus ~1–1.4 TB filtered Parquet; ~4 TB working disk is comfortable. Options: external SSD on your Mac / university storage (Turbo/Data Den via a sponsor) / cloud bucket (~$20–60/month). **Rec:** the home PC's data drive; download only the chosen subreddits month by month and keep filtered Parquet, so a new drive is only needed if space runs out. This one is urgent: the data may stop being available after March 2027.

### Q15. Apply to Reddit for Researchers?
Free BigQuery access with hashed IDs, but needs your sponsor, an ethics-board letter and a named subreddit list; no redistribution; 6-month lag. **Rec:** not now: it needs a faculty sponsor, and this is a personal project. Arctic Shift is the source.

---

## Decided
_(none yet)_
