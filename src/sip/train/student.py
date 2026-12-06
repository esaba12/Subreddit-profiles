"""Student training loop (SPEC §6). TODO(Ethan): yours to write first.

What exists already: `sip.device.detect_device()` picks cuda / mps / cpu. Everything below is
a stub with the contract the rest of the pipeline will rely on.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class TrainConfig:
    """Hyperparameters and paths for one training run. Loaded from experiments/*.yaml later."""

    model_name: str = "microsoft/deberta-v3-base"
    issues: tuple[str, ...] = ()
    max_len: int = 384
    lr: float = 2e-5
    batch_size: int = 16
    grad_accum_steps: int = 2
    epochs: int = 3
    warmup_frac: float = 0.06
    seed: int = 0
    output_dir: Path = field(default_factory=lambda: Path("data/models"))


def train_student(config: TrainConfig) -> Path:
    """Train one student model on soft LLM labels and return the checkpoint directory.

    Must:
      1. Seed everything (python, numpy, torch) from config.seed.
      2. Split by thread (link_id), never by comment, so replies from the same thread can't
         leak between train and dev (SPEC §6.3).
      3. Train against the LLM label *distribution* (soft cross-entropy / KL), not argmax
         labels; hard labels are ablation A4.
      4. Use fp16 + loss scaling on the RTX 2080 (no bf16 on Turing; see
         `sip.device.supports_bf16`), and fall back gracefully on mps/cpu.
      5. Never read gold_infer or gold_audit (CLAUDE.md research rule 1); a test will enforce it.
      6. Save config, git SHA and label/prompt versions next to the weights.
    """
    raise NotImplementedError("TODO(Ethan): student training loop")
