"""Bounded genuine SHAP candidates for the committed original-flow model."""

import copy
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from .phase8_model import INPUTS, ROOT, rows, trusted

FREEZE = ROOT / "docs/audit/phase10b_freeze.json"
DEVELOPMENT = ROOT / "docs/audit/phase10b_development.json"
PROTOCOL = ROOT / "docs/phase10b_protocol.md"
SHAP_VERSION = "0.51.0"
PERMUTATIONS = (4, 16)


def file_digest(path):
    import hashlib

    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def permutation(predict, reference, observation, seed, budget):
    import shap

    masker = shap.maskers.Independent(reference, max_samples=len(reference))
    explainer = shap.PermutationExplainer(predict, masker, seed=seed)
    result = explainer(observation[None, :], max_evals=budget * (2 * observation.size + 1), batch_size=256)
    if result.values.shape != (1, observation.size) or result.base_values.shape != (1,):
        raise ValueError("Unexpected permutation SHAP output shape")
    return result.values[0], float(result.base_values[0])


def probability_wrapper(model):
    from torch import nn

    return nn.Sequential(model, nn.Sigmoid()).eval()


def verify_wrapper(bundle, scaled):
    import torch

    with torch.no_grad():
        output = probability_wrapper(bundle.model)(torch.from_numpy(scaled)).numpy()
    if output.shape != (len(scaled), 1):
        raise ValueError("Unexpected raw probability wrapper shape")
    error = float(np.max(np.abs(output[:, 0] - bundle.predict(scaled))))
    if error > 1e-7:
        raise ValueError("Raw probability wrapper parity failed")
    return error


def explain(algorithm, setting, seed, bundle, reference, observation):
    import shap
    import torch

    if shap.__version__ != SHAP_VERSION:
        raise ValueError("Unqualified SHAP version")
    started = perf_counter()
    raw = float(bundle.predict(observation[None, :])[0])
    reference_scores = bundle.predict(reference).astype(np.float64)
    base = float(reference_scores.mean())
    fields = {}
    if algorithm == "permutation":
        weights, base = permutation(bundle.predict, reference, observation, seed, setting)
        if not np.isclose(base, reference_scores.mean(), rtol=0, atol=1e-7):
            raise ValueError("Permutation background output disagrees with bundle")
    else:
        model = probability_wrapper(bundle.model)
        if algorithm == "deep-functional":
            class FunctionalProbability(torch.nn.Module):
                def __init__(self, network):
                    super().__init__()
                    self.network = network

                def forward(self, data):
                    return torch.sigmoid(self.network(data))

            model = FunctionalProbability(bundle.model).eval()
        reference_tensor = torch.from_numpy(reference)
        sample = torch.from_numpy(observation[None, :])
        if algorithm in {"deep", "deep-functional"}:
            explainer = shap.DeepExplainer(model, reference_tensor)
            values = explainer.shap_values(sample, check_additivity=True)
            base = float(explainer.expected_value[0])
        elif algorithm == "gradient":
            explainer = shap.GradientExplainer(model, reference_tensor, batch_size=64)
            values = explainer.shap_values(sample, nsamples=setting, rseed=seed)
            rng = np.random.RandomState(seed)
            sampled = []
            for _ in range(setting):
                sampled.append(rng.choice(len(reference)))
                rng.uniform()
            fields["reference_sampling_component"] = float(reference_scores[sampled].mean() - base)
        else:
            raise ValueError("Unknown SHAP algorithm")
        if np.shape(values) != (1, observation.size, 1):
            raise ValueError("Unexpected PyTorch SHAP output shape")
        weights = values[0, :, 0]
    residual = raw - base - float(np.sum(weights, dtype=np.float64))
    if "reference_sampling_component" in fields:
        fields["integration_component"] = residual - fields["reference_sampling_component"]
    if not np.all(np.isfinite(weights)) or not np.isfinite(residual):
        raise ValueError("Nonfinite SHAP result")
    return {
        "algorithm": algorithm, "setting": setting, "seed": seed, "base_value": base,
        "explained_probability": raw, "residual": residual, "weights": weights.tolist(),
        "quality_pass": abs(residual) <= 0.02, "compute_seconds": perf_counter() - started,
        **fields,
    }


def reference_ids(seed):
    import pyarrow.parquet as pq

    count = pq.ParquetFile(trusted("train")).metadata.num_rows
    return np.random.default_rng(seed).choice(count, 32, replace=False).tolist()


