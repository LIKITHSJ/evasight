from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch

from evasight.attacks.perturb import (
    CANON,
    canon,
    perturb,
    recompute_derived,
    recompute_derived_conservative,
)
from evasight.attacks.search import (
    PrimaryExecutionNotApprovedError,
    grid_attack,
)


def test_nonzero_grid_is_blocked_by_default():
    flows = pd.DataFrame({"value": [1.0]})

    with pytest.raises(PrimaryExecutionNotApprovedError):
        grid_attack(
            flows,
            lambda frame: np.zeros(len(frame)),
            eps=0.1,
            levels=(0.25,),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
        )


def test_nonzero_grid_is_blocked_in_conservative_primary_mode():
    flows = pd.DataFrame({"value": [1.0]})

    with pytest.raises(PrimaryExecutionNotApprovedError):
        grid_attack(
            flows,
            lambda frame: np.zeros(len(frame)),
            eps=0.1,
            levels=(0.25,),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
            execution_mode="blocked",
        )


def test_historical_mode_remains_explicit():
    flows = pd.DataFrame({"value": [1.0]})

    adv, score, evaded = grid_attack(
        flows,
        lambda frame: np.zeros(len(frame)),
        eps=0.0,
        levels=(0.0,),
        rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
        execution_mode="historical",
        step=lambda frame, pad, delay, eps: frame.copy(),
    )
    pd.testing.assert_frame_equal(adv, flows)
    np.testing.assert_array_equal(score, np.zeros(1))
    np.testing.assert_array_equal(evaded, np.array([True]))


def test_original_pilot_zero_action_preserves_all_79_mlp_inputs():
    root = Path(__file__).resolve().parents[1]

    pilot_path = (
        root
        / "artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot"
        / "cic2017_mlp_attack_pilot_clean.parquet"
    )
    test_path = root / "data/processed/cic_ids2017_improved/test.parquet"
    checkpoint_path = (
        root / "artifacts/mlp_full_models/mlp_cic2017_improved.pt"
    )

    required = (pilot_path, test_path, checkpoint_path)
    missing = [
        str(path.relative_to(root))
        for path in required
        if not path.exists()
    ]

    if missing:
        pytest.skip(
            "Required local pilot artifacts not available: "
            + ", ".join(missing)
        )

    pilot = pd.read_parquet(pilot_path)
    test = pd.read_parquet(test_path)

    clean = canon(
        test.iloc[pilot["test_row_index"].to_numpy()]
        .drop(columns=["label", "attack_cat"], errors="ignore")
    ).astype("float64")
    original = clean.copy(deep=True)

    transformed = recompute_derived(
        clean,
        perturb(clean, 0.0, 0.0, 1.0),
    )
    pd.testing.assert_frame_equal(transformed, original)

    transformed_conservative = recompute_derived_conservative(
        clean,
        perturb(clean, 0.0, 0.0, 1.0),
    )
    pd.testing.assert_frame_equal(transformed_conservative, original)

    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=False,
    )
    canonical_mlp = [
        CANON.get(name, name)
        for name in checkpoint["numeric_features"]
    ]
    assert len(canonical_mlp) == 79
    assert len(set(canonical_mlp)) == 79
    assert all(name in clean.columns for name in canonical_mlp)


def test_conservative_grid_zero_action_is_exact():
    flows = pd.DataFrame({"value": [1.0]})
    adv, score, evaded = grid_attack(
        flows,
        lambda frame: np.zeros(len(frame)),
        eps=0.0,
        levels=(0.0,),
        rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
        execution_mode="conservative_sensitivity",
    )
    pd.testing.assert_frame_equal(adv, flows)
    np.testing.assert_array_equal(score, np.zeros(1))
    np.testing.assert_array_equal(evaded, np.array([True]))


