# 04 - Data access realities (verified 2026-12-05)

Scope: comments + scores for the top ~5k subreddits, 2023-01 through 2026-12, plus a later Bluesky/X extension.
Everything below was checked against live pages on 2026-12-05 unless marked otherwise. Confidence: **H** = primary source read directly; **M** = reputable secondary or indirect primary evidence; **L** = inferred, or a single weak source.

---

## TL;DR

1. **The Reddit API claim is correct, with more detail.** Reddit's own r/redditdev post (2026-09-30) says new public API access requests stop on **2026-10-31**. Access starts being removed for unregistered apps on **2027-01-12**. All remaining public access ends in **March 2027**, and Reddit gives no exact day. The research exception is **Reddit for Researchers (RFR)**: query-only access in BigQuery, a 5-year window that lags 6 months, hashed user IDs, deleted content removed, 1-year grants, and no redistribution. **(H)**
2. **The plan to use Academic Torrents per-subreddit "top-40k" files no longer works.** Watchful1 took down all his Academic Torrents uploads **at Reddit's request on 2026-07-23/24**, including the per-subreddit files. Those files only ever covered up to 2024-12. **(H)**
3. **Monthly whole-Reddit dumps are still published.** Arctic Shift (u/RaiderBDev) uploads them to Academic Torrents, and the latest is **2026-10**, released 2026-11-14. For 2023 you need the older bundle torrents. One is still listed and another is reachable only by magnet link. **(H)** <!-- public-safety: allow (public archive maintainer) -->
4. **Arctic Shift's future after March 2027 is unknown.** It collects through Reddit's API. The maintainer said on 2026-10-09 (issue #76) he is "Not sure yet what exactly will happen." Since Reddit moved to non-monotonic comment IDs (fully live 2026-10-21), comment completeness is about **90-95%**, down from roughly 100%. **(H)**
5. **Score timing changes across 2023.** From 2023-11 onward, scores are re-fetched about **36 h after posting**. Scores for 2023-01 to 2023-10 were captured at varied times, and the original 2023-07 to 2023-10 release had scores of about 1. You must check the files you actually download (see §3). **(H/M)**
6. **X** has been pay-per-use since 2026-02-06: **$0.005 per post read**, capped at 3M post reads a month, with no academic tier. EU researchers may get free access under DSA Art. 40 once X's accepted action plan takes effect. **Bluesky**'s Jetstream live tail is free with no authentication. Its history replay (Jetstream v2, launched 2026-08-13) needs a free API key and is metered by bytes. **(H/M)**

---

## 1. Reddit Data API status

| Date | Event | Source | Conf. |
|---|---|---|---|
| ~Nov 2025 | Responsible Builder Policy: self-service API access ends and every API use needs explicit approval | Indiana Daily Student 2026-12-02; Reddit Help "Responsible Builder Policy" (updated 2026-10-05) | M |
| 2026-08-05 | redditinc.com post "Modernizing Reddit's Infrastructure and Moderation Tools" announces the move away from legacy systems | https://redditinc.com/news/modernizing-reddits-infrastructure-and-moderation-tools | H |
| 2026-09-30 | r/redditdev post "Moving Data API Apps to the Developer Platform: migration dates and next steps" (a Reddit admin account) | https://www.reddit.com/r/redditdev/ (read via the redlib mirror https://redlib.freedit.in/r/redditdev/, because reddit.com bot-walls) | H |
| **2026-10-31** | "New requests for public API access will no longer be accepted." | same post | H |
| 2026-11-13 | RSS feeds retired | TechCrunch 2026-09-30, Decrypt 2026-10-01 | H |
| 2026-11-30 | Registration for the migration bounty closes ($1M App Migration Program) | r/redditdev post | H |
| **2027-01-12** | "API access starts to close for apps and users that haven't registered or responded to our outreach" | r/redditdev post | H |
| 2027-02-23 | Next progress update | r/redditdev post | H |
| **March 2027** (no day given) | "Public access will close for all remaining apps and users." | r/redditdev post | H |

- **Replacement:** Devvit, the Developer Platform. It runs apps on Reddit and is not a bulk-read API.
- **Research exception: Reddit for Researchers (RFR).** Source: https://support.reddithelp.com/hc/en-us/articles/49381918834964-Reddit-for-Researchers-Program (updated 2026-10-05), with all FAQs expanded. **(H)**
  - **Eligibility:** researchers and PIs at accredited universities, applying from an institutional email. Applications need a proposal **naming specific subreddits**, IRB approval or exemption, and a sponsor's institutional email. Prior publications help. Approval for non-profits and government researchers is occasional.
  - **Access:** query-only, through **BigQuery Analytics Hub**. Queries can be tested on mock data first. All queries and exports are logged. Access is free.
  - **Data:** "historical data over a **5 year period with a six-month delay**", updated monthly. It covers accounts (**hashed user IDs**), subreddits, posts, and comments with post and parent IDs. Each update drops content deleted during the rolling 6-month window.
  - **Excluded:** deleted content, quarantined or private communities, sexually explicit communities, spam, and "**user-related metadata**". Author flair is therefore probably unavailable, which matters for PCM-style labels. Whether a `score` field is included is **not stated (unverified)**.
  - **Rules:** grants last at most 1 year, and longer projects must reapply. No redistribution, and every team member applies separately. Data may be held offline only if strictly required, and must be deleted when the project ends. Deleted data must be purged before publication. Reddit gets a preprint.
  - **Implication:** as of Dec 2026, RFR covers roughly mid-2021 to mid-2026. Late-2026 data would only appear around mid-2027. RFR can serve as a legitimacy and replication channel, but bulk local processing of 5k subreddits likely conflicts with the "offline only if strictly required" rule.
  - **Signal on uptake:** an r/redditdev thread from about 2026-11-16 says a paid data-access request got no reply after a month. Watchful1 (2026-07-24) wrote: "I can't say I've seen much success with that approach." **(M)**
- **Unverified:** the exact March 2027 day, and whether RFR includes scores.

## 2. Arctic Shift (github.com/ArthurHeitmann/arctic_shift)

- **What it offers** (README, read 2026-12-05) **(H)**:
  - Monthly zst dumps on Academic Torrents (`RC_YYYY-MM.zst` comments, `RS_YYYY-MM.zst` submissions)
  - A free API at https://arctic-shift.photon-reddit.com: search, ID lookup, comment trees, aggregations, time series, user and subreddit interactions, flair aggregation
  - A web search UI
  - A **download tool** for one subreddit or user (https://arctic-shift.photon-reddit.com/download-tool). The page says it is for "users or smaller subreddits" and points to the dumps for large pulls.
- **Coverage:** 2005-06 to the present. Data up to 2023-03 comes from Pushshift; from 2023-04 Arctic Shift collects it through Reddit's API. Private and quarantined subreddits are excluded (`file_content_explanations.md`). The latest monthly dump is **2026-10**, released 2026-11-14. The release cadence has been about 10-14 days after month end: 2026-07 on 08-09, 08 on 09-12, 09 on 10-11, 10 on 11-14. So **2026-11 is expected about Dec 10-15**, and 2026-12 about mid-January 2027, before the March shutdown. **(H; the expected dates are inferred, L)**
- **Ingest method:** each item is fetched at creation and again **36 h later** to update score, num_comments, deletions and edits. This applies from 2023-11. **(H)**
  - Since 2026-10 Arctic Shift has used Reddit's "new gql api" (issue #92). The 2026-10 release notes warn of "small differences in the json schema". **(H)**
  - Reddit switched to **non-monotonic comment IDs**, fully live on 2026-10-21 (issue #53). The maintainer expects comments to be "**90%+ complete, ideally 95%**" from then on. **(H)**
- **Rate limits:** dynamic, based on server load and request complexity. HTTP 429 responses carry `X-RateLimit-Reset` and `X-RateLimit-Reset-At` headers. The docs say: "If you want to process massive amounts of data, use the monthly dumps instead." There is no uptime guarantee. **(H)**
  - In my own test, a 100-comment query got a timeout ("Maybe slow down a bit") on the first try and succeeded on retry.
  - A third-party monitor (think-pol.com) reports 92.6% hourly availability over 30 days, and a 422 response at 06:07 UTC on 2026-12-05. **(M)**
- **Continuity:** the maintainer said on 2026-10-09 (issue #76): "Not sure yet what exactly will happen." Watchful1 (2026-07-24) assumed Arctic Shift "probably" received a takedown request too. No such request is public. **Treat every post-March-2027 update as at risk.** **(H for the quotes, L for the outcome)**
- **Terms:** the repo has no license file. The Academic Torrents pages say "No license specified, the work may be protected by copyright". On 2026-11-01 (issue #91) the maintainer wrote: "the data is provided as is. You have the freedom and responsibility to do whatever you want with it. Just adhere to the rate limits." A removal-request form exists. **Legal note:** Reddit's terms do not authorize these dumps, and Reddit has actively asked uploaders to remove them. **(H)**
- **Known data issues:**
  - Issue #88: some `parent_id` values in RC_2023-04 to RC_2024-03 inside the bundle torrent are **numeric base-10** instead of `t1_<base36>`. Normalize them with `int → base36`.
  - Issue #92: `upvote_ratio` falls outside 0-1 in RS_2026-10.
  - Issues #93 and #95: a UTF-8 chunk-boundary bug in the helper scripts.
  - Issue #94: SHA-256 values for 2025-09 appear swapped.

## 3. Academic Torrents Reddit dumps (Watchful1 / Pushshift-derived)

- **Takedown** **(H)**:
  - Post by u/Watchful1 in r/pushshift, 2026-07-24: "Upon reddit's request, I am taking down my academic torrents pages". He confirmed that day that "they are already gone". Read via https://redlib.freedit.in/r/pushshift/comments/1v50ved/. <!-- public-safety: allow (public archive maintainer) -->
  - SciOp records the date as 2026-07-23 (https://sciop.net/datasets/reddit).
  - Arctic Shift issue #81 (2026-10-14): "That torrent was created by Watchful1. They have taken down all their torrents."
- **What was there.** From a Wayback snapshot of 2025-10-18 of https://academictorrents.com/userdetails.php?id=9863 **(H)**:
  - **"Subreddit comments/submissions 2005-06 to 2024-12"** (the per-subreddit top-40k files): 79,925 files, **3.28 TB**, uploaded 2025-02-16. Before it came "2005-06 to 2023-12" (2.64 TB) and "2005-06 to 2022-12" (1.66 TB).
  - So the per-subreddit files **never covered 2025 or 2026**. Whether a newer version appeared between Oct 2025 and Jul 2026 is **unverified**.
  - Its infohash `56aa49f9…` (the 2023-12 version linked from Arctic Shift) now returns "No torrent exists". Watchful1's README torrent link (`30dee5f0…`) is also dead.
- **What is still listed on Academic Torrents (checked 2026-12-05)** **(H)**:
  - Monthly RaiderBDev torrents from **2024-04 to 2026-10**, each page live. Links are in https://github.com/ArthurHeitmann/arctic_shift/blob/master/download_links.md.
  - The bundle "Reddit comments/submissions 2005-06 to 2024-12" (`ba051999301b109eab37d16f027b3f49ade2de13`, 3.12 TB, 464 files) is still listed.
    - It credits "stuck_in_the_matrix, Watchful1, RaiderBDev".
    - The page metadata shows `datePublished 2026-08-14`, which suggests it was re-listed. Academic Torrents marks the page as "a cached version".
    - **Seeder health is unverified.**
    - This is the practical source for **2023-01 to 2024-03**. Torrent clients can download selected files only.
  - The bundle "2005-06 to 2025-12" (`3d426c47…`, about 3.80 TB) has been deleted from Academic Torrents. Arctic Shift still publishes its **magnet link**, so it may still be reachable through DHT and peers. **Unverified.**
- **Format** **(H)**:
  - zstandard-compressed NDJSON, one object per line, sorted by `created_utc` then `id`.
  - Decompress with a long window: `zstd -d --long=31`, or `max_window_size=2**31` in Python.
  - From 2023-04: `body_html` is removed, `retrieved_on` is added, and keys are sorted.
- **Key comment fields** (from `schemas/RC/2026.ts`) **(H)**:
  - Core: `id`, `name`, `link_id`, `parent_id`, `subreddit`, `subreddit_id`, `subreddit_type`, `author`, `author_fullname`, `author_flair_text`, `author_flair_css_class`, `author_flair_richtext`, `body`, `created_utc`, `edited`, `score`, `ups`, `downs`, `controversiality`, `score_hidden`, `collapsed_reason_code`, `distinguished`, `stickied`, `is_submitter`, `permalink`, `retrieved_on`, `depth` (optional), `link_title` (optional).
  - `_meta` (2023-11+): `retrieved_2nd_on`, `was_deleted_later`, `was_initially_deleted`, `removal_type`, `is_edited`.
  - Watchful1's script commits (2026-12-01) note new `author_created_utc` / `author_created_delta` fields and `depth` from 2026-09-30.
- **How score is captured.** `score` is the API's net (fuzzed) score at the moment of retrieval. Per-month evidence comes from Arctic Shift's own published schema statistics (`schemas/RC/2023/*.json`, generated 2024-01-20 for the *original* releases):

  | Months | Mean ingest lag (`retrieved_on - created_utc`) | Mean comment score | Second fetch? |
  |---|---|---|---|
  | 2023-01 to 2023-03 (Pushshift) | 20-26 days | ~7.7 | no |
  | 2023-04 to 2023-06 | 71-107 days (backfill) | ~7.0-7.6 | no |
  | 2023-07 | 3.4 days | 2.75 | no |
  | **2023-08 to 2023-10** | **~0 (seconds)** | **~1.01 (max 463 in Oct)** | **not in the original release** |
  | 2023-11 onward | ~0, then a second fetch at +36 h | ~6.7 | yes (`_meta.retrieved_2nd_on`) |

  - **Caveat:** the current Arctic Shift API returns 2023-09 r/politics comments with `_meta.retrieved_2nd_on` ≈ 2023-12-14, mean score 5.9 and max 118 (my live query on 2026-12-05). Download links also say zst files "up to 2024-03 are reformatted and updated with additional data sources". So the **bundle torrents probably carry rescored 2023-07 to 2023-10 data, but this is unverified.** Check the score distribution and `_meta` for those months in the files you actually download. **(H for the schema stats and API sample; M for the conclusion)**
  - For the model, score is **"score at about 36 h"** for 2023-11 onward, and a heterogeneous snapshot for 2023-01 to 2023-10. Use within-month or within-subreddit normalization, and flag the ingest lag as a covariate.
- **Sizes of RC (comments) files, from Academic Torrents pages** **(H)**:

  | Year | RC compressed | Comments (approx.) |
  |---|---|---|
  | 2023 (12 mo) | 348 GB | ~2.9 B (225 M in 2023-06) |
  | 2024 (12 mo) | 405 GB | ~3.4 B (269 M in 2024-06) |
  | 2025 (12 mo) | 455 GB | ~3.9 B (321 M in 2025-06) |
  | 2026 Jan-Oct | 494 GB | ~3.5 B (353 M in 2026-01, 324 M in 2026-10) |
  | 2026 Nov-Dec (expected) | ~110-120 GB | ~0.65 B |
  | **Total 2023-2026** | **~1.82 TB** | **~14 B** |

  - Monthly comment counts come from the `// n/N` annotations in `schemas/RC/*/*.ts`.
  - RS (submissions) for 2025 totals 215 GB, and 2026 Jan-Oct totals 216 GB. 2023-2024 RS is probably about 300-350 GB, but that is unverified.
  - From 2026-07 the bytes per comment rise about 50%, from ~120 B to ~180 B compressed, because of the GraphQL schema change.

## 4. Pushshift status

- Pushshift is **moderator-only**. Access goes through r/pushshiftrequest, needs Reddit's approval, and is limited to "moderation use cases only". It uses Reddit OAuth with tokens that last 24 h. The service is run by NCRI.
  - Sources: https://api.pushshift.io/guide, https://api.pushshift.io/signup, and https://mods.reddithelp.com/hc/en-us/articles/16678106585741-Pushshift-Access-Request. **(H)**
- There is no researcher access and no public files (files.pushshift.io is gone). ChatterAPI found it live for approved mods on 2026-10-14. **(M)**
- How Pushshift fares after March 2027 is **unknown**.
- PullPush (a Pushshift-style mirror) rejects scripted requests with HTTP 429 ("does not provide free scraping resources for agents"). Its data reportedly stops in May 2025. **(M)**

## 5. X and Bluesky

**X API** **(H unless noted)**
- Pricing is pay-per-use with prepaid credits and no subscriptions. Source: https://docs.x.com/x-api/getting-started/pricing (repo `xdevplatform/docs`, last edited 2026-12-02).
- **Posts: Read costs $0.005 per post returned.** User: Read costs $0.010 and Like: Read $0.001. Counts: All costs $0.010 per request.
- Pay-per-use plans are **capped at 3M post reads per billing month**; beyond that you need Enterprise. Reads are deduplicated within a 24 h UTC window.
- Cost examples: 1M posts = $5,000, and the 3M monthly cap = $15,000.
- Pay-per-use launched on 2026-02-06 per X's changelog, as cited by social-api.ai and hyperresearch.ai. **(M)**
- **Academic access:** there is no academic or free research tier. An X developer-relations engineer said so in Sep 2026, as quoted by sorsa.io. **(M)**
  - The EU route is DSA Art. 40(12). The Commission accepted X's action plan on **2026-07-16**. X committed to free access for eligible researchers, faster screening, and terms that no longer ban scraping by eligible researchers. X has about 6 months to implement it, so roughly mid-January 2027, followed by an external audit.
  - Sources: https://digital-strategy.ec.europa.eu/en/news/commission-accepts-xs-action-plan-comply-digital-services-act and TechPolicy.Press 2026-07-29.
  - Eligibility requires studying EU systemic risks, so a US-focused project may not qualify.

**Bluesky** **(H)**
- The **Jetstream live tail** (JSON over WebSocket) needs **no authentication and is not metered**. It filters up to 100 collections and 10k DIDs, and reconnect lookback is 36 h. Source: https://bsky.network/docs/jetstream/.
- The raw relay firehose (`com.atproto.sync.subscribeRepos`, CBOR) also needs no authentication.
- **Jetstream v2** launched **2026-08-13** with **Network Replay** and snapshots: "a compressed archive of the whole network". Source: https://atproto.com/blog/introducing-bluesky-protocol-services.
  - Replay and snapshot HTTP calls need an **API key** and are **metered in bytes**. Over quota you get a 429 with Retry-After, and downloads can resume with HTTP Range. Source: https://bsky.network/docs/jetstream-replay.
  - **How far back the archive goes is not stated (unverified).**
  - Jetstream is open source and self-hostable.
- **Terms:** the Developer Guidelines (https://bsky.network/docs/developer-guidelines/) require that services **honor user deletion requests**, keep public contact information, and use reasonable security. There is no separate academic program.
- Bluesky has no "score". The nearest equivalent is counting like and repost records, or reading AppView post counts.

## 6. Waller & Anderson (2021) community embeddings

- Paper: Waller & Anderson, *Nature* 600:264-268 (2021), https://doi.org/10.1038/s41586-021-04167-x **(H)**
- Data and code: **https://github.com/CSSLab/social-dimensions** (last push 2022-02-28; **no license file**) **(H)**
  - `data/embedding-vectors.tsv`: **150-dimensional** vectors for **10,000 communities** (18.5 MB)
  - `data/embedding-metadata.tsv`: community name, description, and over18 flag
  - `data/scores.csv`: per-community scores on age, gender, partisan, and the other dimensions, plus their "neutral" variants (2.9 MB)
  - `data/social_dimensions.yaml`: the seed pairs for each dimension
  - `figure_data/`, and `full_code/` (PySpark plus notebooks) to rebuild the embedding from Pushshift comments
- **Years:** built from "5.1 billion comments … over 14 years" of Pushshift data. Colacrai et al. (2024) describe it as "the 10k most popular subreddits from 2004-2018". **End year 2018: M.** It is a single static embedding, so **subreddits created after 2018 are missing**. Colacrai found only 57-68% overlap with users of PC and PCM in 2020-22.
- For 2023-2026 you will need to re-run `full_code` on the new dumps, using co-commenter counts per subreddit.

## 7. r/PoliticalCompassMemes flair dataset (258k users)

- **Found** **(H)**: Colacrai, Cinus, De Francisci Morales & Starnini, "Navigating Multidimensional Ideologies with Reddit's Political Compass: Economic Conflict and Social Affinity", **WWW '24**, https://doi.org/10.1145/3589334.3645606. arXiv: https://arxiv.org/abs/2401.13656 (CC BY 4.0).
  - Quote: "In /r/PCM, these numbers are **258 428** [users with a single ideology] and 30 658 [multiple]". For /r/PC the figures are 22,503 and 2,544. Period: 2020-2022, with about 22.65 M PCM comments.
- **Data:** GitHub release "Reddit Political Compass Dataset" (2024-02-16), https://github.com/arnestc/political-compass/releases. The file `data.zip` is 61.5 MB.
  - Contents: `comments_anonymized_{PC,PCM}.csv` and `submissions_anonymized_{PC,PCM}.csv`, with anonymized author, flair and timestamp for 2012-2022, plus `blacklist_anonymized.joblib` listing bots.
  - The repo is MIT-licensed. **No separate data license.** The README's Zenodo badge is a *sandbox* DOI (10.5072/…), which is not persistent.
- **Caveat: usernames are replaced with anonymized numbers.** You **cannot join** this dataset to 2023-2026 comment histories. To get user-level labels, rebuild them from `author_flair_text` and `author_flair_css_class` in r/PoliticalCompassMemes comments in the dumps. Those fields are present in Arctic Shift data, and about 15-17% of all comments carry a flair. Use the paper's flair-to-axis mapping.

## 8. Israel/Palestine stance dataset (~10k Reddit comments)

- **Found** **(H)**: Ali, Abrar, Hossain & Mridha, "Social media polarization during conflict: insights from an ideological stance dataset on Reddit comments".
  - Published in *Social Network Analysis and Mining* (Springer, open access), **2026-05-09**: https://link.springer.com/article/10.1007/s13278-026-01604-5. The article text is CC BY-NC-ND 4.0.
  - arXiv: https://arxiv.org/abs/2502.00414 (v1 2025-02-01, v2 2026-04-15, CC BY-NC-SA 4.0).
- **Contents:** **9,969 comments** labeled Pro-Israel, Pro-Palestine or Neutral, with Fleiss' κ = 0.93. They come from 5,589 users across 12 subreddits, mostly r/IsraelPalestine, r/worldnews and r/Palestine.
  - The sample was keyword-filtered from Kaggle "Daily Public Opinion on Israel-Palestine War" (asaniczka).
  - Collection window: the abstract says Oct 2023 to Aug 2024, the body says Sep 2023 to Sep 2024.
- **Data:** https://github.com/jami78/Conflict-Bias-Eval. Files: `data/train_data.csv`, `val_data.csv`, `test_data.csv`, `complete_data_wo_stance_label.csv`, `external_to_filtered_set.csv`.
- **License:** the **GitHub repo has no license** (the API reports `license: null`), so default copyright applies. The upstream Kaggle dataset is **ODC-By** (read on the Kaggle page, 2026-12-05). The underlying content is Reddit's and users', with the same terms caveat as the dumps. **Treat the labels as usable for non-commercial research with citation, and ask the authors before redistributing.** **(H for the facts; the usage advice is a judgment call)**
- Related: Oded (2026), arXiv 2611.18594. It has a DistilBERT+SVM stance classifier applied to about 2.7 M Reddit comments from 2023-2025 (license: arXiv non-exclusive). Data release **not checked**.

---

## 9. Disk and compute estimate: 2023-2026 comments, top ~5k subreddits

Assumptions:
- Inputs are monthly RC dumps, about **1.82 TB compressed and ~14 B comments** (§3).
- The top 5k subreddits hold roughly **75-85%** of comments. This is **not verified**: compute it in the first pass with per-subreddit counts.
- Output is Parquet with zstd.

| Item | Estimate |
|---|---|
| Raw RC download, 2023-01 to 2026-12 | ~1.7 TB comments only; ~2.5 TB with submissions (RS, for post titles and context) |
| Decompressed JSON volume, streamed only and never written | ~15-17 TB |
| Filtered output, all fields useful for modeling (id, link_id, parent_id, subreddit, author, created_utc, score, controversiality, `_meta` flags, body) | ~10.5-12 B rows × ~90-120 B/row ≈ **1.0-1.4 TB Parquet** |
| Filtered output, metadata only (no body) | ~0.3-0.4 TB |
| Working disk | **4 TB NVMe** is comfortable. 2.5 TB is the minimum if you stream: download one month, filter it, delete it |
| CPU, single pass | Dominated by zstd decompression plus JSON parsing. About **40-100 core-hours** with Python+orjson. Each monthly file is one stream, so run one process per file, about 46-48 files in parallel. **~3-8 h wall time on 16-32 cores**; a Rust or simdjson pipeline would be ~3x faster |
| RAM | ~2-4 GB per worker (2 GB zstd window plus buffers) |
| Download time | ~1.7 TB (comments only) takes ~10 h at 50 MB/s and ~2 days at 10 MB/s; ~2.5 TB with submissions takes proportionally longer. The older bundle torrents may be poorly seeded |
| GPU, for later embedding or classification | 11 B comments is too many to encode in full. Sample, or aggregate per user and subreddit first |

The first step should be a pilot: time one month, such as RC_2025-06 at 38 GB and 321 M comments, on the target machine, then scale the estimates from there.

---

## What to do in December (checklist)

> Per CLAUDE.md, every download over 50 GB is a 🛑: Ethan must approve the plan and its size (~1.7 TB RC; ~2.5 TB with RS) before anything starts. Usernames must be HMAC-hashed at ingest. Rebuilt flair labels are user-level data, so keep them inside the pipeline only and never export them (privacy rules 1, 2 and 6).

- [ ] 🛑 **Get Ethan's approval, then download soon, before more sources disappear:**
  - Monthly torrents 2024-04 to 2026-10, from the Arctic Shift `download_links.md`
  - From the `ba051999…` 2005-06–2024-12 bundle, **select only** `comments/RC_2023-01` to `RC_2024-03`, plus RS if needed
  - Keep the `3d426c47…` magnet as a fallback
  - Verify SHA-256 against the release notes. The 2025-09 hashes may be swapped (issue #94)
- [ ] **Grab 2026-11** when it is released, expected about **Dec 10-15**. Watch https://github.com/ArthurHeitmann/arctic_shift/releases. 2026-12 is expected about mid-January 2027, and nothing after that is guaranteed.
- [ ] **Mirror the per-subreddit metadata now:**
  - Subreddit lists and rules (`Subreddits, rules & wikis 2025-01` torrent `5d0bf258…`)
  - Arctic Shift API pulls for subreddit metadata on the 5k list, at a polite rate
- [ ] **Check the 2023-07 to 2023-10 scores** in the bundle files you downloaded: look at the share of score==1 and whether `_meta.retrieved_2nd_on` is present. If they are not rescored, exclude those months from score analyses or treat them separately.
- [ ] **Normalize parent IDs:** convert numeric `parent_id` values (2023-04 to 2024-03) to `t1_` + base36 (issue #88).
- [ ] **Define the top-5k list** from the dumps themselves, by comment counts over 2023-2026, and freeze it. Report the coverage share.
- [ ] **Add flags** to every row: `ingest_lag`, `rescored_36h`, and `post_2026-10_incomplete`. Comment completeness after 2026-10 is about 90-95%, and the 2026-07 to 2026-10 schema changed.
- [ ] **Apply to Reddit for Researchers** (a ticket with role "researcher"). Include the IRB letter, sponsor email, and subreddit list. Use it for validation and replication, and as the legitimate long-term channel. The grant lasts 1 year and has a 6-month lag.
- [ ] **Labels:**
  - Clone `CSSLab/social-dimensions` (embedding to 2018)
  - Download the `arnestc/political-compass` `data.zip` (anonymized; for method replication only)
  - Rebuild PCM flair labels for 2023-2026 from the dumps, keyed on hashed authors and used only for aggregate validation
  - Clone `jami78/Conflict-Bias-Eval`, and email the authors about license terms
- [ ] **Bluesky:** create a Jetstream API key now. Start a cheap live-tail collector for `app.bsky.feed.post`, plus likes if needed, so the corpus builds up. Test Network Replay to find out how far back the archive goes.
- [ ] **X:** budget $5 per 1k posts, capped at 3M posts a month (= $15k). If any team member is EU-based, prepare a DSA Art. 40 application for early 2027.
- [ ] **Ethics and legal memo:** the dumps are unlicensed, and Reddit has asked for their removal. Document the data provenance, the fact that you do no redistribution, and your deletion handling. Keep the raw data off public buckets.

## Flagged as unverified

- The exact March 2027 shutdown day, and whether Arctic Shift continues after it.
- Whether RFR provides `score`, or any flair or user metadata.
- Seeder health for the `ba051999…` and `3d426c47…` bundles, and whether `ba051999…` was re-listed officially.
- Whether the bundle torrents carry rescored 2023-07 to 2023-10 scores; the API data suggests they do.
- Whether Watchful1 released per-subreddit files beyond 2024-12 before the takedown.
- RS sizes for 2023-2024, and the share of comments in the top 5k subreddits.
- How far back Jetstream v2's archive goes.
- The exact end date of the Waller & Anderson embedding data (2018, medium confidence).
- X's "no academic tier" statement (secondary source).
