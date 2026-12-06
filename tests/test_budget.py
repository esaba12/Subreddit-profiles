"""Budget guard: estimate → approve id → run, with hard caps. No API calls anywhere."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from sip import budget
from sip.budget import (
    ApprovalRequired,
    BudgetConfig,
    BudgetGuard,
    CapExceeded,
    EstimateAlreadyUsed,
    EstimateExpired,
    Prices,
    UnknownEstimate,
    estimate_label_cost,
    load_budget_config,
)
from sip.cli import NOT_BUILT_EXIT, app

REPO = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
# Batch prices for the primary labeler as listed in config/issues.yaml (USD per 1M tokens).
TERRA = Prices(input=0.50, cached_input=0.025, output=2.50)


def make_config(
    tmp_path: Path, per_run: float = 25, per_month: float = 100, total: float = 250
) -> BudgetConfig:
    raw = yaml.safe_load((REPO / "config/budget.yaml").read_text())
    raw["caps"] = {"per_run": per_run, "per_month": per_month, "total": total}
    raw["ledger_dir"] = str(tmp_path / "ledger")
    return BudgetConfig.model_validate(raw)


def make_estimate(cfg: BudgetConfig, n: int = 1000, when: datetime = NOW) -> budget.CostEstimate:
    return estimate_label_cost(
        job="label:test",
        model="gpt-6.1-terra",
        prices=TERRA,
        n_items=n,
        tokens=cfg.token_assumptions,
        margin=cfg.estimate.margin,
        now=when,
    )


def guard_at(cfg: BudgetConfig, when: datetime = NOW) -> BudgetGuard:
    return BudgetGuard(cfg, clock=lambda: when)


# ---------------------------------------------------------------- config + arithmetic


def test_repo_budget_config_loads() -> None:
    cfg = load_budget_config(REPO / "config/budget.yaml")
    assert cfg.caps.per_run <= cfg.caps.per_month <= cfg.caps.total
    assert cfg.ledger_dir.parts[0] == "data"  # ledger stays in gitignored data/


def test_per_comment_cost_matches_budget_doc(tmp_path: Path) -> None:
    # docs/BUDGET.md: terra ≈ $0.00046 per comment with caching, $0.00165 without.
    est = make_estimate(make_config(tmp_path), n=1_000_000)
    assert est.expected_usd == pytest.approx(462.5)
    assert est.worst_case_usd == pytest.approx(1650.0)
    assert est.upper_usd == pytest.approx(1650.0 * 1.2)


def test_estimate_rejects_zero_items(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="positive"):
        make_estimate(make_config(tmp_path), n=0)


# ---------------------------------------------------------------- refusing to spend


def test_refuses_without_approve(tmp_path: Path) -> None:
    guard = guard_at(make_config(tmp_path))
    with pytest.raises(ApprovalRequired):
        guard.start_run(None)
    with pytest.raises(ApprovalRequired):
        guard.start_run("")


def test_refuses_unknown_or_path_like_id(tmp_path: Path) -> None:
    guard = guard_at(make_config(tmp_path))
    with pytest.raises(UnknownEstimate):
        guard.start_run("est-20261206-doesnotexist")
    with pytest.raises(UnknownEstimate):
        guard.start_run("../../etc/passwd")


def test_refuses_expired_estimate(tmp_path: Path) -> None:
    cfg = make_config(tmp_path)
    est = make_estimate(cfg)
    guard_at(cfg).save_estimate(est)
    later = NOW + timedelta(hours=cfg.estimate.valid_hours + 1)
    with pytest.raises(EstimateExpired):
        guard_at(cfg, later).start_run(est.estimate_id)


def test_refuses_over_per_run_cap(tmp_path: Path) -> None:
    cfg = make_config(tmp_path, per_run=1)
    est = make_estimate(cfg, n=1000)  # upper ≈ $1.98
    guard = guard_at(cfg)
    guard.save_estimate(est)
    with pytest.raises(CapExceeded, match="per-run"):
        guard.start_run(est.estimate_id)


def test_refuses_when_month_is_used_up(tmp_path: Path) -> None:
    cfg = make_config(tmp_path, per_run=50, per_month=3, total=250)
    guard = guard_at(cfg)
    first = make_estimate(cfg, n=1000)  # upper ≈ $1.98
    guard.save_estimate(first)
    guard.start_run(first.estimate_id).charge(1.50)

    second = make_estimate(cfg, n=1000, when=NOW + timedelta(seconds=1))
    guard.save_estimate(second)
    with pytest.raises(CapExceeded, match="monthly"):
        guard.start_run(second.estimate_id)

    # Next month the monthly room resets (the total cap still counts everything).
    next_month = datetime(2027, 1, 2, tzinfo=UTC)
    fresh = make_estimate(cfg, n=1000, when=next_month)
    g2 = guard_at(cfg, next_month)
    g2.save_estimate(fresh)
    assert g2.start_run(fresh.estimate_id).limit_usd > 0
    assert g2.spent_total() == pytest.approx(1.50)


def test_refuses_when_total_is_used_up(tmp_path: Path) -> None:
    cfg = make_config(tmp_path, per_run=50, per_month=100, total=2)
    guard = guard_at(cfg)
    est = make_estimate(cfg, n=1000)
    guard.save_estimate(est)
    guard.start_run(est.estimate_id).charge(1.0)
    again = make_estimate(cfg, n=1000, when=NOW + timedelta(seconds=1))
    guard.save_estimate(again)
    with pytest.raises(CapExceeded, match="total"):
        guard.start_run(again.estimate_id)


def test_one_approval_one_run(tmp_path: Path) -> None:
    cfg = make_config(tmp_path)
    guard = guard_at(cfg)
    est = make_estimate(cfg)
    guard.save_estimate(est)
    guard.start_run(est.estimate_id)
    with pytest.raises(EstimateAlreadyUsed):
        guard.start_run(est.estimate_id)


# ---------------------------------------------------------------- during a run


def test_run_stops_when_spend_passes_its_limit(tmp_path: Path) -> None:
    cfg = make_config(tmp_path)
    guard = guard_at(cfg)
    est = make_estimate(cfg, n=1000)
    guard.save_estimate(est)
    run = guard.start_run(est.estimate_id)
    assert run.limit_usd == pytest.approx(est.upper_usd)
    run.charge(1.0)
    assert run.can_afford(0.5)
    assert not run.can_afford(5.0)
    with pytest.raises(CapExceeded, match="stopping"):
        run.charge(5.0)
    # Spend is recorded even when the charge trips the cap: the money is already gone.
    assert guard.spent_total() == pytest.approx(6.0)


def test_negative_charge_rejected(tmp_path: Path) -> None:
    cfg = make_config(tmp_path)
    guard = guard_at(cfg)
    est = make_estimate(cfg)
    guard.save_estimate(est)
    with pytest.raises(ValueError, match="non-negative"):
        guard.start_run(est.estimate_id).charge(-1)


# ---------------------------------------------------------------- CLI


@pytest.fixture
def cli_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    cfg = make_config(tmp_path)
    cfg_path = tmp_path / "budget.yaml"
    cfg_path.write_text(yaml.safe_dump(cfg.model_dump(mode="json")))
    monkeypatch.chdir(tmp_path)
    return cfg_path, REPO / "config/issues.yaml"


def test_cli_run_without_approve_refuses(cli_env: tuple[Path, Path]) -> None:
    budget_cfg, issues_cfg = cli_env
    args = ["label", "--run", "--budget-config", str(budget_cfg), "--issues-config", str(issues_cfg)]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 1
    assert "refused" in result.output


def test_cli_estimate_then_approve(cli_env: tuple[Path, Path]) -> None:
    budget_cfg, issues_cfg = cli_env
    common = ["--budget-config", str(budget_cfg), "--issues-config", str(issues_cfg)]
    runner = CliRunner()
    out = runner.invoke(app, ["label", "--estimate", "--n", "1000", *common])
    assert out.exit_code == 0, out.output
    assert "🛑" in out.output
    est_id = next(w for w in out.output.split() if w.startswith("est-"))

    approved = runner.invoke(app, ["label", "--run", "--approve", est_id, *common])
    # Runner isn't built: valid approval, nothing spent, approval not consumed.
    assert approved.exit_code == NOT_BUILT_EXIT
    assert "Nothing was spent" in approved.output
    again = runner.invoke(app, ["label", "--run", "--approve", est_id, *common])
    assert again.exit_code == NOT_BUILT_EXIT


def test_cli_needs_exactly_one_mode(cli_env: tuple[Path, Path]) -> None:
    budget_cfg, issues_cfg = cli_env
    result = CliRunner().invoke(
        app, ["label", "--budget-config", str(budget_cfg), "--issues-config", str(issues_cfg)]
    )
    assert result.exit_code == 1
