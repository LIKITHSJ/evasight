import numpy as np
import pandas as pd
import pytest

from scripts.analyze_paired_shap_conservative_v2 import (
    align,
    contrast,
    group_labels,
    metrics,
    require_columns,
)


def test_signed_changes_and_l1_identity():
    result = metrics(np.array([1., 2., 3.]), np.array([-1., 2., 3.]), k=2)
    assert result["maad"] == pytest.approx(2 / 3)
    assert result["absolute_l1"] == 2
    assert result["relative_l1"] == pytest.approx(1 / 3)
    assert result["spearman"] == pytest.approx(1)


def test_floor_and_undefined_rank_are_explicit():
    result = metrics(np.zeros(3), np.ones(3), k=2)
    assert result["denominator_floor"] and result["near_zero_clean_norm"]
    assert result["relative_l1"] == 3e12
    assert result["spearman_undefined"] and np.isnan(result["spearman"])
    assert result["clean_cutoff_tie"] and result["transformed_cutoff_tie"]


def test_rank_ties_and_reproducible_jaccard_sensitivity():
    result = metrics(np.array([1., 1., 2.]), np.array([1., 2., 2.]), k=2)
    assert result["spearman"] == pytest.approx(0.5)
    assert result["clean_cutoff_tie"] and not result["transformed_cutoff_tie"]
    assert result["jaccard_tiebreak_sensitivity"] == pytest.approx(1 / 3)


def test_alignment_rejects_reordering():
    with pytest.raises(ValueError, match="Alignment mismatch"):
        align([1, 2], [2, 1], "row order")


@pytest.mark.parametrize("data, message", [
    ({"id": [1]}, "Missing fields"),
    ({"id": [1, 1], "metric": [0, 1]}, "duplicate identifiers"),
    ({"id": [None], "metric": [1]}, "Missing or duplicate identifiers"),
])
def test_schema_validation(data, message):
    with pytest.raises(ValueError, match=message):
        require_columns(pd.DataFrame(data), ["id", "metric"], ["id"])


def test_invalid_group_flags():
    with pytest.raises(ValueError, match="Invalid group"):
        group_labels([False], [True])
    with pytest.raises(ValueError, match="Boolean"):
        group_labels([0], [0])


def test_contrast_ignores_unchanged_and_reports_ties():
    frame = pd.DataFrame({
        "group": ["evaded", "evaded", "changed_non_evaded", "unchanged"],
        "maad": [2., 3., 2., 100.],
    })
    result = contrast(frame, "maad")
    assert result["median_difference"] == 0.5
    assert result["cliffs_delta"] == 0.5
    assert result["ties"] == 1 and result["pairs"] == 2
