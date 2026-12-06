# Home PC setup (RTX 2080 8 GB, i7-8700K, 16 GB RAM)

*Checked Dec 5–6, 2026. Anything not confirmed is marked as an estimate. The Mac (M4, 24 GB) uses the same code with PyTorch MPS for dev and small runs.*

### Which OS: WSL2 with Ubuntu 24.04 on Windows 11

- **Why WSL2:** every Linux wheel and official Triton (`torch.compile`) work, you keep Windows, and it needs no free partition. Dual-boot needs a whole partition you don't have.
- **Windows native fallback:** works with `triton-windows` and 0–2 dataloader workers.
- **FlashAttention on Turing:** FlashAttention-2 needs Ampere or newer on every OS. ModernBERT's padding-free mode needs it, so on a 2080 use `attn_implementation="sdpa"` plus length bucketing.
- **Keep files on ext4:** keep code and data under `~/` inside WSL. Never use `/mnt/c`, which is hundreds of times slower for small files.
- **Raise WSL2's RAM cap:** by default it gets only 50% of RAM (8 GB). Put this in `%UserProfile%\.wslconfig`, then run `wsl --shutdown`:

  ```ini
  [wsl2]
  memory=12GB
  swap=8GB
  processors=12
  [experimental]
  sparseVhd=true
  ```

### Driver, CUDA and PyTorch

- **Turing (sm\_75) is still supported.** CUDA 13 dropped only Maxwell, Pascal and Volta. NVIDIA's 590 driver branch dropped only Maxwell and Pascal.
- **Driver:** install the current Windows GeForce driver (580 or newer). **Don't install a Linux driver inside WSL.** Check with `nvidia-smi`.
- **WSL:** `wsl --install -d Ubuntu-24.04`
- **PyTorch:** **2.15.0** (released Oct 28, 2026), **cu132** wheels, which include sm\_75. On Windows the plain PyPI wheel is CPU-only, so always use the PyTorch index.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv init stance && cd stance && uv python pin 3.12
```

Add to `pyproject.toml`:

```toml
[tool.uv.sources]
torch = [{ index = "pytorch-cu132" }]
[[tool.uv.index]]
name = "pytorch-cu132"
url = "https://download.pytorch.org/whl/cu132"
explicit = true
```

Then install:

```bash
uv add "torch==2.15.*" transformers accelerate datasets evaluate scikit-learn bitsandbytes \
       polars duckdb pyarrow zstandard orjson
