from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import inspect
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap
import torch
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RUNNER_PATH = ROOT / "scripts/revalidate_mlp_pilot_conservative.py"
BACKGROUND_PATH = ROOT / "artifacts/mlp_full_explanations/cic2017_shap_background_sensitivity_corrected.npz"
HISTORICAL_SHAP_PATH = (
    ROOT / "artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot/"
    "cic2017_mlp_paired_shap.npz"
)
V2_DIR = (
    ROOT / "artifacts/mlp_full_explanations/"
    "cic2017_mlp_attack_pilot_conservative_sensitivity_v2"
)
OUTPUT_DIR = (
    ROOT / "artifacts/mlp_full_explanations/"
    "cic2017_mlp_attack_pilot_conservative_sensitivity_v2_paired_shap"
)

EXPECTED_BACKGROUND_SHA256 = (
    "C7FAE9558FEF172DC372D7AA9DBA2A9002AB604B4C545B5F66A71E9B01439244"
)
EPSILONS = ("0.10", "0.25", "0.50", "1.00")
NSAMPLES = 100000
SEEDS = tuple(range(42, 52))
THRESHOLD = 0.5


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def load_runner():
    spec = importlib.util.spec_from_file_location(
        "evasight_conservative_runner", RUNNER_PATH
    )
    require(spec is not None and spec.loader is not None,
            "Cannot load the conservative revalidation runner.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RawAttackProbability(torch.nn.Module):
    def __init__(self, base_model):
        super().__init__()
        self.base_model = base_model

    def forward(self, numerical):
        return torch.sigmoid(self.base_model(numerical))


def predict_model(model, scaled):
    scaled = np.asarray(scaled, dtype=np.float32)
    require(scaled.ndim == 2 and scaled.shape[1] == 79,
            f"Unexpected scaled input shape: {scaled.shape}")
    require(np.isfinite(scaled).all(), "Scaled inputs contain non-finite values.")

    outputs = []
    with torch.inference_mode():
        for start in range(0, len(scaled), 4096):
            batch = torch.from_numpy(
                np.ascontiguousarray(scaled[start:start + 4096])
            )
            output = torch.sigmoid(model(batch)).squeeze(1)
            outputs.append(output.cpu().numpy())

    result = np.concatenate(outputs).astype(np.float64)
    require(np.isfinite(result).all(), "Model returned non-finite probabilities.")
    return result


def normalize_shap_array(values, expected_shape, label):
    if isinstance(values, list):
        require(len(values) == 1, f"{label}: expected one model output.")
        values = values[0]

    values = np.asarray(values, dtype=np.float64)

    if values.ndim == 3 and values.shape[-1] == 1:
        values = values[:, :, 0]

    require(
        values.shape == expected_shape,
        f"{label}: expected {expected_shape}, received {values.shape}.",
    )
    require(np.isfinite(values).all(), f"{label} contains non-finite values.")
    return values


def calculate_shap(explainer, scaled, raw_probabilities,
                   expected_background_probability, seed, nsamples):
    np.random.seed(seed)
    torch.manual_seed(seed)

    result = explainer.shap_values(
        torch.from_numpy(np.ascontiguousarray(scaled, dtype=np.float32)),
        nsamples=nsamples,
        rseed=seed,
        return_variances=True,
    )

    require(
        isinstance(result, tuple) and len(result) >= 2,
        "SHAP did not return values and variances. Check the installed API.",
    )

    values = normalize_shap_array(
        result[0], scaled.shape, "SHAP values"
    )
    returned_variance = normalize_shap_array(
        result[1], scaled.shape, "SHAP returned variance",
    )

    # Verified against the installed SHAP 0.51.0 PyTorch implementation:
    # returned quantity = sample variance / sqrt(nsamples).
    # Therefore variance of the Monte Carlo mean divides once more by sqrt(N).
    corrected_variance = returned_variance / np.sqrt(nsamples)
    standard_error = np.sqrt(np.maximum(corrected_variance, 0.0))

    residual = (
        raw_probabilities
        - expected_background_probability
        - values.sum(axis=1)
    )

    require(np.isfinite(residual).all(), "Non-finite completeness residual.")

    return {
        "values": values,
        "returned_variance": returned_variance,
        "corrected_variance": corrected_variance,
        "standard_error": standard_error,
        "residual": residual,
    }


def top_k_jaccard(first, second, k=20):
    a = set(np.argsort(np.abs(first))[-k:])
    b = set(np.argsort(np.abs(second))[-k:])
    union = a | b
    return len(a & b) / len(union) if union else 1.0


def prepare():
    require(RUNNER_PATH.is_file(), f"Missing runner: {RUNNER_PATH}")
    require(BACKGROUND_PATH.is_file(), f"Missing background: {BACKGROUND_PATH}")
    require(HISTORICAL_SHAP_PATH.is_file(),
            f"Missing historical SHAP archive: {HISTORICAL_SHAP_PATH}")
    require(V2_DIR.is_dir(), f"Missing v2 experiment directory: {V2_DIR}")
    require(not OUTPUT_DIR.exists(),
            f"Refusing to overwrite existing output: {OUTPUT_DIR}")

    actual_background_hash = sha256(BACKGROUND_PATH)
    require(
        actual_background_hash == EXPECTED_BACKGROUND_SHA256,
        "Corrected SHAP background checksum mismatch.",
    )

    require(shap.__version__ == "0.51.0",
            f"Expected SHAP 0.51.0, found {shap.__version__}.")

    import shap.explainers._gradient as gradient_module
    gradient_class = gradient_module._PyTorchGradient
    source = inspect.getsource(gradient_class.shap_values)
    require(
        "samples.var(0) / np.sqrt(samples.shape[0])" in source,
        "Installed SHAP variance implementation differs from the verified source.",
    )

    print("Corrected background SHA256: MATCH")
    print("SHAP version:", shap.__version__)
    print("Variance implementation: MATCH")
    print("Output directory does not exist: PASS")

    runner = load_runner()
    context = runner.load_and_verify_context()

    checkpoint = torch.load(
        runner.CHECKPOINT_PATH,
        map_location="cpu",
        weights_only=True,
    )
    preprocessor = joblib.load(runner.PREPROCESSOR_PATH)

    numeric_features = list(checkpoint["numeric_features"])
    require(len(numeric_features) == 79, "Expected 79 MLP input features.")
    require(
        numeric_features == list(checkpoint["selected_features"]),
        "Checkpoint feature lists disagree.",
    )

    scaler = preprocessor["standard_scaler"]
    calibrator = preprocessor["isotonic_calibrator"]
    require(scaler.n_features_in_ == 79, "Scaler feature count mismatch.")

    architecture = checkpoint["architecture"]
    model = runner.MLP(
        numeric_features=79,
        categorical_cardinalities=architecture["categorical_cardinalities"],
        dropout=architecture["dropout"],
    )
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    model.eval()

    probability_model = RawAttackProbability(model).eval()

    canonical_to_raw = context["canonical_to_raw"]
    clean_flows = context["flows"]

    clean_model_frame = clean_flows.rename(columns=canonical_to_raw)
    clean_matrix = clean_model_frame.loc[:, numeric_features].to_numpy(
        dtype=np.float32
    )
    clean_scaled = scaler.transform(clean_matrix).astype(np.float32, copy=False)

    clean_raw = predict_model(model, clean_scaled)
    clean_calibrated = np.asarray(
        calibrator.predict(clean_raw), dtype=np.float64
    )

    require(
        np.allclose(clean_raw, context["clean_raw"], rtol=1e-6, atol=1e-6),
        "Clean raw probabilities do not reproduce the verified runner.",
    )
    require(
        np.allclose(
            clean_calibrated, context["clean_calibrated"],
            rtol=1e-6, atol=1e-6,
        ),
        "Clean calibrated probabilities do not reproduce the verified runner.",
    )

    with np.load(BACKGROUND_PATH, allow_pickle=False) as background_archive:
        background = np.asarray(
            background_archive["background_scaled_512"], dtype=np.float32
        )
        background_indices = np.asarray(
            background_archive["background_indices_512"], dtype=np.int64
        )
        background_features = np.asarray(
            background_archive["feature_names"]
        ).astype(str)
        background_seed = int(background_archive["corrected_sampling_seed"])

    require(background.shape == (512, 79), "Expected a 512 x 79 background.")
    require(np.isfinite(background).all(), "Background has non-finite values.")
    require(
        np.array_equal(background_features, np.asarray(numeric_features)),
        "Background feature order differs from the model.",
    )
    require(background_seed == 43, "Unexpected corrected background seed.")

    with np.load(HISTORICAL_SHAP_PATH, allow_pickle=False) as old:
        require(
            np.array_equal(background, old["background_scaled"]),
            "Background values differ from historical paired-SHAP archive.",
        )
        require(
            np.array_equal(background_indices, old["background_indices"]),
            "Background indices differ from historical paired-SHAP archive.",
        )
        require(
            np.array_equal(background_features, old["feature_names"]),
            "Feature names differ from historical paired-SHAP archive.",
        )
        require(
            np.array_equal(context["indices"], old["test_row_indices"]),
            "Historical paired-SHAP row indices differ from the verified cohort.",
        )
        require(
            np.allclose(
                clean_scaled, old["clean_scaled_inputs"],
                rtol=0.0, atol=1e-7,
            ),
            "Reconstructed clean scaled inputs differ from historical inputs.",
        )
        require(
            np.allclose(
                clean_raw, old["clean_raw_probabilities"],
                rtol=1e-6, atol=1e-6,
            ),
            "Clean raw probabilities differ from historical paired-SHAP inputs.",
        )
        require(
            np.allclose(
                clean_calibrated, old["clean_calibrated_probabilities"],
                rtol=1e-6, atol=1e-6,
            ),
            "Clean calibrated probabilities differ from historical archive.",
        )
        historical_expected = float(
            old["background_expected_raw_probability"]
        )

    background_probabilities = predict_model(model, background)
    expected_background_probability = float(
        background_probabilities.mean()
    )
    require(
        abs(expected_background_probability - historical_expected) <= 1e-6,
        "Background expected probability differs from historical paired SHAP.",
    )

    conditions = {
        "clean": {
            "scaled": clean_scaled,
            "raw": clean_raw,
            "calibrated": clean_calibrated,
            "changed": np.zeros(24, dtype=bool),
            "evaded": np.zeros(24, dtype=bool),
            "epsilon": None,
            "source": None,
        }
    }

    raw_feature_columns = [
        canonical_to_raw[name] for name in clean_flows.columns
    ]

    for epsilon in EPSILONS:
        path = V2_DIR / (
            "cic2017_mlp_attack_pilot_conservative_sensitivity_eps_"
            f"{epsilon}.parquet"
        )
        require(path.is_file(), f"Missing v2 Parquet: {path}")
        frame = pd.read_parquet(path)

        require(len(frame) == 24, f"{epsilon}: expected 24 observations.")
        require(
            np.array_equal(
                frame["test_row_index"].to_numpy(dtype=np.int64),
                context["indices"],
            ),
            f"{epsilon}: row indices differ from the original cohort.",
        )
        require(
            np.array_equal(
                frame["attack_cat"].astype(str).to_numpy(),
                context["categories"],
            ),
            f"{epsilon}: attack categories differ from original cohort.",
        )
        require(
            frame["execution_mode"].astype(str).eq(
                "conservative_sensitivity"
            ).all(),
            f"{epsilon}: unexpected execution mode.",
        )

        canonical = runner.canon(
            frame.loc[:, raw_feature_columns]
        ).astype("float64").reset_index(drop=True)

        require(
            list(canonical.columns) == list(clean_flows.columns),
            f"{epsilon}: canonical feature order mismatch.",
        )
        require(canonical.shape == (24, 83),
                f"{epsilon}: unexpected canonical shape.")

        model_frame = canonical.rename(columns=canonical_to_raw)
        matrix = model_frame.loc[:, numeric_features].to_numpy(
            dtype=np.float32
        )
        scaled = scaler.transform(matrix).astype(np.float32, copy=False)

        raw = predict_model(model, scaled)
        calibrated = np.asarray(calibrator.predict(raw), dtype=np.float64)

        require(
            np.allclose(
                raw, frame["score_adv_raw"].to_numpy(dtype=np.float64),
                rtol=1e-6, atol=1e-6,
            ),
            f"{epsilon}: raw probabilities do not reproduce.",
        )
        require(
            np.allclose(
                calibrated,
                frame["score_adv_calibrated"].to_numpy(dtype=np.float64),
                rtol=1e-6, atol=1e-6,
            ),
            f"{epsilon}: calibrated probabilities do not reproduce.",
        )

        changed = np.any(
            canonical.to_numpy(dtype=np.float64)
            != clean_flows.to_numpy(dtype=np.float64),
            axis=1,
        )
        stored_changed = frame["changed"].to_numpy(dtype=bool)
        require(np.array_equal(changed, stored_changed),
                f"{epsilon}: changed flags do not match feature differences.")

        evaded = (clean_calibrated >= THRESHOLD) & (calibrated < THRESHOLD)
        stored_evaded = frame["evaded"].to_numpy(dtype=bool)
        require(np.array_equal(evaded, stored_evaded),
                f"{epsilon}: evasion flags do not match calibrated predictions.")

        conditions[f"eps_{epsilon}"] = {
            "scaled": scaled,
            "raw": raw,
            "calibrated": calibrated,
            "changed": changed,
            "evaded": evaded,
            "epsilon": float(epsilon),
            "source": path,
        }

        print(
            f"epsilon={epsilon}: rows=24, changed={int(changed.sum())}, "
            f"evaded={int(evaded.sum())}, input alignment=PASS"
        )

    with np.load(HISTORICAL_SHAP_PATH, allow_pickle=False) as old:
        feature_names = np.asarray(old["feature_names"]).astype(str)

    require(np.array_equal(feature_names, np.asarray(numeric_features)),
            "Final feature order mismatch.")

    print("Clean model inputs: verified")
    print("512-row background: identical to historical archive")
    print("Background expected raw probability:",
          expected_background_probability)
    print("All four v2 conditions: verified")

    return {
        "runner": runner,
        "context": context,
        "checkpoint": checkpoint,
        "model": model,
        "probability_model": probability_model,
        "background": background,
        "background_indices": background_indices,
        "background_seed": background_seed,
        "background_expected": expected_background_probability,
        "conditions": conditions,
        "feature_names": feature_names,
        "numeric_features": numeric_features,
        "clean_raw_columns": raw_feature_columns,
    }


def run_smoke(prepared):
    print("\n========== SHAP API SMOKE TEST ==========")

    explainer = shap.GradientExplainer(
        prepared["probability_model"],
        torch.from_numpy(prepared["background"]),
    )

    clean = prepared["conditions"]["clean"]
    result = calculate_shap(
        explainer,
        clean["scaled"][:2],
        clean["raw"][:2],
        prepared["background_expected"],
        seed=42,
        nsamples=128,
    )

    print("SHAP output shape:", result["values"].shape)
    print("Variance shape:", result["returned_variance"].shape)
    print("Standard-error shape:", result["standard_error"].shape)
    print("Completeness residuals:", result["residual"].tolist())
    print("All values finite: PASS")
    print("Variance correction: PASS")
    print("Smoke test completed; no files written.")


def run_full(prepared):
    require(not OUTPUT_DIR.exists(),
            f"Refusing to overwrite existing output: {OUTPUT_DIR}")

    print("\n========== FULL PAIRED SHAP RUN ==========")
    print("Integration samples per run:", NSAMPLES)
    print("Independent explanation seeds:", SEEDS)
    print("Conditions:", list(prepared["conditions"]))
    print("Output:", OUTPUT_DIR)

    explainer = shap.GradientExplainer(
        prepared["probability_model"],
        torch.from_numpy(prepared["background"]),
    )

    results = {
        condition: [] for condition in prepared["conditions"]
    }
    reuse_notes = {}

    for seed in SEEDS:
        print(f"\n========== RANDOM SEED {seed} ==========")

        clean = prepared["conditions"]["clean"]
        clean_result = calculate_shap(
            explainer, clean["scaled"], clean["raw"],
            prepared["background_expected"], seed, NSAMPLES,
        )
        results["clean"].append(clean_result)

        for name, condition in prepared["conditions"].items():
            if name == "clean":
                continue

            if np.array_equal(condition["scaled"], clean["scaled"]):
                result = {
                    key: value.copy()
                    for key, value in clean_result.items()
                }
                reuse_notes[name] = "Exact clean-input reuse; no features changed"
            else:
                result = calculate_shap(
                    explainer,
                    condition["scaled"],
                    condition["raw"],
                    prepared["background_expected"],
                    seed,
                    NSAMPLES,
                )
                reuse_notes[name] = "Independently computed with matched seed"

            results[name].append(result)

            print(
                f"{name}: mean absolute completeness residual="
                f"{np.mean(np.abs(result['residual'])):.6f}"
            )

        print(
            "clean: mean absolute completeness residual="
            f"{np.mean(np.abs(clean_result['residual'])):.6f}"
        )

    archive = {
        "feature_names": prepared["feature_names"],
        "test_row_indices": prepared["context"]["indices"],
        "labels": prepared["context"]["labels"],
        "attack_categories": prepared["context"]["categories"].astype(str),
        "background_scaled": prepared["background"],
        "background_indices": prepared["background_indices"],
        "background_selection_seed": np.asarray(prepared["background_seed"]),
        "background_expected_raw_probability": np.asarray(
            prepared["background_expected"], dtype=np.float64
        ),
        "explanation_random_seeds": np.asarray(SEEDS, dtype=np.int64),
        "integration_samples": np.asarray(NSAMPLES, dtype=np.int64),
    }

    summary_records = []
    observation_records = []
    paired_records = []

    clean_mean_values = np.mean(
        np.stack([r["values"] for r in results["clean"]]), axis=0
    )

    for name, condition in prepared["conditions"].items():
        runs = results[name]

        values_by_seed = np.stack([r["values"] for r in runs])
        returned_by_seed = np.stack(
            [r["returned_variance"] for r in runs]
        )
        variance_by_seed = np.stack(
            [r["corrected_variance"] for r in runs]
        )
        standard_error_by_seed = np.stack(
            [r["standard_error"] for r in runs]
        )
        residual_by_seed = np.stack([r["residual"] for r in runs])

        mean_values = values_by_seed.mean(axis=0)
        ensemble_residual = (
            condition["raw"]
            - prepared["background_expected"]
            - mean_values.sum(axis=1)
        )

        total_sums_by_seed = values_by_seed.sum(axis=2)
        total_sum_seed_sd = np.std(
            total_sums_by_seed, axis=0, ddof=1
        )
        total_sum_seed_se = total_sum_seed_sd / np.sqrt(len(SEEDS))

        ensemble_variance = variance_by_seed.mean(axis=0) / len(SEEDS)
        ensemble_feature_se = np.sqrt(np.maximum(ensemble_variance, 0.0))

        archive[f"{name}_scaled_inputs"] = condition["scaled"]
        archive[f"{name}_raw_probabilities"] = condition["raw"]
        archive[f"{name}_calibrated_probabilities"] = condition["calibrated"]
        archive[f"{name}_shap_values_by_seed"] = values_by_seed
        archive[f"{name}_returned_variance_quantity_by_seed"] = returned_by_seed
        archive[f"{name}_corrected_variance_of_mean_by_seed"] = variance_by_seed
        archive[f"{name}_corrected_standard_errors_by_seed"] = standard_error_by_seed
        archive[f"{name}_completeness_residual_by_seed"] = residual_by_seed
        archive[f"{name}_mean_shap_values"] = mean_values
        archive[f"{name}_mean_corrected_standard_errors"] = ensemble_feature_se
        archive[f"{name}_ensemble_completeness_residual"] = ensemble_residual
        archive[f"{name}_total_attribution_seed_sd"] = total_sum_seed_sd
        archive[f"{name}_total_attribution_seed_se"] = total_sum_seed_se
        archive[f"{name}_changed"] = condition["changed"]
        archive[f"{name}_evaded"] = condition["evaded"]

        abs_residual = np.abs(ensemble_residual)
        summary_records.append({
            "condition": name,
            "epsilon": condition["epsilon"],
            "observations": len(condition["raw"]),
            "changed_observations": int(condition["changed"].sum()),
            "evaded_observations": int(condition["evaded"].sum()),
            "integration_samples_per_seed": NSAMPLES,
            "independent_seeds": len(SEEDS),
            "mean_absolute_completeness_residual": float(abs_residual.mean()),
            "median_absolute_completeness_residual": float(np.median(abs_residual)),
            "p90_absolute_completeness_residual": float(np.percentile(abs_residual, 90)),
            "maximum_absolute_completeness_residual": float(abs_residual.max()),
            "mean_per_seed_absolute_residual": float(
                np.mean(np.abs(residual_by_seed))
            ),
            "mean_total_attribution_seed_sd": float(total_sum_seed_sd.mean()),
            "mean_total_attribution_seed_se": float(total_sum_seed_se.mean()),
            "observations_residual_within_seed_se": int(
                np.sum(abs_residual <= total_sum_seed_se)
            ),
            "reuse_note": reuse_notes.get(name, "Clean reference computation"),
        })

        for i, row_index in enumerate(prepared["context"]["indices"]):
            observation_records.append({
                "condition": name,
                "epsilon": condition["epsilon"],
                "test_row_index": int(row_index),
                "attack_category": str(prepared["context"]["categories"][i]),
                "label": int(prepared["context"]["labels"][i]),
                "changed": bool(condition["changed"][i]),
                "evaded": bool(condition["evaded"][i]),
                "raw_probability": float(condition["raw"][i]),
                "calibrated_probability": float(condition["calibrated"][i]),
                "mean_absolute_shap": float(np.mean(np.abs(mean_values[i]))),
                "shap_l1_norm": float(np.abs(mean_values[i]).sum()),
                "completeness_residual": float(ensemble_residual[i]),
                "total_attribution_seed_sd": float(total_sum_seed_sd[i]),
                "total_attribution_seed_se": float(total_sum_seed_se[i]),
            })

        if name != "clean":
            for i, row_index in enumerate(prepared["context"]["indices"]):
                clean_abs = np.abs(clean_mean_values[i])
                adv_abs = np.abs(mean_values[i])
                correlation = float(
                    spearmanr(clean_abs, adv_abs).statistic
                )

                paired_records.append({
                    "epsilon": condition["epsilon"],
                    "test_row_index": int(row_index),
                    "attack_category": str(prepared["context"]["categories"][i]),
                    "changed": bool(condition["changed"][i]),
                    "evaded": bool(condition["evaded"][i]),
                    "clean_mean_absolute_shap": float(clean_abs.mean()),
                    "adversarial_mean_absolute_shap": float(adv_abs.mean()),
                    "mean_absolute_attribution_difference": float(
                        np.mean(np.abs(mean_values[i] - clean_mean_values[i]))
                    ),
                    "relative_l1_attribution_difference": float(
                        np.abs(mean_values[i] - clean_mean_values[i]).sum()
                        / max(np.abs(clean_mean_values[i]).sum(), 1e-12)
                    ),
                    "spearman_absolute_attribution_rank": correlation,
                    "top20_absolute_attribution_jaccard": top_k_jaccard(
                        clean_mean_values[i], mean_values[i], 20
                    ),
                    "clean_completeness_residual": float(
                        archive["clean_ensemble_completeness_residual"][i]
                    ) if "clean_ensemble_completeness_residual" in archive
                    else float(
                        prepared["conditions"]["clean"]["raw"][i]
                        - prepared["background_expected"]
                        - clean_mean_values[i].sum()
                    ),
                    "adversarial_completeness_residual": float(
                        ensemble_residual[i]
                    ),
                    "adversarial_total_attribution_seed_se": float(
                        total_sum_seed_se[i]
                    ),
                })

    metadata = {
        "experiment": (
            "New reconstructed paired SHAP analysis for CIC-IDS2017 "
            "conservative-sensitivity v2"
        ),
        "historical_generator_recovered": False,
        "method": "SHAP GradientExplainer",
        "model_output_explained": "Raw MLP attack probability before isotonic calibration",
        "evasion_score": "Isotonic-calibrated MLP attack probability",
        "dataset": "CIC-IDS2017 Improved",
        "cohort_size": 24,
        "test_row_indices": prepared["context"]["indices"].tolist(),
        "feature_count": 79,
        "background_size": 512,
        "background_selection_seed": prepared["background_seed"],
        "background_sha256": sha256(BACKGROUND_PATH),
        "background_identical_to_historical_paired_archive": True,
        "background_expected_raw_probability": prepared["background_expected"],
        "integration_samples_per_seed": NSAMPLES,
        "explanation_random_seeds": list(SEEDS),
        "independent_seed_repeats": len(SEEDS),
        "variance_correction": (
            "SHAP 0.51.0 returns sample variance divided by sqrt(N); "
            "variance of Monte Carlo mean divides returned quantity by sqrt(N)."
        ),
        "total_attribution_uncertainty": (
            "Empirical standard deviation across 10 independent seed runs; "
            "this is a repeatability diagnostic, not a formal confidence interval."
        ),
        "primary_attack_approval": False,
        "sensitivity_only": True,
        "delay_only_evasion": "NOT MEASURED",
        "packet_level_realism": (
            "Not established by aggregate flow-feature reconstruction."
        ),
        "output_reconstruction": (
            "This is a new documented computation, not a claimed exact "
            "reproduction of the unavailable historical SHAP generator."
        ),
        "reuse_notes": reuse_notes,
        "source_hashes": {
            "checkpoint": sha256(prepared["runner"].CHECKPOINT_PATH),
            "preprocessor": sha256(prepared["runner"].PREPROCESSOR_PATH),
            "clean_pilot": sha256(prepared["runner"].PILOT_PATH),
            "historical_paired_shap": sha256(HISTORICAL_SHAP_PATH),
            "corrected_background": sha256(BACKGROUND_PATH),
            **{
                f"v2_{eps}": sha256(
                    V2_DIR / (
                        "cic2017_mlp_attack_pilot_conservative_sensitivity_eps_"
                        f"{eps}.parquet"
                    )
                )
                for eps in EPSILONS
            },
        },
        "packages": {
            package: importlib.metadata.version(package)
            for package in (
                "numpy", "pandas", "pyarrow", "scikit-learn",
                "torch", "shap", "scipy",
            )
        },
        "summary": summary_records,
    }

    # Create the output directory only after all SHAP computations succeed.
    require(not OUTPUT_DIR.exists(),
            f"Refusing to overwrite existing output: {OUTPUT_DIR}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=False)

    np.savez_compressed(
        OUTPUT_DIR / "cic2017_mlp_paired_shap_conservative_sensitivity_v2.npz",
        **archive,
    )
    pd.DataFrame(summary_records).to_csv(
        OUTPUT_DIR / "paired_shap_summary.csv", index=False
    )
    pd.DataFrame(observation_records).to_csv(
        OUTPUT_DIR / "paired_shap_by_observation.csv", index=False
    )
    pd.DataFrame(paired_records).to_csv(
        OUTPUT_DIR / "paired_shap_paired_metrics_by_observation.csv",
        index=False,
    )

    with (OUTPUT_DIR / "paired_shap_metadata.json").open(
        "w", encoding="utf-8"
    ) as stream:
        json.dump(metadata, stream, indent=2, allow_nan=False)

    print("\n========== PAIRED SHAP COMPLETE ==========")
    print("Output directory:", OUTPUT_DIR)
    print("New artifacts written:", 5)
    print("Historical paired-SHAP artifacts: untouched")
    print("V2 attack artifacts: untouched")
    print("Primary attack approval: NOT GRANTED")
    print("Delay-only evasion: NOT MEASURED")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("preflight", "smoke", "run"),
        default="preflight",
    )
    args = parser.parse_args()

    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)

    prepared = prepare()

    if args.mode == "preflight":
        print("\nPreflight passed. No SHAP values computed; no files written.")
    elif args.mode == "smoke":
        run_smoke(prepared)
    else:
        run_full(prepared)


if __name__ == "__main__":
    main()
