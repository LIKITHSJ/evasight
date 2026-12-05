from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from evasight.attacks.perturb import (
    CANON,
    FLOW_TIMEOUT_US,
    MSS,
    canon,
)
from evasight.attacks.search import LEVELS, grid_attack
from evasight.attacks.validity import rules
from evasight.data.split import NON_FEATURE
from evasight.models.mlp import MLP

PILOT_DIR = ROOT / "artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot"
PILOT_PATH = PILOT_DIR / "cic2017_mlp_attack_pilot_clean.parquet"
CHECKPOINT_PATH = ROOT / "artifacts/mlp_full_models/mlp_cic2017_improved.pt"
PREPROCESSOR_PATH = ROOT / "artifacts/mlp_full_models/mlp_cic2017_improved_preprocessor.joblib"
TEST_PATH = ROOT / "data/processed/cic_ids2017_improved/test.parquet"
SAFE_PREDICTIONS_PATH = ROOT / "artifacts/mlp_full_explanations/cic2017_full_test_predictions_safe.npz"

OUTPUT_DIR = (
    ROOT
    / "artifacts/mlp_full_explanations/"
    / "cic2017_mlp_attack_pilot_conservative_sensitivity_v2"
)

EXPECTED_HASHES = {
    "clean_pilot": (
        "BC682869A4BB29CB89A24353236A9C0F12BEEFFDD53CB097894B7AB7F9BA03A9"
    ),
    "checkpoint": (
        "211825A46A924108A982220971FE2419BF42ED1E3F38B32B2F79B5CD04DB5712"
    ),
    "preprocessor": (
        "F38749A8142D608A1FB48346657D399E1DB2E14075F2ABDBD4A7DB0F862D9B93"
    ),
    "safe_predictions": (
        "205A4FD2D2A9F2A34298A212DD43D96C8B6FC44217F5A291CC2EBDA130F1FDFF"
    ),
}

EXPECTED_INDICES = np.array([
    52842, 52902, 53286, 53583,
    97238, 97566, 98017, 98021,
    111213, 119133, 122257, 122854,
    165325, 165329, 165335, 165336,
    168039, 169477, 209629, 209641,
    214616, 215225, 249298, 252910,
], dtype=np.int64)

EPS_VALUES = (0.10, 0.25, 0.50, 1.00)
THRESHOLD = 0.5
SCORE_TOLERANCE = 1e-7

