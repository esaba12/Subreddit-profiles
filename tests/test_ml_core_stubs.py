"""The ML core is stubbed for Ethan to write. These tests flip once he implements them.

When you implement a function, delete its entry here and write real tests for it.
"""

import numpy as np
import pytest

from sip.aggregate import estimators
from sip.validate import metrics


def test_estimator_stubs_are_still_stubs() -> None:
    probs = np.full((4, 5), 0.2)
    with pytest.raises(NotImplementedError):
        estimators.classify_and_count(probs)
    with pytest.raises(NotImplementedError):
        estimators.ppi_mean(np.zeros(3), np.zeros(2), np.zeros(2))


def test_metric_stubs_are_still_stubs() -> None:
    with pytest.raises(NotImplementedError):
        metrics.interval_coverage(np.zeros(2), np.ones(2), np.zeros(2))
