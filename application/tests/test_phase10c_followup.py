import json

import numpy as np
import pytest

from application.phase8_model import ROOT
from application.phase10c_followup import fit_lime, gate, record_path
from application.phase10c_release import FREEZE_DIGEST, bound_bytes, qualified_lime


def test_anchor_weight_is_part_of_free_intercept_fit():
    x = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]])
    data = {
        "x": x, "y": np.array([0.9, 0.5, 0.6, 0.3, 0.2]),
        "hold_x": x[1:], "hold_y": np.array([0.5, 0.6, 0.3, 0.2]),
        "fit_distance": np.array([0.0, 1, 1, 1, 1]), "hold_distance": np.ones(4),
        "fit_digest": "fixture-fit", "hold_digest": "fixture-hold", "bandwidth": 2.0,
    }
    baseline = fit_lime(data, 0.0, 42, 7)
    adjusted = fit_lime(data, 0.25, 42, 7)
    assert adjusted["anchor_share"] == pytest.approx(0.25)
    assert adjusted["surrogate_anchor"] == pytest.approx(0.525)
    assert adjusted["surrogate_anchor"] == adjusted["intercept"]
    assert 0 < adjusted["anchor_error"] < baseline["anchor_error"]
    assert adjusted["hold_weight_sum"] == baseline["hold_weight_sum"]


def test_bound_release_and_independent_qualification_arithmetic(tmp_path):
    frozen = qualified_lime(ROOT)
    result = json.loads(record_path("qualification").read_bytes())
    evidence = result["methods"][str(frozen["selected"])]
    measurements = evidence["attempts"]
    assert gate(measurements, frozen["positions"], len(frozen["features"]), frozen["selected"])["accepted"]
    for case in measurements:
        for row in case:
            assert row["heldout_r2"] == pytest.approx(1 - row["heldout_rss"] / row["heldout_tss"])
            assert row["fit_ess"] == pytest.approx(row["fit_weight_sum"] ** 2 / row["fit_weight_square_sum"])
            assert row["holdout_ess"] == pytest.approx(row["hold_weight_sum"] ** 2 / row["hold_weight_square_sum"])
            assert row["anchor_error"] == pytest.approx(abs(row["surrogate_anchor"] - row["explained_probability"]))
            assert row["fit_membership_sha256"] != row["hold_membership_sha256"]
    assert set(frozen["positions"]).isdisjoint(set().union(*frozen["exclusions"].values()))
    invalid = tmp_path / "freeze.json"
    invalid.write_bytes(record_path("freeze").read_bytes() + b" ")
    with pytest.raises(ValueError, match="digest"):
        bound_bytes(invalid, FREEZE_DIGEST)
