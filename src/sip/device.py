"""Pick the compute device (cuda / mps / cpu) in one place.

Every training or inference entry point should call `detect_device()` instead of
hard-coding "cuda", so the same code runs on the home PC (RTX 2080, CUDA), the
MacBook (Apple MPS) and CI (CPU).

PyTorch is an optional dependency (`uv sync --extra ml`). Without it we return "cpu",
so the rest of the pipeline (ingest, sampling, aggregation) never needs torch installed.
"""

from __future__ import annotations

import importlib
import os
from typing import Any, Literal

Device = Literal["cuda", "mps", "cpu"]
_VALID: tuple[Device, ...] = ("cuda", "mps", "cpu")
ENV_OVERRIDE = "SIP_DEVICE"


def _load_torch() -> Any | None:
    try:
        return importlib.import_module("torch")
    except ImportError:
        return None


def detect_device(prefer: str | None = None) -> Device:
    """Return the best available device.

    Order: explicit `prefer` argument, then the SIP_DEVICE environment variable, then
    auto-detect cuda → mps → cpu. An explicit request for a device that isn't available
    raises instead of silently falling back, so a run on the wrong machine fails loudly.
    """
    requested = prefer or os.environ.get(ENV_OVERRIDE) or None
    torch = _load_torch()
    available = _available(torch)

    if requested is not None:
        req = requested.lower()
        if req not in _VALID:
            raise ValueError(f"unknown device {requested!r}; expected one of {_VALID}")
        if req not in available:
            raise RuntimeError(f"device {req!r} requested but not available (available: {available})")
        return req  # type: ignore[return-value]  # narrowed by the membership check above

    return available[0]


def _available(torch: Any | None) -> list[Device]:
    found: list[Device] = []
    if torch is not None:
        if bool(torch.cuda.is_available()):
            found.append("cuda")
        mps = getattr(torch.backends, "mps", None)
        if mps is not None and bool(mps.is_available()):
            found.append("mps")
    found.append("cpu")
    return found


def supports_bf16(device: Device) -> bool:
    """Whether bf16 training is a good idea on this device.

    The RTX 2080 is a Turing GPU: no bf16, use fp16 + loss scaling (SPEC §12.1).
    """
    if device != "cuda":
        return False
    torch = _load_torch()
    return torch is not None and bool(torch.cuda.is_bf16_supported())
