"""Development-only comparison of continuous tabular and empirical LIME."""

import importlib.metadata
import json
from time import perf_counter

import numpy as np
from lime.lime_base import LimeBase
from lime.lime_tabular import LimeTabularExplainer
from sklearn.linear_model import Ridge

from .phase8_model import ROOT, Bundle, rows
from .phase8_worker import SEEDS, background, summarize

SETTINGS = {
    "continuous": (1, 1, False),
    "empirical": (1, 1, False),
    "empirical-conditioned": (0.5, 0.03, True),
    "empirical-broad": (2, 0.03, True),
    "empirical-expanded": (1, 1, True),
    "empirical-expanded-local": (0.35, 0.03, True),
}


def weighted_metrics(actual, predicted, weights):
    variance = float(np.average((actual - np.average(actual, weights=weights)) ** 2, weights=weights))
    ess = float(weights.sum() ** 2 / (weights @ weights))
    r2 = None if variance <= 1e-12 else 1 - float(np.average((actual - predicted) ** 2, weights=weights)) / variance
    return r2, variance, ess


def continuous_design(reference, anchor, seed):
    tabular = LimeTabularExplainer(reference, discretize_continuous=False, random_state=seed)
    design, samples = tabular._LimeTabularExplainer__data_inverse(anchor, 1024)
    design = (design - tabular.scaler.mean_) / tabular.scaler.scale_
    return design, samples, np.linalg.norm(design - design[0], axis=1)


def empirical_design(reference, anchor, seed, conditioned, neighbor_count=4096):
    # Deduplicate in model space and exclude an anchor duplicate before ranking.
    reference = reference[np.any(reference != anchor, axis=1)]
    scale = np.maximum(reference.std(axis=0, dtype=np.float64), 0.1) if conditioned else 1
    centered = (reference.astype(np.float64) - anchor) / scale
    distances = np.linalg.norm(centered, axis=1)
    nearest = np.argsort(distances, kind="stable")[:neighbor_count]
    fit, holdout = np.array_split(np.random.default_rng(seed).permutation(nearest), 2)
    if np.intersect1d(fit, holdout).size or min(len(fit), len(holdout)) < 79:
        raise ValueError("Invalid empirical split")
    return (
        (np.vstack((np.zeros_like(anchor), centered[fit])),
         np.vstack((anchor, reference[fit])), np.r_[0, distances[fit]]),
        (centered[holdout], reference[holdout], distances[holdout]),
    )


def measure(bundle, reference, anchor, seed, candidate):
    started = perf_counter()
    multiplier, alpha, conditioned = SETTINGS[candidate]
    if candidate == "continuous":
        fit = continuous_design(reference, anchor, seed)
        hold = tuple(values[1:] for values in continuous_design(reference, anchor, seed + 10000))
        bandwidth = 0.75 * np.sqrt(anchor.size)
    else:
        neighbor_count = 16384 if candidate.startswith("empirical-expanded") else 4096
        fit, hold = empirical_design(reference, anchor, seed, conditioned, neighbor_count)
        bandwidth = multiplier * float(np.median(fit[2][1:]))
    x, raw_fit, distance = fit
    x_test, raw_test, test_distance = hold

    def kernel(d):
        return np.exp(-0.5 * (d / bandwidth) ** 2)

    y = bundle.predict(raw_fit).astype(np.float64)
    target = float(bundle.predict(anchor[None, :])[0])
    actual = bundle.predict(raw_test).astype(np.float64)
    regressor = Ridge(alpha=alpha, solver="svd")
    lime = LimeBase(kernel, random_state=seed)
    intercept, attribution, fitted_r2, local_prediction = lime.explain_instance_with_data(
        x, np.column_stack((1 - y, y)), distance, 1, anchor.size,
        feature_selection="none", model_regressor=regressor,
    )
    coefficients = np.array([coef for _, coef in sorted(attribution)])
    predicted = intercept + x_test @ coefficients
    heldout_r2, variance, ess = weighted_metrics(actual, predicted, kernel(test_distance))
    w = kernel(distance)
    singular = np.linalg.svd((x - np.average(x, axis=0, weights=w)) * np.sqrt(w[:, None]), compute_uv=False)
    anchor_error = abs(float(local_prediction[0]) - target)
    return {
        "seed": seed, "weights": coefficients.tolist(), "explained_probability": target,
        "surrogate_anchor": float(local_prediction[0]), "fitted_r2": float(fitted_r2),
        "heldout_r2": heldout_r2, "anchor_error": anchor_error,
        "fit_ess": float(w.sum() ** 2 / (w @ w)), "holdout_ess": ess,
        "holdout_variance": variance, "bandwidth": float(bandwidth),
        "weighted_design_rank": int(np.count_nonzero(singular > singular[0] * max(x.shape) * np.finfo(float).eps)),
        "ridge_condition": float((singular[0] ** 2 + alpha) / (singular[-1] ** 2 + alpha)),
        "quality_pass": heldout_r2 is not None and heldout_r2 >= 0.5 and anchor_error <= 0.05,
        "compute_seconds": perf_counter() - started,
    }


def develop(candidate):
    import pyarrow.parquet as pq

    from .phase8_model import trusted
    from .phase10b_shap import pick_originals

    if importlib.metadata.version("lime") != "0.2.0.1":
        raise ValueError("Unexpected LIME version")
    prior = json.loads((ROOT / "docs/audit/phase10b_development.json").read_bytes())
    exclusions = prior["prior_validation_positions"] | {"phase10b": prior["observations"]}
    labels = pq.read_table(trusted("val"), columns=["label"]).column(0).to_numpy()
    positions = pick_originals(labels, set().union(*exclusions.values()), 100301, 3)
    bundle = Bundle()
    if candidate == "continuous":
        reference, train_ids = background(bundle)
    else:
        count = pq.ParquetFile(trusted("train")).metadata.num_rows
        train_ids = sorted(np.random.default_rng(100302).choice(count, 65536, replace=False).tolist())
        reference = np.unique(bundle.scale(rows("train", train_ids, bundle.features)), axis=0)
    observations = bundle.scale(rows("val", positions, bundle.features))
    attempts = [
        [measure(bundle, reference, anchor, seed, candidate) for seed in SEEDS]
        for anchor in observations
    ]
    return {
        "candidate": candidate, "positions": positions, "validation_exclusions": exclusions,
        "features": bundle.features, "training_sample_count": len(train_ids),
        "training_unique_count": len(reference), "attempts": attempts,
        "summary": summarize(attempts, "lime"),
    }


def peak_working_set():
    import ctypes
    from ctypes import wintypes

    from scripts.run_phase6_guarded_diagnostics import ProcessMemory

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    counters = ProcessMemory()
    counters.size = ctypes.sizeof(counters)
    if not ctypes.WinDLL("psapi").GetProcessMemoryInfo(
        wintypes.HANDLE(kernel.GetCurrentProcess()), ctypes.byref(counters), counters.size,
    ):
        raise OSError("Could not read peak working set")
    return counters.peak_working_set


if __name__ == "__main__":
    import sys

    candidate = sys.argv[1]
    started = perf_counter()
    record = develop(candidate)
    record["wall_seconds"] = perf_counter() - started
    record["peak_working_set_bytes"] = peak_working_set()
    output = ROOT / "docs/audit" / f"phase10c_development_{candidate}.json"
    with output.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(record["summary"], indent=2))
