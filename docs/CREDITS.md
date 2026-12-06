# Credits and the $0 budget plan

How Ethan's free credits pay for the project, so the PoC and the MVP cost **$0 out of pocket**. Checked from his email on 2026-12-05. Prices are from OpenAI's pricing page the same day; re-check before any run. Every paid run still goes through `sip label --estimate` and needs Ethan's `--approve`.

## 1. What he has

| Provider | Amount | Expires | Where it came from | Status / what he still needs to do |
|---|---|---|---|---|
| **OpenAI API** | **$2,500** granted (current balance unknown) | **Aug 1, 2027** | OpenAI Startup Credits approval, Jul 23 2026 (YC Student AI Starter Kit deal) | Usable now, **but the org is Tier 1 with a $120/month usage cap**. He asked OpenAI (Mike Wilner, Startup GTM) to raise it on Oct 3; Mike replied asking for the **org ID and what he's building**, and no answer was found. **Reply with the org ID + this project.** Check the remaining balance at platform.openai.com → Settings → Billing. |
| **Codex** | $100 | Oct 13, 2027 | OpenAI Codex student credits, Oct 13 2026 | For coding agents (writing this project's code), not for API labeling. |
| **Anthropic (Claude API)** | **unknown** (email didn't state an amount or expiry) | unknown | "Your Claude API Credits", Jun 23 2026 | Check console.anthropic.com → Billing. Could pay for a second labeler family (Claude Haiku 5.5). |
| **AWS Activate** | **none yet** | n/a | AWS Activate account created Oct 3 2026; no credit application or approval email found | **Apply** through the Starter Kit deals page (classmates in the YC UMich chat got theirs in ~7 days). Credits would cover GPUs, S3 storage, and Claude through Amazon Bedrock. Amount unknown until approved. |
| Google Cloud / Gemini, Azure, Modal, Together, Fireworks, others | nothing found in email | | | If the Starter Kit included any of these, they weren't redeemed through this inbox. |

## 2. What each credit can pay for

| Project step | Paid by | Notes |
|---|---|---|
| LLM labeling (main labeler) | **OpenAI credits** | Batch API = half price. `gpt-6.1-terra` as the main labeler |
| Cheap large-scale labels / comparison | **OpenAI credits** | `gpt-6-luna`, ~10× cheaper than terra |
| "How good is the main labeler?" reference | **OpenAI credits** | `gpt-6.2-sol` on a small subset |
| Second labeler family (bias / disagreement analysis) | Anthropic credits (if any left) **or** a free open-weights model on a free GPU | Two families makes the paper stronger |
| Relevance embeddings | Free local model (bge/e5-small) on GPU, or OpenAI `text-embedding-3-small` ($0.02 per 1M tokens) | Either is ~$0 |
| GPU: train + run the small model | **Ethan's home PC** (RTX 2080 8 GB, CUDA fp16) as the main trainer and bulk labeler; **M4 MacBook Pro** (24 GB) for dev and small runs; cloud GPU on **AWS credits** only if full-scale inference is too slow | PoC: ~1–3 GPU-hours; MVP: a day or two of home-GPU time, overnight (estimates) |
| Storage | PoC: tens of GB on the home PC. MVP: download only the chosen 2,000 subreddits month by month and keep filtered files on the home PC's data drive; AWS S3 on credits as a fallback | The one place money could leak: a bigger drive if the home PC runs out of space |
| Hosting the site | Vercel / Cloudflare Pages free tier | Static site, no server |
| Writing the code | Codex $100 credits + his Claude/ChatGPT plans | |

## 3. How far the OpenAI credits stretch

Per-comment cost, labeling all 18 issues in one call. That's ~2,500 tokens of fixed instructions plus ~400 tokens of post title, parent and comment, and ~80 tokens out. Batch prices per 1M tokens: terra $0.50 in / $0.025 cached / $2.50 out; luna $0.05 / $0.005 / $0.25; sol $1.00 / $0.05 / $5.00.

| Model | Per comment, prompt cache works | Per comment, no cache (worst case) |
|---|---|---|
| gpt-6-luna | $0.00005 | $0.00017 |
| gpt-6.1-terra | $0.00046 | $0.00165 |
| gpt-6.2-sol | $0.00093 | $0.0033 |

| Plan | Labels | OpenAI cost (cache → worst case) |
|---|---|---|
| **PoC** | 50k terra + 50k luna + 5k sol | **≈ $30 → $110** |
| **MVP** | 300k terra + 2M luna (soft labels at scale) + 20k sol + 2 extra prompt variants × 50k terra (robustness experiment) | **≈ $310 → $1,060** |

So the $2,500 covers the PoC many times over and the MVP with room to spare, *if* most of the balance is still there. The real limit is the **$120/month cap**. The PoC fits inside one month. The MVP would take 3–9 months at that cap, so getting the cap raised matters.

## 4. $0 plan, summarized

- **PoC (winter break):** OpenAI credits for all labels; home PC for training and inference; no AWS needed. **$0.**
- **MVP (Winter–Spring 2027):** OpenAI credits (cap raised); home PC for training and most inference; AWS credits (if approved) for extra GPU or storage; free hosting. **$0**, unless the home PC needs more disk.
- No faculty sponsor or university resources: this stays a personal project.

## Scaling later (optional)

Not needed for the PoC or MVP: CAEN lab GPUs (already available to Ethan) and Great Lakes (A40 48 GB / Blackwell 96 GB, 10 TB Turbo) via his EECS 498 lecturer Marcus Darden's UMRCP allocation, if he adds Ethan.

## 5. To-do for Ethan (only he can do these)

1. **Reply to Mike Wilner at OpenAI** with the org ID and a one-line description ("research project measuring subreddit stances on political issues with LLM labeling; needs batch API volume") to lift the $120/month cap. Blobert can draft it.
2. **Check the OpenAI balance** (Billing page) and the **Anthropic balance** (console).
3. *(Optional)* **Apply for AWS Activate credits** through the YC Starter Kit deals page, as a backup for GPU and storage.
4. Credits expire **Aug 1, 2027** (OpenAI) and **Oct 13, 2027** (Codex): the MVP labeling should finish before summer.
