"""Bounded CPU diagnostic on CIC-IDS2017 development originals only."""

import ctypes
import hashlib
import importlib.metadata
import json
import os
from ctypes import wintypes
from pathlib import Path
from time import perf_counter

os.environ["OMP_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"

import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import shap
import torch
from lime.lime_tabular import LimeTabularExplainer

from evasight.models.mlp import MLP

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/cic_ids2017_improved"
MODELS = ROOT / "artifacts/mlp_full_models"
OUTPUT = ROOT / "artifacts/phase6_adaptive/development_benchmark.json"
SEEDS = (42, 43)


class MemoryCounters(ctypes.Structure):
    _fields_ = [
        ("size", wintypes.DWORD),
        ("faults", wintypes.DWORD),
        ("peak_working_set", ctypes.c_size_t),
        ("working_set", ctypes.c_size_t),
        ("other_counters", ctypes.c_size_t * 6),
    ]


def peak_memory():
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    counters = MemoryCounters()
    counters.size = ctypes.sizeof(counters)
    if not ctypes.windll.psapi.GetProcessMemoryInfo(
        wintypes.HANDLE(kernel.GetCurrentProcess()), ctypes.byref(counters), counters.size
    ):
        raise OSError("GetProcessMemoryInfo failed")
    return counters.peak_working_set


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Probability(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, features):
        return torch.sigmoid(self.model(features)).reshape(-1, 1)


def main():
    started = perf_counter()

    def check_budget():
        if perf_counter() - started > 120 or peak_memory() > 4 * 1024**3:
            raise RuntimeError("Development benchmark exceeded its resource ceiling")

    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    torch.set_num_threads(2)
    model_path = MODELS / "mlp_cic2017_improved.pt"
    preprocessor_path = MODELS / "mlp_cic2017_improved_preprocessor.joblib"
    checkpoint = torch.load(model_path, map_location="cpu", weights_only=True)
    features = checkpoint["numeric_features"]
    if list(features) != list(checkpoint["selected_features"]):
        raise ValueError("Inconsistent checkpoint feature ordering")
    architecture = checkpoint["architecture"]
    model = MLP(len(features), architecture["categorical_cardinalities"], architecture["dropout"])
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    probability = Probability(model).eval()
    scaler = joblib.load(preprocessor_path)["standard_scaler"]
    train_path, val_path = DATA / "train.parquet", DATA / "val.parquet"
    training = next(pq.ParquetFile(train_path).iter_batches(batch_size=4096, columns=features))
    rng = np.random.default_rng(61303)
    background_ids = rng.choice(training.num_rows, 128, replace=False)
    background = scaler.transform(training.to_pandas().to_numpy()[background_ids]).astype("float32")
    validation = pd.read_parquet(val_path, columns=[*features, "label"])
    ids = [
        int(i)
        for label in (0, 1)
        for i in rng.choice(np.flatnonzero(validation.label.to_numpy() == label), 3, replace=False)
    ]
    observations = scaler.transform(validation.iloc[ids][features].to_numpy()).astype("float32")
    del validation
    if not np.isfinite(background).all() or not np.isfinite(observations).all():
        raise ValueError("Nonfinite model inputs")

    def predict(values):
        with torch.no_grad():
            scores = probability(torch.as_tensor(values, dtype=torch.float32)).numpy().ravel()
        return np.column_stack((1 - scores, scores))

    records = []
    expected = predict(background)[:, 1].mean()
    scores = predict(observations)[:, 1]
    check_budget()
    explainer = shap.GradientExplainer(probability, torch.from_numpy(background), batch_size=64)
    for seed in SEEDS:
        check_budget()
        start = perf_counter()
        values = np.asarray(
            explainer.shap_values(torch.from_numpy(observations), nsamples=256, rseed=seed)
        ).reshape(observations.shape)
        records.append({
            "method": "SHAP", "seed": seed, "seconds": perf_counter() - start,
            "residuals": (scores - expected - values.sum(axis=1)).tolist(),
            "absolute_rank_order": np.argsort(-np.abs(values), kind="stable").tolist(),
            "process_peak_bytes": peak_memory(),
        })

    for discretize in (False, True):
        for seed in SEEDS:
            lime = LimeTabularExplainer(
                background, mode="classification", discretize_continuous=discretize,
                feature_selection="none", random_state=seed,
            )
            for row_id, observation, score in zip(ids, observations, scores, strict=True):
                check_budget()
                start = perf_counter()
                explanation = lime.explain_instance(
                    observation, predict, labels=(1,), num_features=len(features), num_samples=512
                )
                records.append({
                    "method": "LIME", "seed": seed, "discretize": discretize,
                    "row_id": row_id, "seconds": perf_counter() - start,
                    "fitted_weighted_r2": float(explanation.score),
                    "anchor_error": abs(float(explanation.local_pred[0]) - float(score)),
                    "process_peak_bytes": peak_memory(),
                })
    check_budget()
    result = {
        "scope": "development only", "validation_ids": ids,
        "validation_labels": [0, 0, 0, 1, 1, 1], "training_background_ids": background_ids.tolist(),
        "inputs": {str(path.relative_to(ROOT)): digest(path)
                   for path in (train_path, val_path, model_path, preprocessor_path)},
        "features": list(features), "cpu_threads": torch.get_num_threads(),
        "torch": torch.__version__, "cuda_available": torch.cuda.is_available(),
        "packages": {name: importlib.metadata.version(name) for name in ("shap", "lime", "numpy")},
        "elapsed_seconds_after_imports": perf_counter() - started,
        "process_peak_bytes": peak_memory(), "records": records,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
