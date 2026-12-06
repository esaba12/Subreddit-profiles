"""Budget guard: the only path to spending money (docs/BUDGET.md, CLAUDE.md "How to work").

The flow has three steps, and nothing can skip one:

    1. estimate   `estimate_label_cost(...)` → a CostEstimate with an id. Saved to the ledger dir.
                  Prints the cost and stops. 🛑 Ethan decides.
    2. approve    `guard.start_run(approve=<id>)` checks the id exists, hasn't expired, hasn't
                  been used, and that its *upper* estimate fits under every hard cap. It returns
                  a `RunBudget` and marks the approval as used (one approval = one run).
    3. run        the paid job calls `run.charge(usd)` after every batch. Each charge is written
                  to the ledger immediately (so a crash can't lose spend), and the call raises
                  `CapExceeded` as soon as the run goes past its limit, so the job must stop.

No function here talks to an API. Callers do the spending; this module decides whether they may.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

DEFAULT_CONFIG = Path("config/budget.yaml")


# ---------------------------------------------------------------- config


class Caps(BaseModel):
    model_config = ConfigDict(frozen=True)
    per_run: float = Field(gt=0)
    per_month: float = Field(gt=0)
    total: float = Field(gt=0)


class EstimateSettings(BaseModel):
    model_config = ConfigDict(frozen=True)
    margin: float = Field(ge=0, le=1)
    valid_hours: float = Field(gt=0)


class TokenAssumptions(BaseModel):
    model_config = ConfigDict(frozen=True)
    cacheable_prompt_tokens: int = Field(ge=0)
    variable_input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)


class BudgetConfig(BaseModel):
    model_config = ConfigDict(frozen=True)
    version: int
    currency: Literal["USD"]
    caps: Caps
    estimate: EstimateSettings
    token_assumptions: TokenAssumptions
    ledger_dir: Path


def load_budget_config(path: Path = DEFAULT_CONFIG) -> BudgetConfig:
    with path.open(encoding="utf-8") as f:
        return BudgetConfig.model_validate(yaml.safe_load(f))


class Prices(BaseModel):
    """USD per 1M tokens (Batch API), as listed in config/issues.yaml `labeling.*`."""

    model_config = ConfigDict(frozen=True)
    input: float = Field(ge=0)
    cached_input: float = Field(ge=0)
    output: float = Field(ge=0)


# ---------------------------------------------------------------- estimates


class CostEstimate(BaseModel):
    model_config = ConfigDict(frozen=True)
    estimate_id: str
    created_at: datetime
    job: str
    model: str
    n_items: int
    expected_usd: float  # prompt caching works as planned
    worst_case_usd: float  # no caching at all
    upper_usd: float  # worst case × (1 + margin): the number checked against caps


def estimate_label_cost(
    *,
    job: str,
    model: str,
    prices: Prices,
    n_items: int,
    tokens: TokenAssumptions,
    margin: float,
    now: datetime | None = None,
) -> CostEstimate:
    """Price `n_items` labeling requests. Pure arithmetic: no API calls, nothing saved."""
    if n_items <= 0:
        raise ValueError("n_items must be positive")
    per_m = 1_000_000
    t = tokens
    expected_per_item = (
        t.cacheable_prompt_tokens * prices.cached_input
        + t.variable_input_tokens * prices.input
        + t.output_tokens * prices.output
    ) / per_m
    worst_per_item = (
        (t.cacheable_prompt_tokens + t.variable_input_tokens) * prices.input + t.output_tokens * prices.output
    ) / per_m
    worst = worst_per_item * n_items
    created = now or datetime.now(UTC)
    fields = {
        "job": job,
        "model": model,
        "n_items": n_items,
        "prices": prices.model_dump(),
        "tokens": t.model_dump(),
        "margin": margin,
        "created_at": created.isoformat(),
    }
    digest = hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()[:10]
    return CostEstimate(
        estimate_id=f"est-{created:%Y%m%d}-{digest}",
        created_at=created,
        job=job,
        model=model,
        n_items=n_items,
        expected_usd=round(expected_per_item * n_items, 4),
        worst_case_usd=round(worst, 4),
        upper_usd=round(worst * (1 + margin), 4),
    )


# ---------------------------------------------------------------- errors


class BudgetError(Exception):
    """Base class: any of these means "do not spend"."""


class ApprovalRequired(BudgetError):
    pass


class UnknownEstimate(BudgetError):
    pass


class EstimateExpired(BudgetError):
    pass


class EstimateAlreadyUsed(BudgetError):
    pass


class CapExceeded(BudgetError):
    pass


# ---------------------------------------------------------------- guard


class Headroom(BaseModel):
    """How much may still be spent, per cap."""

    model_config = ConfigDict(frozen=True)
    per_run: float
    month_left: float
    total_left: float

    @property
    def binding(self) -> float:
        return min(self.per_run, self.month_left, self.total_left)


class BudgetGuard:
    """Reads and writes the ledger directory:

    ledger_dir/estimates/{id}.json   one file per estimate
    ledger_dir/used/{id}             marker: this approval already started a run
    ledger_dir/ledger.jsonl          one line per charge: {ts, estimate_id, usd}
    """

    def __init__(
        self,
        config: BudgetConfig,
        ledger_dir: Path | None = None,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self.config = config
        self.dir = ledger_dir or config.ledger_dir
        self.clock = clock

    # ---- estimates

    def save_estimate(self, est: CostEstimate) -> Path:
        path = self.dir / "estimates" / f"{est.estimate_id}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(est.model_dump_json(indent=2), encoding="utf-8")
        return path

    def load_estimate(self, estimate_id: str) -> CostEstimate:
        if "/" in estimate_id or "\\" in estimate_id or estimate_id.startswith("."):
            raise UnknownEstimate(f"not an estimate id: {estimate_id!r}")
        path = self.dir / "estimates" / f"{estimate_id}.json"
        if not path.exists():
            raise UnknownEstimate(f"no estimate {estimate_id!r}; run the --estimate step first")
        return CostEstimate.model_validate_json(path.read_text(encoding="utf-8"))

    # ---- spend so far

    def _charges(self) -> list[tuple[datetime, float]]:
        path = self.dir / "ledger.jsonl"
        if not path.exists():
            return []
        out: list[tuple[datetime, float]] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                out.append((datetime.fromisoformat(rec["ts"]), float(rec["usd"])))
        return out

    def spent_total(self) -> float:
        return sum(usd for _, usd in self._charges())

    def spent_this_month(self) -> float:
        now = self.clock()
        return sum(usd for ts, usd in self._charges() if (ts.year, ts.month) == (now.year, now.month))

    def headroom(self) -> Headroom:
        caps = self.config.caps
        return Headroom(
            per_run=caps.per_run,
            month_left=max(0.0, caps.per_month - self.spent_this_month()),
            total_left=max(0.0, caps.total - self.spent_total()),
        )

    # ---- approval

    def check(self, approve: str | None) -> CostEstimate:
        """Validate an approval without using it. Raises a BudgetError on any problem."""
        if not approve:
            raise ApprovalRequired("refusing to spend: pass --approve <estimate_id> (🛑 Ethan approves)")
        est = self.load_estimate(approve)
        age = self.clock() - est.created_at
        if age > timedelta(hours=self.config.estimate.valid_hours):
            raise EstimateExpired(f"{approve} is {age} old; make a fresh estimate")
        if (self.dir / "used" / approve).exists():
            raise EstimateAlreadyUsed(f"{approve} already started a run; one approval = one run")
        room = self.headroom()
        for name, limit in (
            ("per-run cap", room.per_run),
            ("monthly cap (what's left)", room.month_left),
            ("total cap (what's left)", room.total_left),
        ):
            if est.upper_usd > limit:
                raise CapExceeded(f"upper estimate ${est.upper_usd:,.2f} exceeds {name} ${limit:,.2f}")
        return est

    def start_run(self, approve: str | None) -> RunBudget:
        """Check the approval, mark it used, and return the budget for this run."""
        est = self.check(approve)
        marker = self.dir / "used" / est.estimate_id
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(self.clock().isoformat(), encoding="utf-8")
        limit = min(est.upper_usd, self.headroom().binding)
        return RunBudget(guard=self, estimate=est, limit_usd=limit)


class RunBudget:
    """The spend allowance for one approved run. Call `charge` after every paid batch."""

    def __init__(self, guard: BudgetGuard, estimate: CostEstimate, limit_usd: float) -> None:
        self.guard = guard
        self.estimate = estimate
        self.limit_usd = limit_usd
        self.spent_usd = 0.0

    def can_afford(self, usd: float) -> bool:
        return self.spent_usd + usd <= self.limit_usd

    def charge(self, usd: float) -> None:
        """Record money already spent, then stop the run if it's over the limit."""
        if usd < 0:
            raise ValueError("charges are non-negative")
        path = self.guard.dir / "ledger.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        rec = {"ts": self.guard.clock().isoformat(), "estimate_id": self.estimate.estimate_id, "usd": usd}
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        self.spent_usd += usd
        if self.spent_usd > self.limit_usd:
            raise CapExceeded(
                f"run {self.estimate.estimate_id} spent ${self.spent_usd:,.2f}, over its "
                f"limit ${self.limit_usd:,.2f}; stopping"
            )
