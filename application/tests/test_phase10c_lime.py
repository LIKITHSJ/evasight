import json

import numpy as np
import pytest

from application.phase8_worker import summarize
from application.phase10c_lime import empirical_design, measure, weighted_metrics
from application.phase10c_qualify import FREEZE, RESULT, acceptance, bindings, digest


def test_weighted_r2_uses_weighted_holdout_mean():
    y = np.array([0.0, 1.0])
    score, variance, ess = weighted_metrics(y, np.array([0.0, 0.0]), np.array([1.0, 3.0]))
    assert score == pytest.approx(-3)
    assert variance == pytest.approx(0.1875)
    assert ess == pytest.approx(1.6)


@pytest.mark.parametrize("delta", [0, 1e-8])
def test_undefined_and_low_variance_fidelity(delta):
    assert weighted_metrics(np.array([0.5, 0.5 + delta]), np.zeros(2), np.ones(2))[0] is None


def test_independent_empirical_neighborhoods_and_linear_fixture():
    reference = np.random.default_rng(4).uniform(-1, 1, (512, 3))
    anchor = reference[0]
    fit, hold = empirical_design(reference, anchor, 42, True)
    assert len(set(map(tuple, fit[1])) & set(map(tuple, hold[1]))) == 0
    assert sum(np.all(fit[1] == anchor, axis=1)) == 1

    class LinearBundle:
        @staticmethod
        def predict(x):
            return 0.5 + x @ np.array([0.01, -0.03, 0.06])

    attempts = [measure(LinearBundle(), reference, anchor, seed, "empirical-conditioned") for seed in (42, 43, 42)]
    assert all(a["heldout_r2"] > 0.999 for a in attempts)
    assert all(a["anchor_error"] < 1e-4 for a in attempts)
    summary = summarize([attempts], "lime")
    assert summary["rank_comparisons"] == summary["replay_comparisons"] == 1
    assert summary["median_rank"] == pytest.approx(1)
    assert summary["max_replay_error"] == 0


def test_frozen_evidence_and_malformed_records():
    frozen = json.loads(FREEZE.read_bytes())
    result = json.loads(RESULT.read_bytes())
    assert frozen["bindings"] == bindings()
    assert result["freeze_sha256"] == digest(FREEZE)
    attempts = result["attempts"]
    args = frozen["observations"], len(frozen["features"])
    assert acceptance(attempts, *args) == (result["summary"], "experimental")
    attempts[0][1].pop("explained_probability")
    assert acceptance(attempts, *args)[0]["complete_records"] is False
    attempts[0].pop()
    assert acceptance(attempts, *args)[0]["complete_records"] is False
