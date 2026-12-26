import numpy as np
import pytest

from scripts.audit_phase10d_operational import screening


def test_screening_counts_directions_at_identical_budgets():
    labels = np.zeros(100, dtype=int)
    labels[0] = 1
    calibrated = np.zeros(100)
    calibrated[:2] = (0.49, 0.51)
    raw = np.zeros(100)
    raw[:2] = (0.50, 0.49)
    result = screening(raw, calibrated, labels)
    assert result["false_negative"] == result["false_positive"] == 1
    first = result["ranking_results"]["raw_margin"][0]
    assert first["reviewed"] == first["errors_found"] == first["false_negative_found"] == 1
    assert first["false_positive_found"] == 0
    assert first["recall"] == 0.5


def test_perfect_classification_has_undefined_failure_recall():
    result = screening([0, 1], [0, 1], [0, 1])
    assert result["ranking_results"]["random"][0]["recall"] is None


@pytest.mark.parametrize("raw,calibrated,labels", [
    ([np.nan], [0.1], [0]), ([0.1], [1.1], [0]), ([0.1], [0.1], [2]),
    ([0.1, 0.2], [0.1], [0]), ([], [], []),
])
def test_invalid_inputs_are_rejected(raw, calibrated, labels):
    with pytest.raises(ValueError):
        screening(raw, calibrated, labels)
