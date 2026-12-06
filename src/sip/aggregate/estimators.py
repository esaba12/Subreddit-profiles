"""Community-level estimators: the scientific core (SPEC §7.1, RESEARCH_PLAN C1).

TODO(Ethan): these are yours to write first, for learning. Each function has a stub that
raises NotImplementedError and a docstring that says what it must do. Write the test for
each one before the code (tests/aggregate/: start with the "known truth" checks below).

Shared conventions
------------------
- Stance is on the -2..+2 scale; "on-topic" comments only (relevance is handled upstream).
- `preds` are the student's predictions for every comment in the cell: either a 1-D array
  of expected stance E[y|x] (PCC style), or an (n, 5) array of class probabilities over
  [-2, -1, 0, +1, +2] (columns in that order) when a function says so.
- Gold rows come from `sip sample` and carry an inclusion probability `incl_prob`
  (CLAUDE.md research rule 3). Weight gold rows by 1 / incl_prob (Horvitz–Thompson) so a
  stratified, oversampled gold set still estimates the population it was drawn from.
- Every estimator returns an `Estimate` with a point estimate and a (1 - alpha) interval.
  An estimator that can't produce a valid interval must say so (lo = hi = nan), never
  invent one.

Sources: docs/research/02-llm-annotation-distillation-inference.md (Angelopoulos et al.
2023 for PPI; Angelopoulos, Duchi & Zrnic for PPI++; Fisch et al. 2024 for stratified PPI;
Forman 2008 for adjusted counts). Check every formula against the paper, not this file.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
STANCE_VALUES: FloatArray = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])


@dataclass(frozen=True)
class Estimate:
    """A cell estimate with its interval and enough bookkeeping to audit it later."""

    mean: float
    lo: float
    hi: float
    method: str
    n_unlabeled: int
    n_gold: int = 0


def classify_and_count(class_probs: FloatArray) -> Estimate:
    """CC: mean stance of the argmax class per comment.

    Input: (n, 5) class probabilities. Take argmax per row, map to STANCE_VALUES, average.
    Biased under label shift (that's the point of having it as a baseline). Interval: report
    nan, or a naive normal interval clearly marked as ignoring classifier error.

    Test idea: if every row puts all mass on +1, the estimate is exactly 1.0.
    """
    raise NotImplementedError("TODO(Ethan): classify-and-count baseline")


def probabilistic_classify_and_count(expected_stance: FloatArray) -> Estimate:
    """PCC: mean of E[y|x_i] across comments in the cell.

    Input: 1-D array of expected stance per comment. Uses the probabilities instead of
    throwing them away at argmax, so it's better calibrated than CC, but still biased when
    the student's errors differ by community.
    """
    raise NotImplementedError("TODO(Ethan): PCC baseline")


def ppi_mean(
    preds_unlabeled: FloatArray,
    preds_gold: FloatArray,
    y_gold: FloatArray,
    incl_prob_gold: FloatArray | None = None,
    alpha: float = 0.1,
) -> Estimate:
    """Prediction-powered inference for a mean (Angelopoulos et al. 2023).

    Idea in one line: average the model on everything, then subtract the model's average
    mistake as measured on the gold set.

        θ̂ = mean(f(X̃_unlabeled)) − mean_gold(f(X_i) − Y_i)

    The second term is the "rectifier". The interval adds the two variances:
        se² = var(f(X̃)) / N  +  var(f(X_i) − Y_i) / n
    and the (1 − alpha) interval is θ̂ ± z_{1−alpha/2} · se.

    With `incl_prob_gold`, the rectifier mean (and its variance) must be the weighted
    (Horvitz–Thompson / Hájek) version with weights 1 / incl_prob.

    Tests to write first:
      - perfect model (f == y on gold): θ̂ equals mean(f on unlabeled), rectifier is 0.
      - model with a constant bias b: θ̂ removes b exactly.
      - simulation: over many draws, the 90% interval covers the true mean ~90% of the time.
    """
    raise NotImplementedError("TODO(Ethan): PPI mean estimator")


def ppi_plus_plus_mean(
    preds_unlabeled: FloatArray,
    preds_gold: FloatArray,
    y_gold: FloatArray,
    incl_prob_gold: FloatArray | None = None,
    alpha: float = 0.1,
) -> Estimate:
    """PPI++ with power tuning (Angelopoulos, Duchi & Zrnic, arXiv:2311.01453).

    Same as PPI but the model's contribution is scaled by λ, chosen from the data to
    minimise variance:
        θ̂_λ = mean_gold(Y) + λ · (mean(f(X̃_unlabeled)) − mean_gold(f(X)))
    λ = 0 is "ignore the model, use gold only"; λ = 1 is plain PPI. The tuned λ makes the
    estimator never (asymptotically) worse than gold-only. Derive the optimal λ for the mean
    from the paper and write it here with the equation number you used.
    """
    raise NotImplementedError("TODO(Ethan): PPI++ with power tuning")


def stratified_ppi_mean(
    strata_unlabeled: NDArray[np.str_],
    preds_unlabeled: FloatArray,
    strata_gold: NDArray[np.str_],
    preds_gold: FloatArray,
    y_gold: FloatArray,
    incl_prob_gold: FloatArray | None = None,
    alpha: float = 0.1,
) -> Estimate:
    """Stratified PPI (Fisch et al., NeurIPS 2024).

    Run PPI (or PPI++) separately within each stratum (e.g. community cluster × LLM
    confidence decile), then combine the per-stratum estimates weighted by each stratum's
    share of the unlabeled population. Variances add with squared weights. A stratum with
    fewer than ~2 gold rows can't estimate its rectifier variance: decide (and document)
    whether to merge it with a neighbour or fail.
    """
    raise NotImplementedError("TODO(Ethan): stratified PPI")


def cascaded_ppi(*args: object, **kwargs: object) -> Estimate:
    """Cascaded multi-group PPI: our method (SPEC §7.1 item 5, RESEARCH_PLAN C1).

    Two rectification layers:
      1. Humans rectify the LLM within community clusters (gold_infer, per cluster).
      2. LLM labels rectify the student within each subreddit (many cheap LLM labels).
    The cell estimate is the student mean, corrected by (student − LLM) within the subreddit,
    corrected again by (LLM − human) within the subreddit's cluster. Variance has a term per
    layer. Sparse cells shrink via prediction-powered smoothing / multi-task PPI.

    Relies on the transport assumption (LLM–human error is stable within a cluster); that's
    tested on gold_audit, never tuned on it. Pin down the signature once the sample and
    label tables exist (Phases 2–3).
    """
    raise NotImplementedError("TODO(Ethan): cascaded multi-group PPI")
