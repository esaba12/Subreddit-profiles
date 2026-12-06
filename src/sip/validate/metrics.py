"""Evaluation metrics (SPEC §9, CLAUDE.md research rule 5).

TODO(Ethan): yours to write first. Comment-level F1 is never the headline: community-level
metrics (bias, interval coverage, error per dollar) are reported alongside it.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


def macro_f1(y_true: IntArray, y_pred: IntArray, labels: IntArray) -> float:
    """Macro-averaged F1 over `labels` (one F1 per class, then the plain mean).

    Per class c: precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2PR/(P+R); define F1 = 0
    when the class never appears in truth or predictions, and say so in the docstring.
    Check against sklearn.metrics.f1_score(average="macro") in the test.
    """
    raise NotImplementedError("TODO(Ethan): macro F1")


def expected_calibration_error(probs: FloatArray, y_true: IntArray, n_bins: int = 15) -> float:
    """ECE: how far predicted confidence is from observed accuracy, averaged over bins.

    Bin rows by max predicted probability; in each bin compare mean confidence to accuracy;
    weight each bin's |gap| by its share of rows.
    """
    raise NotImplementedError("TODO(Ethan): ECE")


def cell_bias(estimates: FloatArray, truths: FloatArray) -> float:
    """Mean signed error (estimate − truth) across audit cells. The sign matters: it says
    whether an estimator systematically pulls communities toward one pole."""
    raise NotImplementedError("TODO(Ethan): community-level bias")


def interval_coverage(lo: FloatArray, hi: FloatArray, truths: FloatArray) -> float:
    """Share of cells whose [lo, hi] interval contains the true value.

    For a 90% interval, valid estimators should land near 0.90 on gold_audit and in the
    semi-synthetic simulation (SPEC §9: target 0.85–0.95).
    """
    raise NotImplementedError("TODO(Ethan): CI coverage")