@pytest.mark.parametrize("eps", [-0.1, np.nan, np.inf, -np.inf])
def test_grid_rejects_invalid_eps(eps):
    flows = pd.DataFrame({"value": [1.0]})
    with pytest.raises(ValueError):
        grid_attack(
            flows,
            lambda frame: np.zeros(len(frame)),
            eps=eps,
            levels=(0.0,),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
        )


@pytest.mark.parametrize("levels", [(-0.1,), (1.1,), (np.nan,), (np.inf,), ()])
def test_grid_rejects_invalid_grid_levels(levels):
    flows = pd.DataFrame({"value": [1.0]})
    with pytest.raises(ValueError):
        grid_attack(
            flows,
            lambda frame: np.zeros(len(frame)),
            eps=0.0,
            levels=levels,
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
        )


def test_conservative_mode_rejects_custom_step():
    flows = pd.DataFrame({"value": [1.0]})
    with pytest.raises(ValueError, match="rejects custom step"):
        grid_attack(
            flows,
            lambda frame: np.zeros(len(frame)),
            eps=0.1,
            levels=(0.0, 0.25),
            step=lambda frame, pad, delay, eps: frame.copy(),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
            execution_mode="conservative_sensitivity",
        )


def test_blocked_mode_rejects_custom_step_at_zero_grid():
    flows = pd.DataFrame({"value": [1.0]})

    with pytest.raises(PrimaryExecutionNotApprovedError):
        grid_attack(
            flows,
            lambda frame: np.zeros(len(frame)),
            eps=0.0,
            levels=(0.0,),
            step=lambda frame, pad, delay, eps: frame.copy(),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
            execution_mode="blocked",
        )


@pytest.mark.parametrize(
    "bad_scores",
    [
        np.array([0.0, 0.0]),
        np.array([np.nan]),
        np.array([np.inf]),
        np.array([[0.0]]),
    ],
)
def test_grid_rejects_invalid_initial_scores(bad_scores):
    flows = pd.DataFrame({"value": [1.0]})

    with pytest.raises(ValueError, match="score_fn"):
        grid_attack(
            flows,
            lambda frame: bad_scores,
            eps=0.0,
            levels=(0.0,),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
        )


@pytest.mark.parametrize(
    "bad_scores",
    [
        np.array([0.0, 0.0]),
        np.array([np.nan]),
        np.array([np.inf]),
        np.array([[0.0]]),
    ],
)
def test_grid_rejects_invalid_candidate_scores(bad_scores):
    flows = pd.DataFrame({"value": [1.0]})
    calls = {"count": 0}

    def score_fn(frame):
        calls["count"] += 1
        if calls["count"] == 1:
            return np.array([0.5])
        return bad_scores

    with pytest.raises(ValueError, match="score_fn"):
        grid_attack(
            flows,
            score_fn,
            eps=0.0,
            levels=(0.0,),
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
            execution_mode="historical",
        )


@pytest.mark.parametrize(
    ("invalid_kind", "message"),
    [
        ("shape", "original shape"),
        ("index", "original row index"),
        ("column_order", "original feature order"),
    ],
)
def test_grid_rejects_invalid_candidate_dataframe(invalid_kind, message):
    flows = pd.DataFrame({"value": [1.0], "other": [2.0]})

    def bad_step(frame, pad, delay, eps):
        result = frame.copy()

        if invalid_kind == "shape":
            return result.iloc[:-1].copy()

        if invalid_kind == "index":
            result.index = pd.Index([99])
            return result

        if invalid_kind == "column_order":
            return result.loc[:, ["other", "value"]]

        raise AssertionError("Unexpected invalid_kind")

    with pytest.raises(ValueError, match=message):
        grid_attack(
            flows,
            lambda frame: np.full(len(frame), 0.5),
            eps=0.0,
            levels=(0.0,),
            step=bad_step,
            rules_fn=lambda frame: {"valid": np.ones(len(frame), dtype=bool)},
            execution_mode="historical",
        )
