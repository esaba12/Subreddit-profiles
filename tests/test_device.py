"""Device auto-detect: cuda → mps → cpu, with an override that fails loudly."""

from types import SimpleNamespace
from typing import Any

import pytest

from sip import device


def fake_torch(cuda: bool, mps: bool) -> Any:
    return SimpleNamespace(
        cuda=SimpleNamespace(is_available=lambda: cuda, is_bf16_supported=lambda: False),
        backends=SimpleNamespace(mps=SimpleNamespace(is_available=lambda: mps)),
    )


@pytest.fixture(autouse=True)
def _no_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(device.ENV_OVERRIDE, raising=False)


@pytest.mark.parametrize(
    ("cuda", "mps", "expected"),
    [(True, False, "cuda"), (True, True, "cuda"), (False, True, "mps"), (False, False, "cpu")],
)
def test_auto_detect_order(monkeypatch: pytest.MonkeyPatch, cuda: bool, mps: bool, expected: str) -> None:
    monkeypatch.setattr(device, "_load_torch", lambda: fake_torch(cuda, mps))
    assert device.detect_device() == expected


def test_no_torch_means_cpu(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(device, "_load_torch", lambda: None)
    assert device.detect_device() == "cpu"


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(device, "_load_torch", lambda: fake_torch(True, False))
    monkeypatch.setenv(device.ENV_OVERRIDE, "cpu")
    assert device.detect_device() == "cpu"


def test_requesting_missing_device_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(device, "_load_torch", lambda: fake_torch(False, False))
    with pytest.raises(RuntimeError, match="not available"):
        device.detect_device("cuda")


def test_unknown_device_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(device, "_load_torch", lambda: None)
    with pytest.raises(ValueError, match="unknown device"):
        device.detect_device("tpu")


def test_no_bf16_off_cuda() -> None:
    assert device.supports_bf16("mps") is False
    assert device.supports_bf16("cpu") is False
