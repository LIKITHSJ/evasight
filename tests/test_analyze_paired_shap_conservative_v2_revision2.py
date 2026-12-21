import numpy as np
import pandas as pd
import pytest

from scripts.analyze_paired_shap_conservative_v2_revision2 import contrast, original, output_path


@pytest.mark.parametrize(("groups", "values", "counts"), [
    ([], [], (0, 0)),
    (["evaded"], [1.], (1, 0)),
    (["changed_non_evaded"], [2.], (0, 1)),
    (["evaded", "changed_non_evaded"], [np.nan, 2.], (0, 1)),
    (["evaded", "changed_non_evaded"], [np.nan, np.nan], (0, 0)),
])
def test_unavailable_contrasts(groups, values, counts):
    result = contrast(pd.DataFrame({"group": groups, "metric": values}), "metric")
    assert (result["n_evaded"], result["n_changed_non_evaded"]) == counts
    assert result["pairs"] == 0
    assert np.isnan(result["median_difference"]) and np.isnan(result["cliffs_delta"])
    if counts[0]:
        assert result["evaded_median"] == 1.
    if counts[1]:
        assert result["changed_non_evaded_median"] == 2.


def test_defined_contrast_preserves_v1():
    rows = pd.DataFrame({"group": ["evaded", "changed_non_evaded"], "metric": [1., np.nan]})
    rows.loc[2] = ["changed_non_evaded", 2.]
    assert contrast(rows, "metric") == original.contrast(rows, "metric")


def test_output_directory_guard(tmp_path):
    assert output_path(tmp_path / "new") == (tmp_path / "new").resolve()
    with pytest.raises(FileExistsError):
        output_path(tmp_path)
    with pytest.raises(ValueError):
        output_path(original.SOURCE / "new")
    with pytest.raises(ValueError):
        output_path(original.ROOT / "data" / "new")