# Only these output features are allowed to change under the
# conservative reconstruction policy.
ALLOWED_OUTPUT_CHANGES = {
    "total_length_of_fwd_packets",
    "fwd_packet_length_mean",
    "fwd_packet_length_max",
    "fwd_packet_length_min",
    "fwd_packet_length_std",
    "avg_fwd_segment_size",
    "max_packet_length",
    "min_packet_length",
    "flow_bytes_s",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def git_value(args: list[str]) -> str:
    try:
        return subprocess.run(
            ["git", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "UNAVAILABLE"


def extract_selected_rows(path: Path, indices: np.ndarray) -> pd.DataFrame:
    parquet = pq.ParquetFile(path)
    total_rows = parquet.metadata.num_rows

    require(
        len(indices) > 0
        and np.all(indices[:-1] <= indices[1:])
        and indices[0] >= 0
        and indices[-1] < total_rows,
        "Invalid or unsorted source row indices.",
    )

    columns = parquet.schema_arrow.names
    pieces = []
    offset = 0
    extracted = 0

    for batch in parquet.iter_batches(
        batch_size=16384,
        columns=columns,
        use_threads=False,
    ):
        batch_end = offset + batch.num_rows
        left = np.searchsorted(indices, offset, side="left")
        right = np.searchsorted(indices, batch_end, side="left")

        if right > left:
            positions = indices[left:right] - offset
            selected = batch.to_pandas().iloc[positions].copy()
            selected["_source_row_index"] = indices[left:right]
            pieces.append(selected)
            extracted += len(selected)

        offset = batch_end

    require(
        extracted == len(indices),
        f"Extracted {extracted} rows; expected {len(indices)}.",
    )

    result = pd.concat(pieces, ignore_index=True)

    require(
        np.array_equal(
            result["_source_row_index"].to_numpy(dtype=np.int64),
            indices,
        ),
        "Source row extraction order mismatch.",
    )

    return result


def changed_columns(original: pd.DataFrame, candidate: pd.DataFrame) -> list[str]:
    changed = []

    for column in original.columns:
        first = original[column].to_numpy(dtype=np.float64)
        second = candidate[column].to_numpy(dtype=np.float64)

        if not np.array_equal(first, second, equal_nan=True):
            changed.append(column)

    return changed


def verify_candidate(
    original: pd.DataFrame,
    candidate: pd.DataFrame,
) -> dict:
    require(
        isinstance(candidate, pd.DataFrame)
        and candidate.shape == original.shape,
        "Candidate shape mismatch.",
    )
    require(
        candidate.index.equals(original.index),
        "Candidate row index mismatch.",
    )
    require(
        candidate.columns.equals(original.columns),
        "Candidate feature order mismatch.",
    )
    require(
        np.isfinite(candidate.to_numpy(dtype=np.float64)).all(),
        "Candidate contains non-finite feature values.",
    )

    candidate_rules = pd.DataFrame(rules(candidate))
    require(
        candidate_rules.shape[1] == 13,
        "Unexpected validity-rule count.",
    )
    require(
        candidate_rules.to_numpy(dtype=bool).all(),
        "Candidate failed one or more validity rules.",
    )

    changed = changed_columns(original, candidate)
    unexpected = sorted(set(changed) - ALLOWED_OUTPUT_CHANGES)

    require(
        not unexpected,
        f"Unexpected conservative feature changes: {unexpected}",
    )

    # Temporal features are deliberately preserved by this sensitivity mode.
    temporal_features = (
        "fwd_iat_mean",
        "fwd_iat_min",
        "fwd_iat_max",
        "fwd_iat_total",
        "flow_duration",
        "flow_packets_s",
        "fwd_packets_s",
    )

    for feature in temporal_features:
        require(
            np.array_equal(
                original[feature].to_numpy(dtype=np.float64),
                candidate[feature].to_numpy(dtype=np.float64),
                equal_nan=True,
            ),
            f"Conservative temporal feature unexpectedly changed: {feature}",
        )

    # Packet counts and backward-direction features are outside the allowlist.
    count_features = (
        "total_fwd_packets",
        "total_backward_packets",
        "act_data_pkt_fwd",
    )

    for feature in count_features:
        require(
            np.array_equal(
                original[feature].to_numpy(dtype=np.float64),
                candidate[feature].to_numpy(dtype=np.float64),
            ),
            f"Packet count changed: {feature}",
        )

    padding_changed = (
        original["fwd_packet_length_max"].to_numpy(dtype=np.float64)
        != candidate["fwd_packet_length_max"].to_numpy(dtype=np.float64)
    )
    rate_changed = (
        original["flow_bytes_s"].to_numpy(dtype=np.float64)
        != candidate["flow_bytes_s"].to_numpy(dtype=np.float64)
    )

    require(
        not np.any(rate_changed & ~padding_changed),
        "flow_bytes_s changed without a padding-related packet-length change.",
    )

    require(
        (candidate["fwd_packet_length_max"].to_numpy(dtype=np.float64) <= MSS + 1e-9).all(),
        "MSS constraint failed.",
    )
    require(
        (candidate["flow_duration"].to_numpy(dtype=np.float64) <= FLOW_TIMEOUT_US + 1e-6).all(),
        "Flow timeout constraint failed.",
    )

    return {
        "changed_columns": changed,
        "changed_rows": int(
            np.any(
                original.to_numpy(dtype=np.float64)
                != candidate.to_numpy(dtype=np.float64),
                axis=1,
            ).sum()
        ),
        "padding_changed_rows": int(padding_changed.sum()),
        "flow_bytes_s_changed_rows": int(rate_changed.sum()),
        "maximum_padding_per_data_packet": float(
            (
                candidate["fwd_packet_length_max"]
                - original["fwd_packet_length_max"]
            ).max()
        ),
        "maximum_temporal_feature_change": 0.0,
        "all_13_rules_pass": True,
        "non_allowlisted_features_unchanged": True,
        "packet_counts_unchanged": True,
        "mss_respected": True,
        "flow_timeout_respected": True,
    }


def load_and_verify_context() -> dict:
    print("\n========== 1. VERIFY ORIGINAL ARTIFACT HASHES ==========")

    paths = {
        "clean_pilot": PILOT_PATH,
        "checkpoint": CHECKPOINT_PATH,
        "preprocessor": PREPROCESSOR_PATH,
        "safe_predictions": SAFE_PREDICTIONS_PATH,
    }

    for name, path in paths.items():
        require(path.is_file(), f"Missing input artifact: {path}")
        actual = sha256(path)
        expected = EXPECTED_HASHES[name]
        print(f"{name}: {'MATCH' if actual == expected else 'MISMATCH'}")
        require(actual == expected, f"Original artifact hash mismatch: {name}")

    print("\n========== 2. VERIFY ORIGINAL 24-ROW COHORT ==========")

    pilot = pd.read_parquet(PILOT_PATH)
    require(len(pilot) == 24, "Expected exactly 24 pilot observations.")

    indices = pilot["test_row_index"].to_numpy(dtype=np.int64)
    require(
        np.array_equal(indices, EXPECTED_INDICES),
        "Pilot indices do not match the original 24-observation cohort.",
    )

    category_counts = pilot["attack_cat"].value_counts()
    require(
        len(category_counts) == 12 and bool((category_counts == 2).all()),
        "Expected two observations in each of 12 attack categories.",
    )

    print("Original cohort: 24 observations across 12 categories")

    print("\n========== 3. VERIFY SOURCE DATASET ROW IDENTITY ==========")

    test_parquet = pq.ParquetFile(TEST_PATH)
    raw_columns = test_parquet.schema_arrow.names
    raw_feature_columns = [
        column for column in raw_columns
        if column not in NON_FEATURE
    ]

    source_rows = extract_selected_rows(TEST_PATH, indices)

    pilot_feature_columns = [
        column for column in pilot.columns
        if column not in {
            "test_row_index",
            "label",
            "attack_cat",
            "score_clean_raw",
            "score_clean_calibrated",
            "clean_rules_passed",
            "clean_detected",
        }
    ]

    require(
        pilot_feature_columns == raw_feature_columns,
        "Pilot raw feature column list or order differs from source dataset.",
    )

    for column in raw_feature_columns:
        require(
            np.array_equal(
                source_rows[column].to_numpy(dtype=np.float64),
                pilot[column].to_numpy(dtype=np.float64),
                equal_nan=True,
            ),
            f"Source feature mismatch: {column}",
        )

    require(
        np.array_equal(
            source_rows["label"].to_numpy(dtype=np.int64),
            pilot["label"].to_numpy(dtype=np.int64),
        ),
        "Source labels differ from pilot metadata.",
    )
    require(
        np.array_equal(
            source_rows["attack_cat"].astype(str).to_numpy(),
            pilot["attack_cat"].astype(str).to_numpy(),
        ),
        "Source attack categories differ from pilot metadata.",
    )

    print("Source features: exact match")
    print("Source labels and categories: exact match")

    print("\n========== 4. LOAD SAFE FULL-TEST PREDICTIONS ==========")

    with np.load(SAFE_PREDICTIONS_PATH, allow_pickle=False) as saved:
        archive_labels = np.asarray(saved["labels"], dtype=np.int64)
        archive_raw = np.asarray(saved["raw_probabilities"], dtype=np.float64)
        archive_calibrated = np.asarray(
            saved["calibrated_probabilities"], dtype=np.float64
        )
        archive_categories = np.asarray(saved["attack_categories"]).astype(str)

    require(
        len(archive_labels) == test_parquet.metadata.num_rows,
        "Prediction archive row count differs from test partition.",
    )
    require(
        np.array_equal(archive_labels[indices], pilot["label"].to_numpy(dtype=np.int64)),
        "Safe archive labels differ from the pilot.",
    )
    require(
        np.array_equal(
            archive_categories[indices],
            pilot["attack_cat"].astype(str).to_numpy(),
        ),
        "Safe archive categories differ from the pilot.",
    )

    print("Safe prediction archive: verified")

    print("\n========== 5. BUILD CANONICAL FEATURES ==========")

    source_features = source_rows[raw_feature_columns].copy()
    flows = canon(source_features).astype("float64").reset_index(drop=True)

    require(flows.shape == (24, 83), f"Unexpected canonical shape: {flows.shape}")
    require(flows.columns.is_unique, "Canonical features contain duplicate names.")
    require(
        np.isfinite(flows.to_numpy(dtype=np.float64)).all(),
        "Canonical features contain non-finite values.",
    )

    canonical_to_raw = {}
    for raw_name in raw_feature_columns:
        canonical_name = CANON.get(raw_name, raw_name)
        require(
            canonical_name not in canonical_to_raw,
            f"Ambiguous canonical mapping: {canonical_name}",
        )
        canonical_to_raw[canonical_name] = raw_name

    print("Canonical matrix:", flows.shape)

    print("\n========== 6. RELOAD MLP AND PREPROCESSOR ==========")

    checkpoint = torch.load(
        CHECKPOINT_PATH,
        map_location="cpu",
        weights_only=True,
    )
    preprocessor = joblib.load(PREPROCESSOR_PATH)

    numeric_features = checkpoint["numeric_features"]
    require(len(numeric_features) == 79, "Expected 79 MLP input features.")
    require(
        numeric_features == checkpoint["selected_features"],
        "Checkpoint feature lists disagree.",
    )
    require(len(set(numeric_features)) == 79, "Duplicate MLP input features.")

    scaler = preprocessor["standard_scaler"]
    calibrator = preprocessor["isotonic_calibrator"]
    require(scaler.n_features_in_ == 79, "Scaler feature count mismatch.")

    architecture = checkpoint["architecture"]

    model = MLP(
        numeric_features=79,
        categorical_cardinalities=architecture["categorical_cardinalities"],
        dropout=architecture["dropout"],
    )
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    model.eval()

    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)

    model_frame = flows.rename(columns=canonical_to_raw)
    missing = [feature for feature in numeric_features if feature not in model_frame]
    require(not missing, f"Missing model features: {missing}")

    values = model_frame.loc[:, numeric_features].to_numpy(dtype=np.float32)
    scaled = scaler.transform(values).astype(np.float32, copy=False)
    require(np.isfinite(scaled).all(), "Scaled MLP input contains non-finite values.")

    def predict_raw_and_calibrated(frame: pd.DataFrame):
        renamed = frame.rename(columns=canonical_to_raw)
        matrix = renamed.loc[:, numeric_features].to_numpy(dtype=np.float32)

        if not np.isfinite(matrix).all():
            raise ValueError("Non-finite MLP input.")

        transformed = scaler.transform(matrix).astype(np.float32, copy=False)
        outputs = []

        with torch.inference_mode():
            for start in range(0, len(transformed), 4096):
                batch = torch.from_numpy(
                    np.ascontiguousarray(transformed[start:start + 4096])
                )
                probabilities = torch.sigmoid(model(batch)).squeeze(1)
                outputs.append(probabilities.cpu().numpy())

        raw_scores = np.concatenate(outputs).astype(np.float64)
        calibrated_scores = np.asarray(
            calibrator.predict(raw_scores), dtype=np.float64
        )

        require(np.isfinite(raw_scores).all(), "Non-finite raw scores.")
        require(np.isfinite(calibrated_scores).all(), "Non-finite calibrated scores.")

        return raw_scores, calibrated_scores

    def score_fn(frame: pd.DataFrame) -> np.ndarray:
        return predict_raw_and_calibrated(frame)[1]

    raw_scores, calibrated_scores = predict_raw_and_calibrated(flows)

    print("\n========== 7. REPRODUCE ORIGINAL CLEAN SCORES ==========")

    saved_raw = pilot["score_clean_raw"].to_numpy(dtype=np.float64)
    saved_calibrated = pilot["score_clean_calibrated"].to_numpy(dtype=np.float64)

    raw_difference = float(np.max(np.abs(raw_scores - saved_raw)))
    calibrated_difference = float(np.max(np.abs(calibrated_scores - saved_calibrated)))

    print("Maximum raw score difference:", raw_difference)
    print("Maximum calibrated score difference:", calibrated_difference)

    require(
        np.allclose(raw_scores, saved_raw, rtol=1e-6, atol=1e-6),
        "Raw score reproduction failed.",
    )
    require(
        np.allclose(calibrated_scores, saved_calibrated, rtol=1e-6, atol=1e-6),
        "Calibrated score reproduction failed.",
    )
    require(
        np.allclose(archive_raw[indices], raw_scores, rtol=1e-6, atol=1e-6),
        "Raw scores differ from the safe prediction archive.",
    )
    require(
        np.allclose(
            archive_calibrated[indices],
            calibrated_scores,
            rtol=1e-6,
            atol=1e-6,
        ),
        "Calibrated scores differ from the safe prediction archive.",
    )

    print("\n========== 8. VERIFY CLEAN VALIDITY ==========")

    clean_rules = pd.DataFrame(rules(flows))
    require(clean_rules.shape[1] == 13, "Expected 13 validity rules.")
    require(clean_rules.to_numpy(dtype=bool).all(), "A clean observation failed validity.")
    require(bool(pilot["clean_rules_passed"].all()), "Saved clean validity flag failed.")
    require(bool(pilot["clean_detected"].all()), "Saved clean detection flag failed.")
    require(
        np.all(calibrated_scores >= THRESHOLD),
        "A clean pilot observation is below the calibrated threshold.",
    )

    print("All 24 observations pass all 13 rules.")
    print("All 24 original observations remain correctly detected.")

    return {
        "pilot": pilot,
        "indices": indices,
        "flows": flows,
        "labels": pilot["label"].to_numpy(dtype=np.int64),
        "categories": pilot["attack_cat"].astype(str).to_numpy(),
        "clean_raw": raw_scores,
        "clean_calibrated": calibrated_scores,
        "score_fn": score_fn,
        "predict": predict_raw_and_calibrated,
        "canonical_to_raw": canonical_to_raw,
        "checkpoint": checkpoint,
        "raw_difference": raw_difference,
        "calibrated_difference": calibrated_difference,
    }


def run_sensitivity(context: dict) -> None:
    require(
        not OUTPUT_DIR.exists(),
        f"Refusing to overwrite existing output directory: {OUTPUT_DIR}",
    )

    print("\n========== 9. START CONSERVATIVE SENSITIVITY REVALIDATION ==========")
    print("Execution mode: conservative_sensitivity")
    print("Primary approval: NOT GRANTED")
    print("Original pilot output directory: untouched")
    print("New output directory:", OUTPUT_DIR)
    print("Epsilon values:", EPS_VALUES)
    print("Grid levels:", tuple(LEVELS))
    print("Temporal features: PRESERVED")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=False)

    flows = context["flows"]
    score_fn = context["score_fn"]
    best_flows = flows.copy(deep=True)
    best_scores = context["clean_calibrated"].copy()

    summary_records = []
    category_records = []
    budget_metadata = {}

    for eps in EPS_VALUES:
        print(f"\n========== EPSILON = {eps:.2f} ==========")

        candidate_adv, candidate_scores, _ = grid_attack(
            flows=flows,
            score_fn=score_fn,
            eps=eps,
            levels=LEVELS,
            threshold=THRESHOLD,
            rules_fn=rules,
            execution_mode="conservative_sensitivity",
        )

        improved = candidate_scores < best_scores - 1e-12
        positions = np.flatnonzero(improved)

        if positions.size:
            best_flows.iloc[positions, :] = candidate_adv.iloc[positions, :].to_numpy()
            best_scores[improved] = candidate_scores[improved]

        raw_adv, calibrated_adv = context["predict"](best_flows)

        require(
            raw_adv.shape == (len(flows),)
            and calibrated_adv.shape == (len(flows),),
            "Raw and calibrated predictions must contain one score per observation.",
        )
        require(
            np.isfinite(raw_adv).all() and np.isfinite(calibrated_adv).all(),
            "Non-finite adversarial predictions.",
        )

        score_difference = float(np.max(np.abs(calibrated_adv - best_scores)))
        require(
            score_difference <= SCORE_TOLERANCE,
            "Stored search score differs from reconstructed MLP score.",
        )

        invariant = verify_candidate(flows, best_flows)

        changed_mask = np.any(
            flows.to_numpy(dtype=np.float64)
            != best_flows.to_numpy(dtype=np.float64),
            axis=1,
        )
        score_drop = context["clean_calibrated"] - calibrated_adv

        evaded_mask = (
            (context["clean_calibrated"] >= THRESHOLD)
            & (calibrated_adv < THRESHOLD)
        )

        print("New best observations:", int(improved.sum()))
        print("Changed observations:", int(changed_mask.sum()))
        print("Evasion count:", int(evaded_mask.sum()))
        print("Mean calibrated score drop:", float(score_drop.mean()))
        print("Changed columns:", invariant["changed_columns"])
        print("All 13 validity rules: PASS")
        print("Non-allowlisted features unchanged: PASS")
        print("Temporal features preserved: PASS")

        export = best_flows.rename(
            columns=context["canonical_to_raw"]
        ).copy()

        export.insert(0, "test_row_index", context["indices"])
        export["label"] = context["labels"]
        export["attack_cat"] = context["categories"]
        export["score_clean_raw"] = context["clean_raw"]
        export["score_clean_calibrated"] = context["clean_calibrated"]
        export["score_adv_raw"] = raw_adv
        export["score_adv_calibrated"] = calibrated_adv
        export["score_drop_calibrated"] = score_drop
        export["changed"] = changed_mask
        export["evaded"] = evaded_mask
        export["epsilon"] = float(eps)
        export["execution_mode"] = "conservative_sensitivity"
        export["validity_rules_passed"] = True

        output_path = OUTPUT_DIR / (
            f"cic2017_mlp_attack_pilot_conservative_sensitivity_eps_{eps:.2f}.parquet"
        )
        export.to_parquet(output_path, index=False)

        record = {
            "epsilon": float(eps),
            "pilot_observations": len(flows),
            "changed_observations": int(changed_mask.sum()),
            "new_best_observations": int(improved.sum()),
            "evaded_observations": int(evaded_mask.sum()),
            "evasion_rate_percent": float(100.0 * evaded_mask.mean()),
            "mean_clean_calibrated_score": float(context["clean_calibrated"].mean()),
            "mean_adversarial_calibrated_score": float(calibrated_adv.mean()),
            "mean_calibrated_score_drop": float(score_drop.mean()),
            "maximum_padding_per_data_packet": invariant["maximum_padding_per_data_packet"],
            "maximum_temporal_feature_change": 0.0,
            "changed_columns": json.dumps(invariant["changed_columns"]),
            "all_13_validity_rules_pass": True,
            "non_allowlisted_features_unchanged": True,
            "score_reproduction_max_abs_difference": score_difference,
            "output_file": output_path.name,
        }
        summary_records.append(record)

        for category in sorted(np.unique(context["categories"])):
            mask = context["categories"] == category
            category_records.append({
                "epsilon": float(eps),
                "attack_category": str(category),
                "observations": int(mask.sum()),
                "changed": int(changed_mask[mask].sum()),
                "evaded": int(evaded_mask[mask].sum()),
                "mean_clean_score": float(context["clean_calibrated"][mask].mean()),
                "mean_adversarial_score": float(calibrated_adv[mask].mean()),
                "mean_score_drop": float(score_drop[mask].mean()),
            })

        budget_metadata[str(eps)] = record

    pd.DataFrame(summary_records).to_csv(
        OUTPUT_DIR / "conservative_sensitivity_summary.csv",
        index=False,
    )
    pd.DataFrame(category_records).to_csv(
        OUTPUT_DIR / "conservative_sensitivity_by_category.csv",
        index=False,
    )

    metadata = {
        "experiment": "CIC-IDS2017 MLP original 24-observation conservative sensitivity revalidation",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "execution_mode": "conservative_sensitivity",
        "primary_attack_approval": False,
        "dataset": "CIC-IDS2017 Improved",
        "cohort_size": 24,
        "test_row_indices": context["indices"].tolist(),
        "category_counts": {
            str(category): int(count)
            for category, count in zip(
                *np.unique(context["categories"], return_counts=True)
            )
        },
        "model": "Original CIC-IDS2017 trained MLP",
        "model_input_features": 79,
        "canonical_features": 83,
        "threshold": THRESHOLD,
        "epsilon_values": list(EPS_VALUES),
        "grid_levels": [float(value) for value in LEVELS],
        "cumulative_budget_policy": True,
        "conservative_policy": {
            "padding_related_features": "Reconstructed under tested deterministic formulas",
            "category_b_and_category_c": "Preserved, except the documented padding-only flow_bytes_s policy",
            "delay_and_temporal_features": "Preserved unchanged",
            "delay_only_evasion": "NOT MEASURED by this implementation",
            "combined_operation": "Only conservative padding-related output changes are retained",
            "packet_level_realism": "Not established by aggregate flow-feature reconstruction",
        },
        "clean_score_reproduction_max_raw_difference": context["raw_difference"],
        "clean_score_reproduction_max_calibrated_difference": context["calibrated_difference"],
        "source_artifact_hashes": {
            "clean_pilot": sha256(PILOT_PATH),
            "checkpoint": sha256(CHECKPOINT_PATH),
            "preprocessor": sha256(PREPROCESSOR_PATH),
            "safe_predictions": sha256(SAFE_PREDICTIONS_PATH),
        },
        "source_commit": git_value(["rev-parse", "HEAD"]),
        "git_branch": git_value(["branch", "--show-current"]),
        "packages": {
            package: importlib.metadata.version(package)
            for package in ("numpy", "pandas", "pyarrow", "scikit-learn", "torch")
        },
        "epsilon_results": budget_metadata,
    }

    with (OUTPUT_DIR / "conservative_sensitivity_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=2, allow_nan=False)

    print("\n========== REVALIDATION COMPLETE ==========")
    print("Output directory:", OUTPUT_DIR)
    print("Original pilot directory: NOT MODIFIED")
    print("Original SHAP artifacts: NOT MODIFIED")
    print("Mode: conservative_sensitivity")
    print("Primary approval: NOT GRANTED")
    print("Delay-only evasion: NOT MEASURED")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit or explicitly execute the isolated conservative MLP pilot revalidation."
    )
    parser.add_argument(
        "--execute-sensitivity",
        action="store_true",
        help="Explicitly execute the conservative sensitivity grid and write a new output directory.",
    )
    args = parser.parse_args()

    print("Evasight conservative pilot revalidation")
    print("Project root:", ROOT)

    context = load_and_verify_context()

    if not args.execute_sensitivity:
        print("\nDRY-RUN COMPLETE")
        print("Original 24-observation baseline: VERIFIED")
        print("Attack search: NOT EXECUTED")
        print("Output files: NONE WRITTEN")
        print("To explicitly run the sensitivity experiment, use:")
        print("python scripts/revalidate_mlp_pilot_conservative.py --execute-sensitivity")
        return

    run_sensitivity(context)


if __name__ == "__main__":
    main()