def pick_originals(labels, excluded, seed, per_label):
    rng = np.random.default_rng(seed)
    return [
        position
        for label in (0, 1)
        for position in rng.choice(
            np.setdiff1d(np.flatnonzero(labels == label), sorted(excluded)), per_label, replace=False,
        ).tolist()
    ]


def measure(bundle, algorithm, setting, reference, frame, positions):
    from .phase8_worker import SEEDS, summarize

    attempts = []
    failures = []
    for position, observation in zip(positions, bundle.scale(frame), strict=True):
        case = []
        for seed in SEEDS:
            try:
                case.append({"observation": position, **explain(algorithm, setting, seed, bundle, reference, observation)})
            except (AssertionError, ValueError) as exc:
                failures.append({"observation": position, "seed": seed, "error": str(exc)})
                case.append(None)
        attempts.append(case)
    return {"summary": summarize(attempts, "shap"), "attempts": attempts, "errors": failures}


def develop(bundle):
    import pyarrow.parquet as pq
    import torch
    from scipy.stats import spearmanr

    release = json.loads((ROOT / "application/phase8_qualification.json").read_bytes())
    prior = {
        "phase8": release["development_ids"],
        "phase9": json.loads((ROOT / "docs/audit/phase9_explanation_screen.json").read_bytes())["validation_positions"],
        "phase6_adaptive": json.loads(trusted("prior-adaptive").read_bytes())["validation_ids"],
    }
    for name, method in json.loads(trusted("prior-final").read_bytes())["methods"].items():
        prior[f"phase6_{name}"] = method["registry"]["development_ids"]
    excluded = set().union(*prior.values())
    labels = pq.read_table(trusted("val"), columns=["label"]).column(0).to_numpy()
    positions = pick_originals(labels, excluded, 100203, 2)
    frame = rows("val", positions, bundle.features)
    ids, alternate = reference_ids(100201), reference_ids(100202)
    reference = bundle.scale(rows("train", ids, bundle.features))
    secondary = bundle.scale(rows("train", alternate, bundle.features))
    combined = np.vstack((reference, bundle.scale(frame)))
    parity = verify_wrapper(bundle, combined)
    with torch.no_grad():
        fp64 = probability_wrapper(copy.deepcopy(bundle.model).double())(torch.from_numpy(combined).double())
    precision = float(np.max(np.abs(fp64.numpy().ravel() - bundle.predict(combined))))
    methods = {}
    for algorithm, setting in [("gradient", 4096), ("deep", 1), ("deep-functional", 1),
                               *[("permutation", n) for n in PERMUTATIONS]]:
        started = perf_counter()
        count = 1 if algorithm == "deep-functional" else len(positions)
        methods[f"{algorithm}-{setting}"] = {
            **measure(bundle, algorithm, setting, reference, frame.iloc[:count], positions[:count]),
            "wall_seconds": perf_counter() - started,
        }
    comparisons = []
    for low, high in zip(methods["permutation-4"]["attempts"], methods["permutation-16"]["attempts"], strict=True):
        for a, b in zip(low[:2], high[:2], strict=True):
            if a is None or b is None:
                continue
            x, y = np.asarray(a["weights"]), np.asarray(b["weights"])
            rank = float(spearmanr(np.abs(x), np.abs(y)).statistic) if np.ptp(np.abs(x)) and np.ptp(np.abs(y)) else None
            comparisons.append({
                "observation": a["observation"], "seed": a["seed"], "rank": rank,
                "relative_l1": float(np.abs(x - y).sum() / np.abs(y).sum()) if np.any(y) else None,
            })
    return {
        "observations": positions, "prior_validation_positions": prior, "features": bundle.features,
        "background": ids, "alternate_background": alternate, "inputs": {k: INPUTS[k][1] for k in ("train", "val", "model", "scaler")},
        "reference_mean": float(bundle.predict(reference).astype(np.float64).mean()),
        "alternate_reference_mean": float(bundle.predict(secondary).astype(np.float64).mean()),
        "wrapper_max_error": parity, "float64_max_error": precision,
        "methods": methods, "permutation_convergence": comparisons,
        "shap_version": SHAP_VERSION, "torch_version": torch.__version__,
    }


