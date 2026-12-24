"""Bounded development comparisons on original validation flows."""

import json
from time import perf_counter

from .phase8_model import ROOT, rows, trusted


def empirical_surrogate(bundle, pools, anchor, seed, multiplier):
    import numpy as np
    from sklearn.linear_model import Ridge
    from sklearn.metrics import r2_score

    started = perf_counter()
    rng = np.random.default_rng(seed)
    designs = []
    distances = []
    for pool in pools:
        candidates = pool[rng.choice(len(pool), 1024, replace=False)]
        d = np.linalg.norm(candidates - anchor, axis=1)
        nearest = np.argsort(d, kind="stable")[:128]
        designs.append(candidates[nearest])
        distances.append(d[nearest])
    fit, holdout = designs
    bandwidth = float(np.median(distances[0])) * multiplier
    if not np.isfinite(bandwidth) or bandwidth <= 0:
        raise ValueError("Degenerate empirical neighborhood")
    fit_weights, holdout_weights = [np.exp(-0.5 * (d / bandwidth) ** 2) for d in distances]
    fit = np.vstack((anchor, fit))
    fit_weights = np.insert(fit_weights, 0, 1.0)
    output = bundle.predict(fit)
    holdout_output = bundle.predict(holdout)
    surrogate = Ridge(alpha=1).fit(fit, output, sample_weight=fit_weights)
    heldout = None
    center = np.average(holdout_output, weights=holdout_weights)
    if np.average((holdout_output - center) ** 2, weights=holdout_weights) > 1e-12:
        heldout = float(r2_score(holdout_output, surrogate.predict(holdout), sample_weight=holdout_weights))
    anchor_error = abs(float(surrogate.predict(fit[:1])[0] - output[0]))
    return {
        "fitted_r2": float(surrogate.score(fit, output, sample_weight=fit_weights)),
        "heldout_r2": heldout,
        "anchor_error": anchor_error,
        "quality_pass": heldout is not None and heldout >= 0.5 and anchor_error <= 0.05,
        "weights": surrogate.coef_.tolist() if np.isfinite(surrogate.coef_).all() else None,
        "compute_seconds": perf_counter() - started,
    }


def screen(bundle):
    import numpy as np
    import pyarrow.parquet as pq

    from .phase8_worker import explanation, summarize

    release = json.loads((ROOT / "application/phase8_qualification.json").read_text())
    excluded = set(release["development_ids"])
    excluded.update(json.loads(trusted("prior-adaptive").read_text())["validation_ids"])
    previous = json.loads(trusted("prior-final").read_text())["methods"]
    for method in previous.values():
        excluded.update(method["registry"]["development_ids"])
    labels = pq.read_table(trusted("val"), columns=["label"]).column(0).to_numpy()
    rng = np.random.default_rng(90002)
    positions = [
        position
        for label in (0, 1)
        for position in rng.choice(
            np.setdiff1d(np.flatnonzero(labels == label), list(excluded)), 2, replace=False,
        ).tolist()
    ]
    observations = bundle.scale(rows("val", positions, bundle.features))
    train_ids = np.random.default_rng(90003).permutation(4096).tolist()
    train = bundle.scale(rows("train", train_ids, bundle.features))
    pools = np.split(train, 2)
    shap = {
        size: summarize([
            [explanation("shap", 16384, seed, bundle, train[:size], obs) for seed in (42, 43)]
            for obs in observations
        ], "shap")
        for size in (128, 256)
    }
    empirical = {
        multiplier: summarize([
            [empirical_surrogate(bundle, pools, obs, seed, multiplier) for seed in (42, 43)]
            for obs in observations
        ], "lime")
        for multiplier in (0.5, 1.0)
    }
    return {"validation_positions": positions, "shap": shap, "empirical_surrogate": empirical}


if __name__ == "__main__":
    from .phase8_guard import run_worker

    print(json.dumps(run_worker({"operation": "phase9-screen"}, seconds=120, memory=4 * 1024**3), indent=2))
