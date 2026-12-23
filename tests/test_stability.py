import numpy as np
import pandas as pd
import pytest

from evasight.eval.stability import (
    SCORE,
    SHAP,
    incremental,
    instability,
    match,
    matched_auc,
    threshold_at_fpr,
)

W = np.array([1.0, -2.0, 0.5, 0.0])
NONE = np.zeros(4, bool)  # no whole-number columns


def linear(X):  # exact SHAP of a linear model with a zero background
    return np.c_[X * W, np.zeros(len(X))]


def test_no_noise_means_no_instability():
    X = np.random.default_rng(0).normal(size=(20, 4))
    d = instability(X, linear, np.ones(4, bool), NONE, sigma=0.0, copies=3, k=2)
    np.testing.assert_allclose(d["margin"], X @ W)
    np.testing.assert_allclose(d[["margin_sd", "shap_l1", "shap_rank", "shap_top10"]], 0, atol=1e-12)


def test_linear_l1_matches_theory_and_fixed_columns_stay():
    X = np.full((4000, 4), 0.5)
    d = instability(X, linear, np.array([True, False, False, False]), NONE, sigma=0.1, copies=5, k=2)
    # only feature 0 moves: E|0.5 * 0.1 * N| = 0.05 * sqrt(2 / pi)
    assert d["shap_l1"].mean() == pytest.approx(0.05 * np.sqrt(2 / np.pi), rel=0.02)


def test_same_noise_for_paired_calls():
    X = np.random.default_rng(1).normal(size=(10, 4))
    a, b = (instability(X, linear, np.ones(4, bool), NONE, copies=4, k=2, seed=3) for _ in range(2))
    pd.testing.assert_frame_equal(a, b)


def test_match_is_one_to_one_within_caliper():
    rng = np.random.default_rng(0)
    a, b = rng.normal(0, 1, 300), rng.normal(0.5, 1, 900)
    i, j = match(a, b, 0.05)
    assert len(set(i)) == len(i) and len(set(j)) == len(j) > 200
    assert np.abs(a[i] - b[j]).max() <= 0.05


def _frame(n, shift, rng):
    d = pd.DataFrame(rng.normal(size=(n, 6)), columns=SCORE + SHAP)
    d["shap_l1"] += shift
    return d


def test_incremental_finds_a_real_gain_and_no_false_one():
    rng = np.random.default_rng(0)
    neg = _frame(1500, 0, rng)
    real = incremental(_frame(500, 1.0, rng), neg, boot=200)
    none = incremental(_frame(500, 0.0, rng), neg, boot=200)
    assert real["gain_over_score_jitter_ci"][0] > 0.1
    assert none["gain_over_score_jitter_ci"][0] < 0.03
    assert matched_auc(np.arange(50.0) + 100, np.arange(50.0), boot=50)["auc"] == 1.0


def test_threshold_keeps_fpr_below_target_with_ties():
    s = np.r_[np.zeros(900), np.full(50, 0.2), np.full(40, 0.6), np.full(10, 0.9)]
    t = threshold_at_fpr(s, 0.01)
    assert t == 0.9 and (s >= t).mean() <= 0.01
    assert threshold_at_fpr(s, 0.05) == 0.6
    assert (s >= threshold_at_fpr(s, 0.001)).mean() == 0
