"""Model-agnostic grid-search evasion attack over the two realistic perturbation knobs."""
from __future__ import annotations

import itertools
from collections.abc import Callable

import numpy as np
import pandas as pd

from evasight.attacks.perturb import (
    perturb,
    recompute_derived,
    recompute_derived_conservative,
)
from evasight.attacks.validity import rules

LEVELS = (0.0, 0.25, 0.5, 0.75, 1.0)


class PrimaryExecutionNotApprovedError(RuntimeError):
    """Raised when an attack search is requested without an explicit legacy/sensitivity designation."""


def grid_attack(flows: pd.DataFrame, score_fn: Callable[[pd.DataFrame], np.ndarray],
                eps: float, levels=LEVELS, threshold: float = 0.5, step=None, rules_fn=rules,
                execution_mode: str = "blocked"):
    """Try every (pad, delay) combination and keep, per flow, the valid perturbation with the
    lowest attack score. flows: float64 attack flows with a default RangeIndex.
    score_fn: DataFrame -> attack probability per row (the target model).
    Returns (adversarial_flows, best_score, evaded). A perturbed flow counts only if it breaks
    no validity rule that the original flow satisfied; otherwise the original flow is kept.
    """
    if execution_mode not in {"blocked", "historical", "conservative_sensitivity"}:
        raise ValueError(
            "execution_mode must be 'blocked', 'historical', or 'conservative_sensitivity'"
        )

    try:
        eps_value = float(eps)
    except (TypeError, ValueError) as exc:
        raise ValueError("eps must be a finite real number") from exc
    if not np.isfinite(eps_value) or eps_value < 0.0:
        raise ValueError("eps must be finite and non-negative")

    try:
        threshold_value = float(threshold)
    except (TypeError, ValueError) as exc:
        raise ValueError("threshold must be a finite real number") from exc
    if not np.isfinite(threshold_value) or threshold_value < 0.0 or threshold_value > 1.0:
        raise ValueError("threshold must be finite and in [0, 1]")

    levels_array = np.asarray(levels, dtype=np.float64)
    if levels_array.ndim != 1 or levels_array.size == 0:
        raise ValueError("grid levels must be a non-empty one-dimensional sequence")
    if not np.isfinite(levels_array).all():
        raise ValueError("grid levels must contain only finite values")
    if np.any(levels_array < 0.0) or np.any(levels_array > 1.0):
        raise ValueError("grid levels must be in [0, 1]")

    # Execute only the validated grid values.
    levels = tuple(float(value) for value in levels_array)

    if execution_mode == "conservative_sensitivity" and step is not None:
        raise ValueError(
            "conservative_sensitivity mode rejects custom step functions; "
            "only the built-in perturbation path is supported"
        )

    if execution_mode == "blocked" and step is not None:
        raise PrimaryExecutionNotApprovedError(
            "blocked mode does not permit custom step functions. "
            "Custom transformations require explicit historical designation."
        )

    has_nonzero_grid = any(float(a) != 0.0 or float(b) != 0.0
                           for a, b in itertools.product(levels, levels))
    if execution_mode == "blocked" and (eps_value > 0.0 or has_nonzero_grid):
        raise PrimaryExecutionNotApprovedError(
            "Non-zero attack execution is blocked. Use an explicitly designated "
            "'historical' or 'conservative_sensitivity' mode; neither is primary approval."
        )

    ok0 = pd.DataFrame(rules_fn(flows))
    best = np.asarray(score_fn(flows), dtype=float)
    if best.shape != (len(flows),) or not np.isfinite(best).all():
        raise ValueError("score_fn must return one finite score per flow")
    adv = flows.copy()
    for a_pad, a_delay in itertools.product(levels, levels):
        pad_value = float(a_pad)
        delay_value = float(a_delay)
        if not np.isfinite(pad_value) or pad_value < 0.0 or pad_value > 1.0:
            raise ValueError("grid padding level must be finite and in [0, 1]")
        if not np.isfinite(delay_value) or delay_value < 0.0 or delay_value > 1.0:
            raise ValueError("grid delay level must be finite and in [0, 1]")
        if step is not None:
            cand = step(flows, pad_value, delay_value, eps_value)
        else:
            perturbed = perturb(flows, pad_value, delay_value, eps_value)
            if execution_mode == "conservative_sensitivity":
                cand = recompute_derived_conservative(flows, perturbed)
            else:
                cand = recompute_derived(flows, perturbed)
        if not isinstance(cand, pd.DataFrame) or cand.shape != flows.shape:
            raise ValueError("grid step must return a DataFrame with the original shape")
        if not cand.index.equals(flows.index):
            raise ValueError("grid step must preserve the original row index")
        if not cand.columns.equals(flows.columns):
            raise ValueError("grid step must preserve the original feature order")
        if not np.isfinite(cand.to_numpy(dtype=np.float64)).all():
            raise ValueError("grid step produced non-finite feature values")
        valid = ~(ok0 & ~pd.DataFrame(rules_fn(cand))).any(axis=1).to_numpy()
        s = np.asarray(score_fn(cand), dtype=float)
        if s.shape != (len(flows),) or not np.isfinite(s).all():
            raise ValueError("score_fn must return one finite score per flow")
        better = valid & (s < best)
        best = np.where(better, s, best)
        adv.loc[better] = cand.loc[better]
    return adv, best, best < threshold_value
