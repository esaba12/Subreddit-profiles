# SPEC (v1, reconstructed from the planning chat)

Superseded by the v2 spec once committed; kept for history in git.

## Data
Arctic Shift / Academic Torrents monthly comment and submission dumps (zst NDJSON). Top 2–5k subreddits by 2023–26 comment volume.

## Storage & schema
Parquet partitioned by month; DuckDB views. Tables: `comments(id, link_id, parent_id, subreddit, author_hash, created_utc, score, body)`, `submissions`, `labels_llm`, `labels_gold`, `preds`, `scores`.

## Pipeline (11 steps)
1. Ingest dumps → Parquet, hash authors.
2. Select subreddits (volume threshold).
3. Issue pre-filter (keywords + embedding similarity).
4. Sample for labeling (stratified).
5. LLM labeling (batch API, prompt v1).
6. Hand-label gold set; measure LLM agreement.
7. Train DeBERTa per-issue (or multi-task) on LLM labels.
8. Inference on all filtered comments.
9. Aggregate to subreddit × issue × month: said (comment mean) and endorsed (score-weighted).
10. Validate against seed subreddits, Waller & Anderson, gold.
11. Export to web.

## Scoring
Per cell: share of on-topic comments, mean stance, said vs endorsed, uncertainty; suppressed below 50 authors.

## Web
Map/list of subreddits, per-subreddit profile page, per-issue leaderboard, method page, opt-in self-analysis.
