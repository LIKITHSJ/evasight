"""Run the gates in docs/phase10e_shap_protocol.md. Usage: val|test OUTPUT [MODEL_ID]"""

import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from application.phase8_model import PARITY_ATOL
from application.phase10e_models import (
    EVIDENCE,
    Detector,
    load_release,
    verified,
    verified_bytes,
    verify_evidence,
)

PER_CLASS = 100
TOP = 10
DRAWS = 20
BACKGROUND = 64
LIMITS = {"completeness": 1e-4, "independent": 1e-4, "independent_l1": 1e-4, "fidelity": 0.9}


def contributions(detector, frame):
    """The study's TreeSHAP call: log-odds before calibration, bias in the last column."""
    import xgboost as xgb

    values = frame.loc[:, detector.features].to_numpy("float64").astype("float32")
    data = xgb.DMatrix(values, feature_names=detector.features)
    phi = detector.booster.predict(data, pred_contribs=True, iteration_range=detector.trees)
    margin = detector.booster.predict(data, output_margin=True, iteration_range=detector.trees)
    return values, phi.astype("float64"), margin.astype("float64")


def independent(document, values, trees):
    """Path-dependent Shapley values from their definition, one leaf at a time, without xgboost.

    The game of a leaf is a product over the features on its path: one if the row follows the path,
    otherwise the training share that does. Its Shapley values are integrals of a polynomial,
    which Gauss-Legendre quadrature evaluates exactly.
    """
    learner = document["learner"]
    model = learner["gradient_booster"]["model"]
    base = float(str(learner["learner_model_param"]["base_score"]).strip("[]"))
    phi = np.zeros((len(values), values.shape[1] + 1))
    phi[:, -1] = np.log(base / (1 - base))
    for tree in model["trees"][trees[0]:trees[1]]:
        if any(tree["split_type"]):
            raise ValueError("Categorical splits are not supported")
        left, right = tree["left_children"], tree["right_children"]
        cover = tree["sum_hessian"]
        stack = [(0, {})]
        while stack:
            node, path = stack.pop()
            if left[node] >= 0:
                feature = tree["split_indices"][node]
                column = values[:, feature]
                goes_left = np.where(np.isnan(column), bool(tree["default_left"][node]),
                                     column < np.float32(tree["split_conditions"][node]))
                one, zero = path.get(feature, (np.ones(len(values)), 1.0))
                for child, follows in ((left[node], goes_left), (right[node], ~goes_left)):
                    stack.append((child, {**path, feature: (one * follows, zero * cover[child] / cover[node])}))
                continue
            value = float(np.float32(tree["split_conditions"][node]))
            phi[:, -1] += value * np.prod([zero for _, zero in path.values()])
            points, weights = np.polynomial.legendre.leggauss(len(path) // 2 + 1)
            points = (points + 1) / 2
            terms = [zero * (1 - points) + one[:, None] * points for one, zero in path.values()]
            before = [np.ones((len(values), len(points)))]
            for term in terms:
                before.append(before[-1] * term)
            after = np.ones((len(values), len(points)))
            for index, (feature, (one, zero)) in reversed(list(enumerate(path.items()))):
                phi[:, feature] += value * (one - zero) * ((before[index] * after) @ weights) / 2
                after = after * terms[index]
    return phi


def fidelity(detector, values, phi, margin, background, rng):
    """Share of rows where replacing the top features moves the output more than random features do."""
    import xgboost as xgb

    def moved(row, columns):
        changed = np.repeat(values[row][None], len(background), axis=0)
        changed[:, columns] = background[:, columns]
        data = xgb.DMatrix(changed, feature_names=detector.features)
        output = detector.booster.predict(data, output_margin=True, iteration_range=detector.trees)
        return abs(float(output.astype("float64").mean()) - margin[row])

    count = values.shape[1]
    top = [moved(row, np.argsort(-np.abs(phi[row, :-1]), kind="stable")[:TOP]) for row in range(len(values))]
    random = [np.mean([moved(row, rng.choice(count, TOP, replace=False)) for _ in range(DRAWS)])
              for row in range(len(values))]
    return np.array(top), np.array(random)


def check(model_id, split):
    release = load_release(ROOT)
    verify_evidence(ROOT, release)
    model = next(item for item in release["models"] if item["id"] == model_id)
    evidence = json.loads((ROOT / EVIDENCE).read_bytes())["results"][model["tag"]]
    if evidence["passed"] is not True:
        raise ValueError("Prediction is not qualified")
    paths = {Path(path).stem: ROOT / path for path in evidence["files"] if path.startswith("data/")}
    digests = {Path(path).stem: value for path, value in evidence["files"].items() if path.startswith("data/")}
    content = {key: verified_bytes(ROOT / model["files"][key][0], model["files"][key][1])
               for key in ("model", "calibrator")}
    detector = Detector(content["model"], content["calibrator"])
    columns = [*detector.features, "label"]
    data = pd.read_parquet(verified(paths[split], digests[split]), columns=columns)
    labels = data["label"].to_numpy()
    registered = [row["position"] for row in model["observations"]] if split == "test" else []
    rng = np.random.default_rng(101301 if split == "test" else 101300)
    drawn = [int(pos) for label in (0, 1) for pos in rng.choice(
        np.setdiff1d(np.flatnonzero(labels == label), registered), PER_CLASS, replace=False)]
    positions = registered + drawn
    frame = data.iloc[positions]
    pool = data if split == "val" else pd.read_parquet(verified(paths["val"], digests["val"]), columns=columns)
    background = pool.iloc[rng.choice(len(pool), BACKGROUND, replace=False)]
    background = background.loc[:, detector.features].to_numpy("float64").astype("float32")

    started = time.perf_counter()
    values, phi, margin = contributions(detector, frame)
    seconds = time.perf_counter() - started
    completeness = np.abs(phi.sum(axis=1) - margin)
    raw = detector.scores(frame)[0].astype("float64")
    link = np.abs(1 / (1 + np.exp(-phi.sum(axis=1))) - raw)
    reference = independent(json.loads(content["model"]), values, detector.trees)
    gap = np.abs(phi - reference)
    relative = gap[:, :-1].sum(axis=1) / np.maximum(np.abs(reference[:, :-1]).sum(axis=1), 1e-12)
    alone = np.vstack([contributions(detector, frame.iloc[[row]])[1] for row in range(len(frame))])
    fresh = contributions(Detector(content["model"], content["calibrator"]), frame[frame.columns[::-1]])[1]
    top, random = fidelity(detector, values, phi, margin, background, rng)
    share = float((top > random).mean())
    gates = {
        "coverage": bool(len(frame) == len(registered) + 2 * PER_CLASS and np.isfinite(phi).all()
                         and phi.shape[1] == len(detector.features) + 1 and np.abs(phi[:, :-1]).sum(axis=1).min() > 0),
        "completeness": bool(completeness.max() <= LIMITS["completeness"] and link.max() <= LIMITS["completeness"]),
        "independent": bool(gap.max() <= LIMITS["independent"] and relative.max() <= LIMITS["independent_l1"]),
        "replay": bool(np.abs(phi - alone).max() <= PARITY_ATOL and np.abs(phi - fresh).max() <= PARITY_ATOL),
        "fidelity": share >= LIMITS["fidelity"],
    }
    return {
        "model": model_id, "split": split, "gates": gates, "passed": all(gates.values()),
        "measured": {
            "rows": len(frame), "registered_rows": len(registered), "features": len(detector.features),
            "trees": detector.trees[1], "base_value": float(phi[0, -1]),
            "completeness_max": float(completeness.max()), "probability_link_max": float(link.max()),
            "independent_max": float(gap.max()), "independent_relative_l1_max": float(relative.max()),
            "replay_max": float(max(np.abs(phi - alone).max(), np.abs(phi - fresh).max())),
            "fidelity_share": share, "fidelity_median_top": float(np.median(top)),
            "fidelity_median_random": float(np.median(random)), "seconds": seconds,
        },
        "positions": positions,
    }


def main():
    import importlib.metadata

    split, output = sys.argv[1], Path(sys.argv[2]).resolve()
    if split not in {"val", "test"}:
        raise SystemExit("Use val or test")
    if len(sys.argv) > 3:
        print(json.dumps(check(sys.argv[3], split)))
        return

    def run(model_id):
        done = subprocess.run([sys.executable, "-B", __file__, split, str(output), model_id],
                              capture_output=True, text=True, cwd=ROOT, check=False)
        if done.returncode:
            return {"model": model_id, "passed": False, "gates": {"completed": False}, "error": done.stderr[-1500:]}
        return json.loads(done.stdout.splitlines()[-1])

    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(run, [item["id"] for item in load_release(ROOT)["models"]]))
    protocol = ROOT / "docs/phase10e_shap_protocol.md"
    report = {
        "protocol_sha256": hashlib.sha256(protocol.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if protocol.is_file() else None,
        "limits": LIMITS, "results": {item["model"]: item for item in results},
        "packages": {name: importlib.metadata.version(name) for name in ("numpy", "scikit-learn", "xgboost", "pandas")},
    }
    for item in results:  # timings vary between runs and are printed only
        seconds = item.get("measured", {}).pop("seconds", None)
        print("PASS" if item["passed"] else "FAIL", item["model"], item["gates"], item.get("measured"),
              f"seconds={seconds}", item.get("error", ""))
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
