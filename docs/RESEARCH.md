# Feasibility report (Dec 2026)

Original deep-research report from the planning chat, updated for the pivot from a two-axis political compass to **per-issue profiles**. The deeper, cited literature reviews live in [docs/research/](research/); the experiment plan is [RESEARCH_PLAN.md](RESEARCH_PLAN.md).

## Bottom line
- **Scoring whole subreddits by issue is very buildable**, with a real ML core.
- **"Look up any user" is not.** Reddit's and X's developer terms both ban inferring an individual's political beliefs; EU law (CJEU, *Meta v Bundeskartellamt*, 2023) treats inferred political opinion as special-category data even when the inference is wrong; Masstagger, which tagged Reddit users by the subreddits they posted in, was pulled from the Chrome Web Store in 2021 and shut down in 2023; in March 2026 Reddit stopped bots from auto-banning users for posting elsewhere ("guilt by association").
- The workable profile feature is **opt-in self-analysis**: you upload your own Reddit data export and see where you sit among your subreddits, computed in your browser, nothing stored.

## Data access (verify: docs/research/04-data-access.md)
- Confirmed from Reddit's own r/redditdev post (2026-09-30): no new public API access from **Oct 31, 2026**; removals start **Jan 12, 2027**; all remaining public access ends **March 2027**. Research route: Reddit for Researchers (BigQuery, needs affiliation + ethics letter + sponsor).
- Build on **Arctic Shift** monthly dumps (through 2026-10; comments ~90–95% complete from 2026-10). Watchful1's Academic Torrents files, including per-subreddit top-40k, were taken down at Reddit's request in July 2026. Neither source is licensed by Reddit.
- **Download what's needed in December** (schedule: [DATA_DEADLINE.md](DATA_DEADLINE.md)): Arctic Shift's future after March 2027 is uncertain. Details: [research/04-data-access.md](research/04-data-access.md).
- X: pay-per-use API at about $0.005 per post read, no academic tier. **Bluesky** is the cheap stand-in for phase 2.

## Prior work
- **Waller & Anderson (Nature, 2021)**, *Quantifying social organization and political polarization in online platforms*: community embeddings of ~10,000 subreddits from co-commenting, scored on a left/right axis defined by seed pairs; agrees with hand labels at r = 0.92; code and data released; data ends 2018. New axes can be defined with your own seed pairs.
- A **2025 Reddit Israel/Palestine stance dataset** (~10k comments: Pro-Israel / Pro-Palestine / Neutral); best published ≈ 73% macro-F1; neutral hardest.
- A **Nov 2026 study** labeled Israel–Gaza Reddit comments with GPT-4o-mini (87% accuracy vs humans), distilled to a small classifier (F1 0.79), across 2.7M comments for under $0.25 per 1,000 comments.
- **r/PoliticalCompassMemes flairs**: ~258k users self-report a compass quadrant; unvalidated, use only as rough/weak labels.
- **LLM caveats:** LLM compass placement shifts a lot with question rewording; party-name mentions shift LLM stance labels ~2× more than humans' (arXiv 2408.15895). Use LLMs for specific issue stances, validated against hand labels.
- No maintained public tool shows current subreddit leanings across several axes: the gap is real.

## Why issues, not a compass
No one has shown a two-axis compass holds up for subreddits. Stance on a specific issue is a well-studied task. Each issue is its own classification problem; issues a subreddit rarely discusses show "not enough data". A "personality type" layer can come later, by clustering issue profiles, so types come from the data rather than being imposed. Testing whether a low-dimensional structure exists at all is itself a research question (RQ5 in RESEARCH_PLAN.md).

## Recommended approach (summary)
1. Week 1: publish Waller & Anderson's 2018 scores as a baseline map.
2. Download 2023–2026 comments for the top 2–5k subreddits.
3. LLM-label 100k–300k comments on 5 issues (~$10–150); validate on ~2k hand labels.
4. Distil into a DeBERTa-v3 classifier; run on all comments.
5. Aggregate to subreddit × issue × month scores with uncertainty; two numbers per issue: **said** (comment-weighted) and **endorsed** (vote-weighted).
6. Rebuild community embeddings on 2023–26 data; compare text-based and interaction-based measures.
7. Website + opt-in self-analysis. Hosting < $25/month.

## December to-dos
- Download the dumps.
- Email a UMich professor about an **IRB determination** (likely "not human subjects research" or exempt for public aggregate data; the opt-in self-analysis and any user-level analysis must be described).
