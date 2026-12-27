"""Run the frozen gates in docs/phase10e_prediction_protocol.md. Usage: STORE OUTPUT [TAG]"""

import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
ATOL = 1e-6
TAGS = ("xgb_cic2018_improved", "xgb_improved", "xgb_unsw", "xgb_unsw40_s1", "xgb_unsw40_s2",
        "mlp_unsw_s0", "mlp_unsw_s1", "mlp_unsw_s2")
FAMILIES = {"UNSW XGBoost": TAGS[2:5], "UNSW MLP": TAGS[5:]}


def files(tag):
    if tag.startswith("mlp_unsw"):
        folder = f"artifacts/mlp_unsw/{tag.removeprefix('mlp_unsw_')}"
        pair = f"{folder}/mlp_unsw.pt", f"{folder}/mlp_unsw_preprocessor.joblib"
        return *pair, "unsw_nb15", f"artifacts/unsw_mlp_attack/{tag}/adv_eps1.0.parquet"
    pair = f"artifacts/{tag}.json", f"artifacts/{tag}_cal.joblib"
    if tag.startswith("xgb_unsw"):
        return *pair, "unsw_nb15", f"artifacts/unsw40_attack/{tag}/adv_eps1.0.parquet"
    if tag == "xgb_cic2018_improved":
        return *pair, "cic_ids2018_improved", "artifacts/cic2018_improved/adv_eps1.0.parquet"
    return *pair, "cic_ids2017_improved", "artifacts/v5/adv_eps1.0.parquet"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(tag, store):
    import joblib
    from sklearn.isotonic import IsotonicRegression

    sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
    from evasight.attacks.perturb import CANON
    from evasight.models import load
    from scripts.check_gain import CIC, UNSW

    model, calibrator, dataset, scores = files(tag)
    splits = {name: f"data/processed/{dataset}/{name}.parquet" for name in ("train", "val", "test")}
    manifest = dict(line.split()[::-1] for line in
                    (ROOT / "results/instability/checksums.txt").read_text().splitlines() if line.strip())
    bound = {path: digest(store / path) for path in (model, calibrator, *splits.values(), scores)}
    gates, measured = {"files": all(manifest.get(path) == value for path, value in bound.items())}, {}
    if not gates["files"]:  # never deserialize an unverified file
        return {"tag": tag, "gates": gates, "measured": measured, "files": bound}

    load.ART = store / "artifacts"
    feats, matrix, score, _ = load.load_model(tag, store / splits["train"])
    saved = joblib.load(store / calibrator)
    if tag.startswith("mlp"):
        import torch
        checkpoint = torch.load(store / model, map_location="cpu", weights_only=True)
        names, iso = list(checkpoint["selected_features"]), saved["isotonic_calibrator"]
        objective, validation = True, float(checkpoint["best_validation_bce"])
    else:
        import xgboost as xgb
        booster = xgb.Booster()
        booster.load_model(store / model)
        names, iso = booster.feature_names, saved["iso"]
        objective = json.loads(booster.save_config())["learner"]["objective"]["name"] == "binary:logistic"
        validation = float(booster.attr("best_score"))
    schema = [set(pq.ParquetFile(store / path).schema_arrow.names) for path in splits.values()]
    gates["schema"] = bool(
        list(names) == list(feats) and len(set(feats)) == len(feats) == (40 if "unsw" in tag else 79)
        and all(set(feats) <= columns for columns in schema) and objective
    )

    test = pd.read_parquet(store / splits["test"], columns=[*feats, "label"])
    attack = test["label"].to_numpy() == 1
    archived = pd.read_parquet(store / scores)
    untouched = [name for name in feats if CANON.get(name, name) in (UNSW if "unsw" in tag else CIC)]
    left, right = matrix(test[attack]), matrix(archived)
    where = [feats.index(name) for name in untouched]
    gates["row_binding"] = bool(untouched) and left.shape == right.shape and np.array_equal(left[:, where], right[:, where])
    measured["untouched_features"] = untouched

    clean = matrix(test)
    found = np.asarray(score(clean))
    original = archived["score_orig"].to_numpy()
    if left.shape == right.shape:
        delta = np.abs(found[attack].astype("float64") - original)
        changed = int(((found[attack] >= 0.5) != (original >= 0.5)).sum())
        gates["score_parity"] = bool(delta.max() <= ATOL and changed == 0)
        measured.update(attack_rows=int(attack.sum()), maximum_delta=float(delta.max()), decisions_changed=changed)
    else:
        gates["score_parity"] = False
    record = json.loads((ROOT / f"results/instability/thr0.5/{tag}.json").read_text())
    rates = float((found[~attack] >= 0.5).mean()), float((found[attack] >= 0.5).mean())
    gates["aggregate_parity"] = rates == (record["test_fpr"], record["test_recall"])
    measured.update(benign_rows=int((~attack).sum()), false_positive_rate=rates[0], recall=rates[1])

    part = test.iloc[:: max(1, len(test) // 5000)]
    order = np.random.default_rng(0).permutation(part.columns)
    gates["feature_order"] = bool(np.array_equal(score(matrix(part)), score(matrix(part[order]))))
    try:
        matrix(part.drop(columns=feats[0]))
        gates["feature_order"] = False
    except KeyError:
        pass
    gates["output"] = bool(np.isfinite(found).all() and found.min() >= 0 and found.max() <= 1
                           and np.array_equal(found, score(clean)))

    val = pd.read_parquet(store / splits["val"], columns=[*feats, "label"])
    inputs = matrix(val)
    if tag.startswith("mlp"):
        logit = load_logit(load, tag, store, splits, inputs)
        raw = 1 / (1 + np.exp(-np.clip(logit, -700, 700)))
    else:
        raw = booster.predict(xgb.DMatrix(inputs.astype("float32"), feature_names=booster.feature_names),
                              iteration_range=(0, int(booster.attr("best_iteration")) + 1))
    raw = raw.astype("float32")
    refit = IsotonicRegression(out_of_bounds="clip").fit(raw, val["label"].to_numpy())
    gap = float(np.abs(refit.predict(raw).astype("float64") - iso.predict(raw)).max())
    gates["calibration"] = bool((np.diff(iso.y_thresholds_) >= 0).all() and gap <= ATOL)
    measured.update(calibration_refit_delta=gap, validation_log_loss=validation)
    return {"tag": tag, "gates": gates, "measured": measured, "files": bound}


def load_logit(load, tag, store, splits, inputs):
    return load.load_model(tag, store / splits["train"])[3].logit(inputs)


def main():
    import importlib.metadata

    store, output = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if len(sys.argv) > 3:
        print(json.dumps(check(sys.argv[3], store)))
        return

    def run(tag):
        done = subprocess.run([sys.executable, "-B", __file__, str(store), str(output), tag],
                              capture_output=True, text=True, cwd=ROOT, check=False)
        if done.returncode:
            return {"tag": tag, "gates": {"completed": False}, "measured": {}, "error": done.stderr[-1500:]}
        return json.loads(done.stdout.splitlines()[-1])

    with ThreadPoolExecutor(3) as pool:
        results = {item["tag"]: item for item in pool.map(run, TAGS)}
    for item in results.values():
        item["passed"] = len(item["gates"]) == 8 and all(item["gates"].values())
    chosen = {}
    for family, tags in FAMILIES.items():
        passing = [tag for tag in tags if results[tag]["passed"]]
        chosen[family] = min(passing, key=lambda tag: results[tag]["measured"]["validation_log_loss"], default=None)
    report = {
        "protocol_sha256": hashlib.sha256((ROOT / "docs/phase10e_prediction_protocol.md").read_bytes()
                                          .replace(b"\r\n", b"\n")).hexdigest(),
        "packages": {name: importlib.metadata.version(name) for name in
                     ("numpy", "scipy", "scikit-learn", "xgboost", "torch", "pandas", "pyarrow")},
        "tolerance": ATOL, "results": results, "chosen": chosen,
    }
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    for tag, item in results.items():
        print("PASS" if item["passed"] else "FAIL", tag, item["gates"], item["measured"], item.get("error", ""))
    print("chosen", chosen)


if __name__ == "__main__":
    main()
