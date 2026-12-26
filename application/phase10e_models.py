"""Prediction-only XGBoost detectors that passed the Phase 10E gates."""

import hashlib
import importlib.metadata
import io
import json
import os

from .phase8_model import PARITY_ATOL, ROOT, THRESHOLD

RELEASE = "application/phase10e_release.json"
EVIDENCE = "docs/audit/phase10e_predictions.json"
MAX_MODEL_BYTES = 8 * 1024 * 1024
PACKAGES = ("numpy", "scipy", "pandas", "pyarrow", "scikit-learn", "xgboost")


def load_release(root):
    file = root / RELEASE
    return json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}


def verify_evidence(root, release):
    content = (root / EVIDENCE).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(content).hexdigest() != release["evidence_sha256"]:
        raise ValueError("Phase 10E evidence digest mismatch")
    results = json.loads(content)["results"]
    for model in release["models"]:
        result = results[model["tag"]]
        measured = list(result["files"].values())
        bound = [model["files"][key][1] for key in ("model", "calibrator", "test")]
        if result["passed"] is not True or bound != [measured[0], measured[1], measured[4]]:
            raise ValueError("Phase 10E evidence does not bind the released model")


def model_state(root, release, model):
    if any(not (root / path).is_file() for path, _ in model["files"].values()):
        return "missing evidence", "Required local model, calibrator or test split is missing"
    if root != ROOT or os.name != "nt":
        return "disabled", "Windows worker guard and canonical repository are required"
    try:
        verify_evidence(root, release)
        if any(importlib.metadata.version(name) != release["packages"][name] for name in PACKAGES):
            return "incompatible", "Installed ML packages differ from the qualification environment"
    except (FileNotFoundError, importlib.metadata.PackageNotFoundError):
        return "missing evidence", "Phase 10E evidence or a required ML package is missing"
    except (KeyError, OSError, ValueError):
        return "disabled", "Phase 10E evidence failed verification"
    return "qualified", "Prediction only. Reproduced every archived attack score of the instability study"


def verified(path, expected):
    if path.resolve() != path.absolute():
        raise ValueError(f"Unexpected link in trusted input {path.name}")
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Checksum mismatch for {path.name}")
    return path


def verified_bytes(path, expected):
    with path.open("rb") as stream:
        content = stream.read(MAX_MODEL_BYTES + 1)
    if len(content) > MAX_MODEL_BYTES or hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"Checksum or size mismatch for {path.name}")
    return content


class Detector:
    def __init__(self, model_bytes, calibrator_bytes):
        import joblib
        import xgboost as xgb

        self.booster = xgb.Booster()
        self.booster.load_model(bytearray(model_bytes))
        self.booster.set_param({"nthread": 2})
        saved = joblib.load(io.BytesIO(calibrator_bytes))
        self.features, self.calibrator = list(saved["feats"]), saved["iso"]
        if self.features != self.booster.feature_names or len(set(self.features)) != len(self.features):
            raise ValueError("Model and calibrator schema disagreement")
        self.trees = (0, int(self.booster.attr("best_iteration")) + 1)

    def scores(self, frame):
        import numpy as np
        import xgboost as xgb

        values = frame.loc[:, self.features].to_numpy("float64").astype("float32")
        raw = self.booster.predict(xgb.DMatrix(values, feature_names=self.features), iteration_range=self.trees)
        calibrated = self.calibrator.predict(raw)
        if not np.isfinite(raw).all() or not np.isfinite(calibrated).all():
            raise ValueError("Nonfinite model output")
        return raw, calibrated


def read_row(path, position, columns):
    import pyarrow.parquet as pq

    file = pq.ParquetFile(path)
    start = 0
    for index in range(file.num_row_groups):
        count = file.metadata.row_group(index).num_rows
        if start <= position < start + count:
            return file.read_row_group(index, columns=columns).slice(position - start, 1).to_pandas()
        start += count
    raise ValueError("Original position outside partition")


def predict(model_id, position, root=ROOT):
    release = load_release(root)
    model = next(item for item in release["models"] if item["id"] == model_id)
    original = next((row for row in model["observations"] if row["position"] == position), None)
    if original is None:
        raise ValueError("Original is outside the qualified registry")
    verify_evidence(root, release)
    files = {key: (root / path, digest) for key, (path, digest) in model["files"].items()}
    detector = Detector(verified_bytes(*files["model"]), verified_bytes(*files["calibrator"]))
    frame = read_row(verified(*files["test"]), position, [*detector.features, "label", "attack_cat"])
    if int(frame.label.iloc[0]) != original["label"] or str(frame.attack_cat.iloc[0]) != original["category"]:
        raise ValueError("Original identity differs from qualification")
    raw, calibrated = detector.scores(frame)
    if abs(float(calibrated[0]) - original["calibrated"]) > PARITY_ATOL:
        raise ValueError("Score differs from the qualified score")
    return {
        "model": model_id, "warning": model["warning"],
        "original": {key: original[key] for key in ("position", "label", "category")},
        "raw": float(raw[0]), "calibrated": float(calibrated[0]),
        "threshold": THRESHOLD, "prediction": int(calibrated[0] >= THRESHOLD),
        "provenance": {key: digest for key, (_, digest) in model["files"].items()},
    }
