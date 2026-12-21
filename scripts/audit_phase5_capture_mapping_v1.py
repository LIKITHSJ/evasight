"""Audit saved Phase 5 flow-to-interim matches without writing research files."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
TEST = "data/processed/cic_ids2017_improved/test.parquet"
FLOW = "data/interim/cic_ids2017_improved.parquet"
SIDECAR = "data/interim/cic_ids2017_improved_splitmeta.parquet"
PAIRED = (
    "artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot_conservative_sensitivity_v2"
    "_paired_shap/cic2017_mlp_paired_shap_conservative_sensitivity_v2.npz"
)
INPUTS = {
    TEST: "0B4AA46229244BD0E7E5F2B8658150B0EC5F66B65984D95F0027F43997B75C8F",
    FLOW: "8791BCADE5AFDCD54470223F6A7A155879303C587F4C6A605F2867CC2125A967",
    SIDECAR: "FDA9CD9D2215E9AE85FF77EEF32770206022DAB9ED8A64F0EC7FEC8739F901BF",
    PAIRED: "C585C158F57413833052DEF0DA7FB400BE31F31E82ED21D5C92ED9B947807BA8",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest().upper()


def comparison_rows(frame, features):
    result = frame[features].astype("float32")
    result["label"] = frame["label"].astype("int8")
    result["attack_cat"] = frame["attack_cat"].astype(str)
    return result


def main():
    for name, expected in INPUTS.items():
        if digest(ROOT / name) != expected:
            raise ValueError(f"Unexpected input hash: {name}")
    with np.load(ROOT / PAIRED, allow_pickle=False) as data:
        ids = data["test_row_indices"]
    if len(ids) != 24 or len(set(ids)) != 24:
        raise ValueError("Expected 24 unique test IDs")
    test = pd.read_parquet(ROOT / TEST)
    features = [c for c in test if c not in {"label", "attack_cat"}]
    if len(features) != 83:
        raise ValueError(f"Expected 83 comparison features, got {len(features)}")
    targets = comparison_rows(test.iloc[ids], features)
    keys = targets.columns.tolist()
    hashes = pd.util.hash_pandas_object(targets, index=False).to_numpy()
    side = pd.read_parquet(ROOT / SIDECAR, columns=["source", "ts"])
    matches = {int(i): [] for i in ids}
    start = 0
    interim = pq.ParquetFile(ROOT / FLOW)
    for batch in interim.iter_batches(batch_size=32768, columns=[*keys, "source"]):
        frame = batch.to_pandas()
        stop = start + len(frame)
        if not np.array_equal(frame.source.astype(str), side.source.iloc[start:stop].astype(str)):
            raise ValueError(f"Interim/sidecar source sequence mismatch at batch {start}:{stop}")
        candidates = comparison_rows(frame, features)
        candidate_hashes = pd.util.hash_pandas_object(candidates, index=False).to_numpy()
        for i in np.flatnonzero(np.isin(candidate_hashes, hashes)):
            for j in np.flatnonzero(hashes == candidate_hashes[i]):
                if candidates.iloc[i].equals(targets.iloc[j]):
                    offset = start + int(i)
                    matches[int(ids[j])].append({
                        "interim_row": offset, "source": str(frame.source.iloc[i]),
                        "timestamp_by_sidecar_position_unverified": str(side.ts.iloc[offset]),
                    })
        start = stop
    if start != len(side):
        raise ValueError("Interim and sidecar row counts differ")
    if any(len(rows) != 1 for rows in matches.values()):
        raise ValueError(f"Non-unique or missing matches: { {k: len(v) for k, v in matches.items()} }")
    print(json.dumps({
        "audit_version": 1, "input_sha256": INPUTS, "matched_unique_rows": len(matches),
        "source_sequence_rows_checked": start,
        "feature_count": len(features),
        "timestamp_status": (
            "Sidecar source sequence matches, but no independently verified within-source "
            "row key establishes timestamp correspondence. Source comes from the interim table."
        ),
        "mapping": {key: rows[0] for key, rows in matches.items()},
    }, indent=2))


if __name__ == "__main__":
    main()
