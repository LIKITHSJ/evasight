"""Phase 10C development and qualification for anchor-weighted empirical LIME."""

import hashlib
import importlib.metadata
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pyarrow.parquet as pq
from lime.lime_base import LimeBase
from sklearn.linear_model import Ridge

from .phase8_model import INPUTS, ROOT, Bundle, rows, trusted
from .phase8_worker import SEEDS, passes_quality, qualification_record, summarize
from .phase10b_shap import pick_originals
from .phase10c_lime import peak_working_set
from .phase10c_qualify import digest, write

AUDIT = ROOT / "docs/audit"
PREFIX = "phase10c_followup_v1"
SHARES = (0.0, 0.005, 0.02, 0.08, 0.25)
ALPHA = 0.03
HISTORICAL = AUDIT / "phase10c_development_empirical-expanded-local.json"


def record_path(stage):
    return AUDIT / f"{PREFIX}_{stage}.json"


def read(path):
    return json.loads(path.read_bytes())


def reference(bundle):
    count = pq.ParquetFile(trusted("train")).metadata.num_rows
    sampled = sorted(np.random.default_rng(100302).choice(count, 65536, replace=False).tolist())
    data, indices = np.unique(bundle.scale(rows("train", sampled, bundle.features)), axis=0, return_index=True)
    return data, np.asarray(sampled)[indices]


def members(ids):
    return hashlib.sha256(np.asarray(ids, dtype="<i8").tobytes()).hexdigest()


def neighborhood(bundle, data, ids, anchor, seed):
    eligible = np.any(data != anchor, axis=1)
    data = data[eligible]
    ids = ids[eligible]
    centered = (data.astype(np.float64) - anchor) / np.maximum(data.std(axis=0, dtype=np.float64), 0.1)
    distances = np.linalg.norm(centered, axis=1)
    nearest = np.argsort(distances, kind="stable")[:16384]
    if len(nearest) != 16384:
        raise ValueError("Insufficient eligible training support")
    fit, hold = np.split(np.random.default_rng(seed).permutation(nearest), 2)
    bandwidth = 0.35 * float(np.median(distances[fit]))
    return {
        "x": np.vstack((np.zeros(anchor.size), centered[fit])),
        "y": bundle.predict(np.vstack((anchor, data[fit]))).astype(np.float64),
        "hold_x": centered[hold], "hold_y": bundle.predict(data[hold]).astype(np.float64),
        "fit_distance": np.r_[0, distances[fit]], "hold_distance": distances[hold],
        "fit_digest": members(ids[fit]), "hold_digest": members(ids[hold]),
        "bandwidth": bandwidth,
    }


def fit_lime(data, share, seed, observation):
    x, y = data["x"], data["y"]
    hold_y = data["hold_y"]

    def kernel(distance):
        return np.exp(-0.5 * (distance / data["bandwidth"]) ** 2)

    def fit_kernel(distance):
        weights = kernel(distance)
        if share:
            weights[0] = share * weights[1:].sum() / (1 - share)
        return weights

    fit_distance, hold_distance = data["fit_distance"], data["hold_distance"]
    model = LimeBase(fit_kernel, random_state=seed)
    intercept, terms, fitted_r2, anchor = model.explain_instance_with_data(
        x, np.column_stack((1 - y, y)), fit_distance, 1, x.shape[1],
        feature_selection="none", model_regressor=Ridge(alpha=ALPHA, solver="svd"),
    )
    coefficients = np.array([value for _, value in sorted(terms)])
    pred = intercept + data["hold_x"] @ coefficients
    w, h = fit_kernel(fit_distance), kernel(hold_distance)
    fit_mass, hold_mass = float(w.sum()), float(h.sum())
    rss = float(h @ (hold_y - pred) ** 2)
    tss = float(h @ (hold_y - np.average(hold_y, weights=h)) ** 2)
    variance = tss / hold_mass
    r2 = 1 - rss / tss if variance > 1e-12 else None
    anchor_prediction = float(anchor[0])
    residual = anchor_prediction - float(y[0])
    singular = np.linalg.svd((x - np.average(x, axis=0, weights=w)) * np.sqrt(w[:, None]), compute_uv=False)
    return {
        "seed": seed, "observation": observation, "setting": share, "weights": coefficients.tolist(),
        "explained_probability": float(y[0]), "surrogate_anchor": anchor_prediction,
        "intercept": float(intercept), "signed_anchor_residual": residual, "anchor_error": abs(residual),
        "fitted_r2": float(fitted_r2), "heldout_r2": r2, "heldout_rss": rss, "heldout_tss": tss,
        "fit_weight_sum": fit_mass, "hold_weight_sum": hold_mass,
        "fit_weight_square_sum": float(w @ w), "hold_weight_square_sum": float(h @ h),
        "anchor_weight": float(w[0]), "anchor_share": float(w[0]) / fit_mass,
        "fit_ess": fit_mass**2 / float(w @ w), "holdout_ess": hold_mass**2 / float(h @ h),
        "holdout_variance": variance, "fit_variance": float(np.average((y - np.average(y, weights=w)) ** 2, weights=w)),
        "rank": int(np.count_nonzero(singular > singular[0] * max(x.shape) * np.finfo(float).eps)),
        "ridge_condition": float((singular[0]**2 + ALPHA) / (singular[-1]**2 + ALPHA)),
        "bandwidth": data["bandwidth"], "fit_count": len(w), "hold_count": len(h),
        "fit_distance_quantiles": np.quantile(fit_distance[1:], [0, .25, .5, .75, 1]).tolist(),
        "hold_distance_quantiles": np.quantile(hold_distance, [0, .25, .5, .75, 1]).tolist(),
        "fit_membership_sha256": data["fit_digest"], "hold_membership_sha256": data["hold_digest"],
        "quality_pass": r2 is not None and r2 >= 0.5 and abs(residual) <= 0.05,
    }


