"""Checksum-bound CIC-IDS2017 original-flow model bundle."""

import hashlib
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = {
    "test": ("data/processed/cic_ids2017_improved/test.parquet",
             "0b4aa46229244bd0e7e5f2b8658150b0ec5f66b65984d95f0027f43997b75c8f"),
    "train": ("data/processed/cic_ids2017_improved/train.parquet",
              "230402ff7c3479289d7bf9fda6349497b2e2baabf6e50a20169300666b28b432"),
    "val": ("data/processed/cic_ids2017_improved/val.parquet",
            "e9276ce2a0c6e67932394293d4f13e3914dee7f386f06ff0cd7dcfb75e7b3dbd"),
    "model": ("artifacts/mlp_full_models/mlp_cic2017_improved.pt",
              "211825a46a924108a982220971fe2419bf42ed1e3f38b32b2f79b5cd04db5712"),
    "scaler": ("artifacts/mlp_full_models/mlp_cic2017_improved_preprocessor.joblib",
               "f38749a8142d608a1fb48346657d399e1db2e14075f2abdbd4a7db0f862d9b93"),
    "reference": (
        "artifacts/mlp_full_explanations/cic2017_full_test_predictions_safe.npz",
        "205a4fd2d2a9f2a34298a212dd43d96c8b6fc44217f5a291cc2ebda130f1fdff",
    ),
    "ledger": ("artifacts/phase6b_qualification/prior_use_exclusion_ledger.json",
               "1fdce04dba0dccbf5987b8cffc386dfda44149c406b12225605bf8f10b2759cd"),
    "prior-adaptive": ("artifacts/phase6_adaptive/development_benchmark.json",
                       "a8ef30ab037c5b3226aa54c2a00dff7f2b1016cce5b875b84ff49e1a27396604"),
    "prior-final": ("artifacts/phase6_final/original_flow_diagnostics.json",
                    "967d42824eaad5961773329da1f78ebbfedf375f0e9e28baaca695d954af1958"),
}
THRESHOLD = 0.5
PARITY_ATOL = 1e-6
MODEL_ID = "cic2017-full-mlp"


def trusted(key, root=ROOT):
    relative, expected = INPUTS[key]
    path = root / relative
    if path.resolve() != path.absolute():
        raise ValueError(f"Unexpected link in trusted {key} input")
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Checksum mismatch for trusted {key} input")
    return path


def trusted_bundle_bytes(key):
    path = trusted(key)
    with path.open("rb") as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024 or hashlib.sha256(data).hexdigest() != INPUTS[key][1]:
        raise ValueError(f"Checksum or size mismatch for trusted {key} input")
    return io.BytesIO(data)


class Bundle:
    def __init__(self):
        import joblib
        import torch

        from evasight.models.mlp import MLP

        torch.set_num_threads(2)
        checkpoint = torch.load(trusted_bundle_bytes("model"), map_location="cpu", weights_only=True)
        pre = joblib.load(trusted_bundle_bytes("scaler"))
        self.features = list(checkpoint["numeric_features"])
        arch = checkpoint["architecture"]
        self.scaler = pre["standard_scaler"]
        self.calibrator = pre["isotonic_calibrator"]
        if (
            len(self.features) != 79 or self.features != list(checkpoint["selected_features"])
            or self.features != list(pre["selected_features"])
            or len(set(self.features)) != 79 or arch["categorical_cardinalities"]
            or self.scaler.n_features_in_ != 79
        ):
            raise ValueError("Model and preprocessor schema disagreement")
        self.model = MLP(79, {}, arch["dropout"])
        self.model.load_state_dict(checkpoint["state_dict"], strict=True)
        self.model.eval()

    def scale(self, frame):
        import numpy as np

        values = frame.loc[:, self.features].to_numpy(dtype=np.float32)
        if not np.isfinite(values).all():
            raise ValueError("Original has invalid or missing numeric features")
        scaled = self.scaler.transform(values).astype(np.float32)
        if not np.isfinite(scaled).all():
            raise ValueError("Original has invalid scaled features")
        return scaled

    def predict(self, scaled):
        import numpy as np
        import torch

        with torch.no_grad():
            raw = torch.sigmoid(self.model(torch.from_numpy(np.asarray(scaled, dtype=np.float32))))
        return raw.numpy().reshape(-1)

    def scores(self, frame):
        import numpy as np

        raw = self.predict(self.scale(frame))
        calibrated = self.calibrator.predict(raw)
        if not np.isfinite(raw).all() or not np.isfinite(calibrated).all():
            raise ValueError("Nonfinite model output")
        return raw, calibrated


def rows(partition, positions, columns):
    import pandas as pd
    import pyarrow.parquet as pq

    file = pq.ParquetFile(trusted(partition))
    if not positions or min(positions) < 0 or max(positions) >= file.metadata.num_rows:
        raise ValueError("Original position outside partition")
    result = []
    start = 0
    for index in range(file.num_row_groups):
        stop = start + file.metadata.row_group(index).num_rows
        selected = [pos for pos in positions if start <= pos < stop]
        if selected:
            frame = file.read_row_group(index, columns=columns).to_pandas()
            result.append(frame.iloc[[pos - start for pos in selected]].set_axis(selected))
        start = stop
    return pd.concat(result).loc[positions]
