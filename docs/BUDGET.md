# Budget rules

How the project keeps spending under control. **Account details, credit amounts, contacts and correspondence are not kept here.** They live in `private/` (gitignored; see [PUBLIC_REPO_POLICY.md](PUBLIC_REPO_POLICY.md)).

## Principles
- **$0 out of pocket target.** LLM labeling is paid from API credits. Training and bulk inference run on the home GPU. Hosting uses a free static tier.
- **Every paid run is gated.** `sip label --estimate` prints a cost estimate (±20%). `sip label --run --approve <estimate_id>` is the only way to spend. 🛑 Ethan approves each run.
- **Hard caps live in `config/budget.yaml`** (per-run cap, per-month cap, total cap). The budget guard refuses any run that would exceed them. Caps are numbers, not account details, so they can be public.
- **Provider rate and usage limits** can be lower than the available credits. Check them before large runs, and plan big labeling jobs across months if needed.

## Cost model (public list prices; re-check before any run)

Per-comment cost when labeling all issues in one call: ~2,500 tokens of fixed instructions + ~400 tokens of title, parent and comment, and ~80 tokens out. Prices are Batch API rates per 1M tokens, from the provider pricing page on 2026-12-05.

| Model | Input / cached / output | Per comment (cache works) | Per comment (no cache) |
|---|---|---|---|
| gpt-6-luna | $0.05 / $0.005 / $0.25 | $0.00005 | $0.00017 |
| gpt-6.1-terra | $0.50 / $0.025 / $2.50 | $0.00046 | $0.00165 |
| gpt-6.2-sol | $1.00 / $0.05 / $5.00 | $0.00093 | $0.0033 |

| Plan | Labels | Estimated cost (cache → worst case) |
|---|---|---|
| PoC | 50k terra + 50k luna + 5k sol | ≈ $30 → $110 |
| MVP | 300k terra + 2M luna + 20k sol + 2 prompt variants × 50k terra | ≈ $310 → $1,060 |

## Compute

| Step | Where |
|---|---|
| LLM labeling | provider Batch API |
| Relevance embeddings | local small encoder (bge/e5-small) on GPU |
| Training + bulk inference | home PC (RTX 2080 8 GB, CUDA fp16); M4 MacBook (MPS) for dev |
| Cloud GPU | only if home inference is too slow; 🛑 approval required |
| Hosting | free static tier (Vercel / Cloudflare Pages) |

## Storage

| Scope | Raw download | Working space needed |
|---|---|---|
| PoC (~300 subreddits × Jul–Sep 2026) | per-subreddit files: tens of GB; or 3 full monthly RC files: ~150 GB | **~250 GB free** covers either route |
| MVP (2023–2026, whole-Reddit RC files) | ~1.8–1.9 TB | 2.5 TB minimum if streaming month by month; 4 TB comfortable |

The MVP is the one place cash could be needed (a data drive). 🛑 Decide before buying.