def gate(attempts, positions, width, share):
    summary = summarize(attempts, "lime")
    complete = (
        len(attempts) == len(positions) == len(set(positions)) == 6
        and all(len(case) == 3 and all(
            qualification_record(record, "lime", position, seed, width, share)
            for record, seed in zip(case, SEEDS, strict=True)
        ) for case, position in zip(attempts, positions, strict=True))
    )
    summary["complete_records"] = complete
    summary["accepted"] = (
        complete and summary["passes"] == 12 and summary["numeric_failures"] == 0
        and summary["replay_comparisons"] == summary["rank_comparisons"] == 6
        and summary["max_replay_error"] <= 1e-7 and summary["median_rank"] >= .8
        and all(passes_quality(case[2], "lime") for case in attempts)
    )
    return summary


def evaluate(bundle, data, ids, partition, positions, shares):
    started = perf_counter()
    anchors = bundle.scale(rows(partition, positions, bundle.features))
    results = {str(share): {"attempts": [[] for _ in positions]} for share in shares}
    for index, anchor in enumerate(anchors):
        for seed in SEEDS:
            local = neighborhood(bundle, data, ids, anchor, seed)
            for share in shares:
                begin = perf_counter()
                attempt = fit_lime(local, share, seed, positions[index])
                attempt["compute_seconds"] = perf_counter() - begin
                results[str(share)]["attempts"][index].append(attempt)
    for share in shares:
        result = results[str(share)]
        result["summary"] = gate(result["attempts"], positions, len(bundle.features), share)
    return {
        "positions": positions, "features": bundle.features, "methods": results,
        "reference_ids": ids.tolist(), "reference_sha256": members(ids),
        "wall_seconds": perf_counter() - started, "peak_working_set_bytes": peak_working_set(),
    }


def positions(partition, exclusions, seed):
    labels = pq.read_table(trusted(partition), columns=["label"]).column(0).to_numpy()
    return pick_originals(labels, set().union(*exclusions.values()), seed, 3)


def main(stage):
    if importlib.metadata.version("lime") != "0.2.0.1":
        raise ValueError("Unexpected LIME version")
    if record_path(stage).exists():
        raise FileExistsError(record_path(stage))
    bundle = Bundle()
    data, ids = reference(bundle)
    if stage == "development":
        historical = read(HISTORICAL)
        result = evaluate(bundle, data, ids, "val", historical["positions"], SHARES)
        result["selected"] = next((share for share in SHARES[1:] if result["methods"][str(share)]["summary"]["accepted"]), None)
    elif stage == "confirmation":
        selected = read(record_path("development"))["selected"]
        if selected is None:
            raise ValueError("Development gate closed")
        history = read(HISTORICAL)
        excludes = history["validation_exclusions"] | {"first_phase10c": history["positions"]}
        result = evaluate(bundle, data, ids, "val", positions("val", excludes, 100304), (selected,))
        result.update(selected=selected, exclusions=excludes)
    elif stage == "freeze":
        confirmation = read(record_path("confirmation"))
        selected = confirmation["selected"]
        if not confirmation["methods"][str(selected)]["summary"]["accepted"]:
            raise ValueError("Confirmation gate closed")
        old = read(AUDIT / "phase10c_freeze.json")
        excludes = old["exclusions"] | {"first_phase10c": old["observations"]}
        result = {
            "selected": selected, "exclusions": excludes, "positions": positions("test", excludes, 100305),
            "inputs": INPUTS, "bindings": bindings(), "reference_sha256": members(ids),
            "features": bundle.features, "seeds": SEEDS,
        }
    elif stage == "qualification":
        frozen = read(record_path("freeze"))
        if (frozen["bindings"] != bindings() or frozen["inputs"] != json.loads(json.dumps(INPUTS))
                or frozen["reference_sha256"] != members(ids) or frozen["features"] != bundle.features
                or frozen["seeds"] != list(SEEDS)):
            raise ValueError("Frozen evidence differs from current inputs")
        selected = frozen["selected"]
        result = evaluate(bundle, data, ids, "test", frozen["positions"], (selected,))
        result.update(selected=selected, freeze_sha256=digest(record_path("freeze")))
    else:
        raise ValueError("Unknown stage")
    write(record_path(stage), result)
    print(json.dumps({key: value["summary"] for key, value in result.get("methods", {}).items()}, indent=2))


def bindings():
    paths = (Path(__file__), ROOT / "docs/phase10c_followup_v1_protocol.md",
             record_path("development"), record_path("confirmation"),
             AUDIT / "phase10c_freeze.json", ROOT / "application/phase8_model.py",
             ROOT / "application/phase10b_shap.py",
             ROOT / "application/phase10c_lime.py", ROOT / "application/phase10c_qualify.py")
    return {path.relative_to(ROOT).as_posix(): digest(path) for path in paths}


if __name__ == "__main__":
    main(sys.argv[1])
