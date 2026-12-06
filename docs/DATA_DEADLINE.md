# The March 2027 data deadline

*Checked Dec 5–6, 2026. See also [research/04-data-access.md](research/04-data-access.md).*

**Download the PoC files by Fri Dec 11, 2026; Jan 2023–Mar 2024 by about Dec 20; the rest of the MVP by Jan 11, 2027.**

### Confirmed

- **Reddit is closing its public API.** Reddit admins announced the dates in r/redditdev on **Sep 30, 2026**, repeated them on Nov 12, and Reddit's app-registration page says the same:
  - **Oct 31, 2026:** no new public API access.
  - **Jan 12, 2027:** removals start for unregistered apps.
  - **Feb 23, 2027:** next update.
  - **March 2027 (no exact day):** "Public access will close for all remaining apps and users."
  - Admins mention no exception for researchers or archives. The only research route is Reddit for Researchers (BigQuery, needs a sponsor, data lags 6 months).
- **Watchful1's torrents were taken down at Reddit's request on Jul 24, 2026.** His per-subreddit top-40k files and his 2005-06 to 2025-12 bundle now show "No torrent exists".
- **Arctic Shift's own monthly torrents are still live:**
  - Monthly torrents cover **2024-04 to 2026-10**, each with about 66–77 seeds for recent months.
  - The latest is **2026-10, released Nov 14, 2026**. 2026-11 should arrive around Dec 10–17.
  - The **monthly torrents for 2023-09 to 2024-03 are gone**. The months **2023-01 to 2024-03** now survive only inside the 3.12 TB "2005-06 to 2024-12" bundle, which Academic Torrents shows only as a "cached version", credited partly to Watchful1. **That's the most fragile piece.**
- **Comment completeness:** Reddit changed its comment IDs from the week of Sep 28, 2026, and Arctic Shift has had **about 90–95% of comments since 2026-10** (the maintainer's estimate, not a measurement). **Your PoC months (Jul–Sep 2026) predate the change.**

### Speculative

- **Nobody has announced that Arctic Shift or its dumps will stop.** The maintainer, on Oct 9, 2026: "Not sure yet what exactly will happen." ([issue #76](https://github.com/ArthurHeitmann/arctic_shift/issues/76))
- **New data after March 2027 is genuinely at risk,** because Arctic Shift collects through Reddit's API.
- **Files already published are a different risk:** a takedown like Watchful1's. Watchful1 guessed Arctic Shift would get "the less nice request in not too long". That is speculation, but it could happen any day, not just in March.

**Doc fixes:**

- The continuity quote is issue #76, not #92 (#92 is about `upvote_ratio`).
- The MVP is about 1.70 TB of comments only, or 2.51 TB with submissions (not about 1.9 TB).
- Issue #94: the SHA-256 values for RC\_2025-09 and RS\_2025-09 are swapped in the release notes.

### Grab-it-early plan

**PoC files, one torrent per month** (tick only the files you need; use qBittorrent; check each file with `sha256sum`). Each torrent's page is `https://academictorrents.com/details/<infohash>`.

| File | Bytes | SHA-256 | Infohash |
| --- | --- | --- | --- |
| RC\_2026-07.zst | 57,061,907,266 | `9a6d5fc8…c958` | `e04a4fda12826ab1d181eef6512b36aca63c70ff` |
| RS\_2026-07.zst | 23,210,654,436 | `1b52c528…0647` | same |
| RC\_2026-08.zst | 51,525,496,195 | `30da6cc4…deaa` | `f4848163a5fb650e4b15eee0202858447bca120a` |
| RS\_2026-08.zst | 23,087,672,710 | `7c364b51…8d97` | same |
| RC\_2026-09.zst | 51,948,958,640 | `34a7d96e…0b71` | `98b6dbad155750c4d5f65d5923e0c2d11f46da85` |
| RS\_2026-09.zst | 22,407,703,827 | `f14ed99c…fa03` | same |
| RC\_2026-10.zst (optional) | 59,559,021,361 | `57d155aa…aaa5` | `cad23a4958be1af511a0f85d7cdb6b5ff50ea972` |
| RS\_2026-10.zst (optional) | 19,727,714,999 | `26f2026a…5aa9` | same |

Full checksums are in the [Arctic Shift releases](https://github.com/ArthurHeitmann/arctic_shift/releases). The torrent web seed (seed.pullpush.io) returned a Cloudflare block in testing, so don't count on it. The Arctic Shift API and download tool are for spot checks only: the tool is meant for small subreddits, and the API returns at most 100–1,000 items per request.

**Order:** RC Jul → Aug → Sep (160.5 GB), then RS for the same months (68.7 GB), then 2026-10, then 2026-11 when it lands. With one-month-at-a-time filtering, download RC\_2026-07, filter it, delete the raw file, then move to the next.

**Download time** (torrents usually reach 50–80% of line speed):

| Batch | Size | 100 Mbps | 300 Mbps | 1 Gbps |
| --- | --- | --- | --- | --- |
| PoC comments, Jul–Sep | 160\.5 GB | 3\.6 h | 1\.2 h | 21 min |
| PoC comments + submissions | 229 GB | 5–10 h | 2–3.5 h | 40–60 min |
| \+ 2026-10 | 308\.5 GB | 6\.9 h | 2\.3 h | 41 min |
| MVP comments, 2023-01 to 2026-10 | 1,704 GB | 2–3 days | \~1 day | 5–8 h |
| MVP comments + submissions | 2,513 GB | 3–4.5 days | \~19 h | \~6 h |

**MVP order, most fragile first:**

1. **2023-01 to 2024-03** from the bundle `ba051999301b109eab37d16f027b3f49ade2de13`. Select only those 30 files (446 GB of comments + 227 GB of submissions). There are no published checksums, so the torrent's own piece hashes are the only integrity check.
2. **2024-04 to 2026-06** from the monthly torrents (infohashes are in Arctic Shift's `download_links.md`).
3. Each new month as it's released.

**Download-by dates:**

| What | Download by |
| --- | --- |
| **PoC (Jul–Sep 2026, plus 2026-10)** | **Fri Dec 11, 2026** |
| 2023-01 to 2024-03 bundle | about Dec 20, 2026, even before PoC results (it needs a place to put 670 GB, so Drive) |
| Rest of the MVP | **Mon Jan 11, 2027**, the day before Reddit starts removing access, then each new month the week it lands |

Treat any Arctic Shift data after February 2027 as a bonus.
