import pytest

from application.phase8_worker import qualification_summary, summarize


def attempt(seed, **changes):
    return {"seed": seed, "weights": [1.0, 2.0, 3.0], "residual": 0.01,
            "quality_pass": True, "compute_seconds": 0.1, "base_value": 0.2,
            "explained_probability": 0.3, "setting": 4096, **changes}


@pytest.mark.parametrize("changes", [
    {"weights": None}, {"weights": [1.0, 2.0, float("nan")]}, {"residual": float("inf")},
])
def test_missing_or_invalid_replay_counts_as_numerical_failure(changes):
    cases = [[attempt(42), attempt(43), attempt(42)] for _ in range(5)]
    cases.append([attempt(42), attempt(43), attempt(42, **changes)])
    assert summarize(cases, "shap")["numeric_failures"] == 1


@pytest.fixture
def cohort():
    return [[attempt(seed, observation=pos) for seed in (42, 43, 42)] for pos in range(6)]


def test_complete_cohort_qualifies(cohort):
    result, state = qualification_summary(cohort, "shap", list(range(6)), 3, setting=4096)
    assert state == "qualified"
    assert result["rank_comparisons"] == result["replay_comparisons"] == 6
    assert result["undefined_rank_comparisons"] == 0


@pytest.mark.parametrize("change", [
    {"setting": 1024}, {"residual": False}, None, {"residual": 10**400},
], ids=["different-replay-setting", "boolean-residual", "null-record", "integer-overflow"])
def test_malformed_replay_fails_closed(cohort, change):
    if change is None:
        cohort[-1][2] = None
    else:
        cohort[-1][2].update(change)
    assert qualification_summary(cohort, "shap", list(range(6)), 3, setting=4096)[1] == "disabled"


def test_consistent_but_unselected_setting_cannot_qualify(cohort):
    for case in cohort:
        for entry in case:
            entry["setting"] = 1024
    assert qualification_summary(cohort, "shap", list(range(6)), 3, setting=4096)[1] == "disabled"


@pytest.mark.parametrize(("index", "change"), [
    (None, None),
    (2, {"weights": None}),
    (2, {"seed": 43}),
    (2, {"observation": 0}),
    (2, {"weights": [1.0, 2.0], "quality_pass": True}),
    (2, {"residual": float("nan")}),
    (2, {"residual": "0.01"}),
    (2, {"weights": ["1", "2", "3"]}),
    (1, {"weights": [2.0, 2.0, 2.0]}),
])
def test_incomplete_cohort_cannot_qualify(cohort, index, change):
    if index is None:
        cohort[-1].pop()
    else:
        cohort[-1][index].update(change)
    result, state = qualification_summary(cohort, "shap", list(range(6)), 3, setting=4096)
    assert state == "disabled"
    assert result["replay_comparisons"] <= 6
    assert result["rank_comparisons"] <= 6
    if index == 1:
        assert result["undefined_rank_comparisons"] == 1


@pytest.mark.parametrize(("index", "change"), [
    (0, {"residual": 0.021}),
    (1, {"weights": [3.0, 2.0, 1.0]}),
    (2, {"weights": [1.0, 2.0, 3.001]}),
    (2, {"quality_pass": False}),
])
def test_frozen_quality_thresholds(cohort, index, change):
    for case in cohort:
        case[index].update(change)
    _, state = qualification_summary(cohort, "shap", list(range(6)), 3, setting=4096)
    assert state == "experimental"


def test_lime_requires_finite_fitted_and_heldout_quality(cohort):
    for case in cohort:
        for entry in case:
            entry.update(setting=1.0, fitted_r2=0.8, heldout_r2=0.5, anchor_error=0.05)
    assert qualification_summary(cohort, "lime", list(range(6)), 3, setting=1.0)[1] == "qualified"
    cohort[-1][2]["fitted_r2"] = float("inf")
    assert qualification_summary(cohort, "lime", list(range(6)), 3, setting=1.0)[1] == "disabled"