```

Check the GPU:

```python
import torch, time
print(torch.__version__, torch.version.cuda, torch.cuda.is_available())
print(torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))   # (7, 5)
print("sm_75 in build:", "sm_75" in torch.cuda.get_arch_list())
print("bf16 native:", torch.cuda.is_bf16_supported(including_emulation=False))  # False
a = torch.randn(4096, 4096, device="cuda", dtype=torch.float16); b = torch.randn_like(a)
torch.cuda.synchronize(); t = time.time()
for _ in range(50): c = a @ b
torch.cuda.synchronize(); print(f"fp16 TFLOPS: {50*2*4096**3/(time.time()-t)/1e12:.1f}")
```

**Watch out for bf16:** plain `torch.cuda.is_bf16_supported()` returns **True** on Turing because it counts emulation, and emulated bf16 is slower than fp32. Always set `fp16=True, bf16=False` explicitly.

### Training settings for 8 GB

All rows use max\_length 256 with dynamic padding, `group_by_length=True`, and an effective batch of about 32. These are starting points (estimates); let `auto_find_batch_size=True` tune them.

| Model | Batch × accum | Grad checkpointing | Optimizer | LR |
| --- | --- | --- | --- | --- |
| deberta-v3-base | 16 × 2 | off | `adamw_torch_fused` | 2e-5–3e-5 |
| deberta-v3-large | 4–8 × 8–4 | **on** | **`adamw_bnb_8bit`** + frozen embeddings | 5e-6–1e-5 |
| ModernBERT-base | 32 × 1 | off | `adamw_torch_fused` | 3e-5–5e-5 |
| ModernBERT-large | 8 × 4 | **on** | **`adamw_bnb_8bit`** | 1e-5–2e-5 |

- **Large models need 8-bit Adam.** DeBERTa-v3-large with normal AdamW needs about 7 GB for weights and optimizer state alone. Freeze its 128k-token embedding matrix with `model.deberta.embeddings.requires_grad_(False)`.
- **DeBERTa in fp16:**
  - Use AMP (`fp16=True`) with the weights kept in fp32.
  - Set `max_grad_norm=1.0`, `adam_epsilon=1e-6`, and 6–10% warmup.
  - If the loss goes NaN, run with `debug="underflow_overflow"`, lower the LR, and fall back to fp32 for large as a last resort.

```python
args = TrainingArguments(
    output_dir="runs/deberta-v3-large", fp16=True, bf16=False, tf32=False,
    per_device_train_batch_size=4, gradient_accumulation_steps=8,
    per_device_eval_batch_size=64, gradient_checkpointing=True,
    gradient_checkpointing_kwargs={"use_reentrant": False},
    optim="adamw_bnb_8bit", learning_rate=8e-6, warmup_ratio=0.1,
    weight_decay=0.01, adam_epsilon=1e-6, max_grad_norm=1.0, num_train_epochs=3,
    group_by_length=True, dataloader_num_workers=4, eval_strategy="steps",
    eval_steps=500, save_strategy="steps", save_steps=500, save_total_limit=2,
    load_best_model_at_end=True, logging_steps=50, report_to="none",
)
```

**Inference over millions of comments:**

- Use `torch.inference_mode()` with fp16. Use `.half()` for ModernBERT; for DeBERTa use autocast and check it against fp32 on about 1k comments.
- Sort comments by length and build batches by token budget (about 32k tokens per batch).
- Stream Parquet row groups in and out.
- Time 10k comments before planning the full run. We found no verified throughput figure for the 2080.

### Disk and storage plan (no free local space)

**Real PoC sizes** (Arctic Shift, Jul–Sep 2026):

|  | Comments (RC) | Submissions (RS) |
| --- | --- | --- |
| Jul | 57\.1 GB | 23\.2 GB |
| Aug | 51\.5 GB | 23\.1 GB |
| Sep | 51\.9 GB | 22\.4 GB |
| **Total** | **160\.5 GB** | **68\.7 GB** → **229 GB raw** |

**Filtered to \~300 subreddits:** about **5–20 GB of Parquet** (estimate, assuming the subs hold 5–15% of all comments). The ML side adds about 20–30 GB: about 4.5 GB of model cache, about 5 GB of torch environment, and checkpoints.

| Route | Peak free disk | Notes |
| --- | --- | --- |
| **Monthly dumps, one at a time** (download one month by torrent, stream-filter it, delete the raw file) | **about 80–100 GB for a few days** | Recommended. Each 60 GB file streams with about 2 GB of RAM per zstd worker. |
| Per-subreddit pulls from the Arctic Shift API | about 25–30 GB | About 100k requests, which takes days, with no uptime guarantee and rate limits. Use it only if nothing can free 100 GB. |

- **M4 MacBook (24 GB RAM):** the RAM is plenty (3–4 zstd workers). It just needs about 100 GB of free disk temporarily for the dump route, plus about 20 GB that stays.
- **MVP:** about 1.7 TB of comments (2.5 TB with submissions) for 2023-01 to 2026-10, which becomes 1.0–1.4 TB of Parquet. 2 TB is the bare minimum; **4 TB is comfortable**. Keeping the raw files as an archive (given the March risk) would mean another 2–2.5 TB somewhere.

**Where to keep it** (prices checked Dec 5):

| Option | Cost | Best for |
| --- | --- | --- |
| **Google AI Pro student offer**: 5 TB for 12 months. **Redeem by Dec 31, 2026**; SheerID check and a card required; \$19.99/month after unless you cancel. ([Google's post](https://blog.google/innovation-and-ai/products/gemini-app/student-offer-google-ai/)) | **\$0 for a year** | Archive for the Parquet, checkpoints, even the raw dumps (via `rclone`). Not a working disk. |
| Hugging Face private datasets | Free account: 100 GB private; PRO: 1 TB | PoC Parquet and models |
| Cloudflare R2 | 10 GB/month free, then \$0.015/GB-month, no egress fees | Small Parquet (20 GB ≈ \$0.15/month) |
| Backblaze B2 | 10 GB free, then \$6.95/TB-month | Cheapest paid raw archive (2 TB ≈ \$14/month) |
| AWS S3 | \$0.023/GB-month (2 TB ≈ \$47/month); Deep Archive is cheap to store, but you pay to retrieve | Only worth it with credits |
| **AWS Activate Founders** | \$1,000 (up to \$5k) | **Probably not available to you:** it's for a startup company with a working company website, and the bigger Portfolio tier needs an accelerator or VC. Don't misrepresent a student project. Applying uses an AWS Builder ID; the answer takes 5–10 business days. <!-- public-safety: allow (generic program info) --> |
| External SSD | 2 TB SanDisk Extreme ≈ \$270; 4 TB Crucial X10 Pro ≈ \$689 | Working disk for the PoC if you can't free 100 GB |
| **Internal 4 TB NVMe** (Crucial P310 ≈ \$557, WD SN7100 ≈ \$590) | — | **MVP data drive.** The Z370's M.2 slot runs at PCIe 3.0 x4, which is plenty. Check which SATA ports it disables. |

Your OpenAI, Codex and Anthropic credits can't pay for storage.

**Recommendation:**

1. Claim the free 5 TB Google student plan before Dec 31.
2. For the PoC, use the one-month-at-a-time route on whichever machine can free about 100 GB for a few days. Keep only the 5–20 GB of Parquet, and back it up to Drive or a private HF dataset. **Buy nothing for the PoC.**
3. For the MVP, add one 4 TB NVMe to the PC (about \$560–590). Mirror the raw dumps to Drive while the free year lasts.
4. There's a squeeze with the deadline: if you also want to keep the raw 2023–2024 months as insurance, they have to go to the Drive plan, since nothing local can hold them.