def freeze():
    from .phase8_worker import SEEDS

    development = json.loads(DEVELOPMENT.read_bytes())
    methods = development["methods"]
    comparisons = development["permutation_convergence"]
    small_converged = (
        len(comparisons) == 8 and all(x["rank"] is not None and x["relative_l1"] is not None for x in comparisons)
        and np.median([x["rank"] for x in comparisons]) >= .95
        and np.median([x["relative_l1"] for x in comparisons]) <= .15
    )

    def eligible(key):
        s = methods[key]["summary"]
        return (
            s["passes"] == 8 and s["numeric_failures"] == 0
            and s["replay_comparisons"] == s["rank_comparisons"] == 4
            and s["max_replay_error"] <= 1e-7 and s["median_rank"] >= .8
        )

    candidates = (["permutation-4"] if small_converged else []) + ["permutation-16", "gradient-4096"]
    selected = next((key for key in candidates if eligible(key)), None)
    if selected is None:
        raise ValueError("No stochastic candidate passed the frozen development gate")
    algorithm, setting = selected.split("-")
    release = json.loads((ROOT / "application/phase8_qualification.json").read_bytes())
    prior = {
        "historical_ledger": json.loads(trusted("ledger").read_bytes())["conservative_exclusion_ids"],
        "phase8": [row["position"] for row in release["observations"]],
        "phase9": json.loads((ROOT / "docs/audit/phase9_original_flow_replay.json").read_bytes())["positions"],
    }
    for name, method in json.loads(trusted("prior-final").read_bytes())["methods"].items():
        prior[f"phase6_{name}"] = method["registry"].get("test_ids", [])
    with np.load(trusted("reference"), allow_pickle=False) as scores:
        observations = pick_originals(scores["labels"], set().union(*prior.values()), 100204, 3)
    return {
        "version": 1, "algorithm": algorithm, "setting": int(setting), "seeds": list(SEEDS),
        "test_prior_positions": prior, "validation_prior_positions": development["prior_validation_positions"],
        "validation_development_positions": development["observations"], "observations": observations,
        "background": development["background"], "reference_mean": development["reference_mean"],
        "features": development["features"], "shap_version": SHAP_VERSION, "torch_version": development["torch_version"],
        "inputs": {k: INPUTS[k][1] for k in ("model", "scaler", "train", "test", "reference")},
        "protocol_sha256": file_digest(PROTOCOL), "development_sha256": file_digest(DEVELOPMENT),
        "source_sha256": {p.name: file_digest(p) for p in (Path(__file__),)},
    }


def qualify(bundle):
    from .phase8_worker import qualification_summary

    frozen = json.loads(FREEZE.read_bytes())
    if frozen["protocol_sha256"] != file_digest(PROTOCOL) or frozen["development_sha256"] != file_digest(DEVELOPMENT):
        raise ValueError("Frozen protocol or development evidence changed")
    if frozen["source_sha256"][Path(__file__).name] != file_digest(Path(__file__)):
        raise ValueError("Frozen SHAP implementation changed")
    positions = frozen["observations"]
    frame = rows("test", positions, [*bundle.features, "label", "attack_cat"])
    with np.load(trusted("reference"), allow_pickle=False) as scores:
        if (not np.array_equal(frame.label, scores["labels"][positions])
                or not np.array_equal(frame.attack_cat, scores["attack_categories"][positions])):
            raise ValueError("Qualification original identity mismatch")
        raw, calibrated = bundle.scores(frame)
        parity = {
            name: float(np.max(np.abs(output - scores[f"{name}_probabilities"][positions])))
            for name, output in (("raw", raw), ("calibrated", calibrated))
        }
        if max(parity.values()) > 1e-6:
            raise ValueError("Qualification prediction parity failed")
    reference = bundle.scale(rows("train", frozen["background"], bundle.features))
    wrapper_error = verify_wrapper(bundle, np.vstack((reference, bundle.scale(frame))))
    algorithm, setting = frozen["algorithm"], frozen["setting"]
    results = measure(bundle, algorithm, setting, reference, frame, positions)
    summary, state = qualification_summary(
        results["attempts"], "shap", positions, len(bundle.features), setting, algorithm=algorithm,
    )
    return {
        "version": 1, "freeze_sha256": file_digest(FREEZE), "algorithm": algorithm, "setting": setting,
        "state": state, "summary": summary, "attempts": results["attempts"], "errors": results["errors"],
        "prediction_max_error": parity, "wrapper_max_error": wrapper_error,
    }
