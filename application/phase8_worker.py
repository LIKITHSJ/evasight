"""Fixed-schema numerical worker. Started behind the Phase 8 resource guard."""

import ctypes
import importlib.metadata
import json
import math
import os
import sys
import threading
import time
from numbers import Real
from time import perf_counter

from .phase8_model import INPUTS, MODEL_ID, PARITY_ATOL, ROOT, THRESHOLD, Bundle, rows, trusted

SETTINGS = {"shap": (1024, 4096), "lime": (1.0, 0.5)}
SEEDS = (42, 43, 42)
RELEASE = ROOT / "application/phase8_qualification.json"


def background(bundle):
    import numpy as np

    ids = np.random.default_rng(81802).choice(4096, 128, replace=False).tolist()
    return bundle.scale(rows("train", ids, bundle.features)), ids


def explanation(method, setting, seed, bundle, reference, observation):
    import numpy as np

    started = perf_counter()
    probability = float(bundle.predict(observation[None, :])[0])
    result = {"seed": seed, "setting": setting, "explained_probability": probability}
    if method == "shap":
        import shap
        import torch

        if shap.__version__ != "0.51.0":
            raise ValueError("SHAP version differs from the qualification build")

        class Probability(torch.nn.Module):
            def __init__(self, model):
                super().__init__()
                self.model = model

            def forward(self, data):
                return torch.sigmoid(self.model(data)).reshape(-1, 1)

        model = Probability(bundle.model).eval()
        explainer = shap.GradientExplainer(model, torch.from_numpy(reference), batch_size=64)
        weights = np.asarray(explainer.shap_values(
            torch.from_numpy(observation[None, :]), nsamples=setting, rseed=seed,
        ))
        if weights.shape != (1, observation.size, 1):
            raise ValueError("Unexpected SHAP output shape")
        weights = weights[0, :, 0]
        expected = float(bundle.predict(reference).mean())
        residual = probability - expected - float(weights.sum())
        result.update(base_value=expected, residual=residual, quality_pass=abs(residual) <= 0.02)
    else:
        from lime.lime_tabular import LimeTabularExplainer
        from sklearn.linear_model import Ridge
        from sklearn.metrics import r2_score

        if importlib.metadata.version("lime") != "0.2.0.1":
            raise ValueError("LIME version differs from the qualification build")

        def neighborhood(random_seed):
            evaluator = LimeTabularExplainer(
                reference, discretize_continuous=False, feature_selection="none",
                kernel_width=0.75 * np.sqrt(observation.size) * setting, random_state=random_seed,
            )
            design, samples = evaluator._LimeTabularExplainer__data_inverse(observation, 1024)
            scaled = (design - evaluator.scaler.mean_) / evaluator.scaler.scale_
            weight = evaluator.base.kernel_fn(np.linalg.norm(scaled - scaled[0], axis=1))
            return scaled, bundle.predict(samples), weight

        x, y, w = neighborhood(seed)
        hold, output, test_weights = neighborhood(seed + 10000)
        fit = Ridge(alpha=1).fit(x, y, sample_weight=w)
        hold, output, test_weights = hold[1:], output[1:], test_weights[1:]
        variance = np.average(
            (output - np.average(output, weights=test_weights)) ** 2, weights=test_weights,
        )
        heldout = (
            float(r2_score(output, fit.predict(hold), sample_weight=test_weights))
            if variance > 1e-12 else None
        )
        anchor = abs(float(fit.predict(x[:1])[0]) - probability)
        weights = fit.coef_
        result.update(
            fitted_r2=float(fit.score(x, y, sample_weight=w)), heldout_r2=heldout, anchor_error=anchor,
            quality_pass=heldout is not None and heldout >= 0.5 and anchor <= 0.05,
        )
    if not np.isfinite(weights).all() or not weights.any():
        result["quality_pass"] = False
        result["weights"] = None
    else:
        result["weights"] = weights.tolist()
    result["compute_seconds"] = perf_counter() - started
    return result


def finite_number(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def valid_measurement(entry, method):
    if not isinstance(entry, dict) or type(entry.get("quality_pass")) is not bool:
        return False
    values = entry.get("weights")
    if not isinstance(values, list) or len(values) < 2 or not all(map(finite_number, values)):
        return False
    required = ("residual",) if method == "shap" else ("heldout_r2", "fitted_r2", "anchor_error")
    optional = ("base_value", "explained_probability", "compute_seconds")
    measurements = [entry.get(key) for key in required]
    measurements.extend(entry[key] for key in optional if key in entry)
    return all(map(finite_number, measurements))


def passes_quality(entry, method):
    if entry.get("quality_pass") is not True:
        return False
    if method == "shap":
        return abs(entry["residual"]) <= 0.02
    return entry["heldout_r2"] >= 0.5 and 0 <= entry["anchor_error"] <= 0.05


def summarize(attempts, method):
    import numpy as np
    from scipy.stats import spearmanr

    distinct = [entry for case in attempts for entry in case[:2]]
    valid = [entry for entry in distinct if valid_measurement(entry, method)]
    replay, rank, overlaps = [], [], []
    for case in attempts:
        if len(case) not in (2, 3):
            continue
        if all(valid_measurement(entry, method) for entry in case[:2]):
            a, b = (np.abs(np.asarray(entry["weights"], dtype=float)) for entry in case[:2])
            if a.shape == b.shape:
                if np.ptp(a) and np.ptp(b):
                    coefficient = float(spearmanr(a, b).statistic)
                    if np.isfinite(coefficient):
                        rank.append(coefficient)
                x, y = (set(np.argsort(-v, kind="stable")[:10]) for v in (a, b))
                overlaps.append(len(x & y) / len(x | y))
        if len(case) == 3 and all(valid_measurement(case[i], method) for i in (0, 2)):
            first, repeated = (np.asarray(case[i]["weights"], dtype=float) for i in (0, 2))
            if first.shape == repeated.shape:
                with np.errstate(over="ignore"):
                    error = float(np.max(np.abs(first - repeated)))
                if np.isfinite(error):
                    replay.append(error)
    key = "residual" if method == "shap" else "heldout_r2"
    quality_values = [abs(e[key]) if method == "shap" else e[key] for e in valid]
    summary = {
        "calls": sum(map(len, attempts)), "distinct_calls": len(distinct),
        "passes": sum(passes_quality(e, method) for e in valid),
        "numeric_failures": sum(not valid_measurement(e, method) for case in attempts for e in case),
        "replay_comparisons": len(replay),
        "rank_comparisons": len(rank),
        "undefined_rank_comparisons": len(attempts) - len(rank),
        "median_quality_metric": float(np.median(quality_values)) if quality_values else None,
        "median_rank": float(np.median(rank)) if rank else None,
        "median_top10_overlap": float(np.median(overlaps)) if overlaps else None,
        "max_replay_error": max(replay, default=None),
        "compute_seconds": sum(e.get("compute_seconds", 0) for case in attempts for e in case
                               if valid_measurement(e, method)),
    }
    if method == "lime":
        for key in ("anchor_error", "fitted_r2"):
            summary[f"median_{key}"] = float(np.median([e[key] for e in valid])) if valid else None
    else:
        summary["maximum_absolute_residual"] = max(quality_values, default=None)
    return summary


def qualification_record(entry, method, observation, seed, feature_count, setting):
    required = {"compute_seconds", "explained_probability"}
    if method == "shap":
        required.add("base_value")
    return (
        valid_measurement(entry, method)
        and required <= entry.keys()
        and len(entry["weights"]) == feature_count
        and type(entry.get("observation")) is int and entry["observation"] == observation
        and type(entry.get("seed")) is int and entry["seed"] == seed
        and type(entry.get("setting")) is type(setting) and entry["setting"] == setting
    )


def qualification_summary(attempts, method, observation_ids, feature_count, setting, *, algorithm=None):
    """Apply frozen gates only to a complete, correctly identified cohort."""
    final = summarize(attempts, method)
    count = len(observation_ids)
    if method == "shap" and algorithm == "permutation":
        from .phase10b_shap import PERMUTATIONS

        allowed_settings = PERMUTATIONS
    else:
        allowed_settings = SETTINGS[method] if algorithm is None or (method, algorithm) == ("shap", "gradient") else ()
    complete = (
        finite_number(setting) and setting in allowed_settings
        and count == len(set(observation_ids)) == len(attempts) == 6
        and all(
            len(case) == len(SEEDS)
            and all(qualification_record(entry, method, observation, seed, feature_count, setting)
                    and entry.get("algorithm") == algorithm
                    for entry, seed in zip(case, SEEDS, strict=True))
            for observation, case in zip(observation_ids, attempts, strict=True)
        )
    )
    accounted = (
        complete and final["numeric_failures"] == 0
        and final["replay_comparisons"] == final["rank_comparisons"] == count
    )
    accepted = (
        accounted and final["passes"] == 12
        and all(passes_quality(case[2], method) for case in attempts)
        and final["max_replay_error"] <= 1e-7 and final["median_rank"] >= 0.8
    )
    final["expected_observations"] = count
    final["complete_records"] = complete
    return final, "qualified" if accepted else "experimental" if accounted else "disabled"


def qualify(bundle):
    import numpy as np
    import pyarrow.parquet as pq

    rng = np.random.default_rng(81801)
    excluded = json.loads(trusted("ledger").read_text())["conservative_exclusion_ids"]
    with np.load(trusted("reference"), allow_pickle=False) as saved:
        ids = [
            sorted(rng.choice(np.setdiff1d(np.flatnonzero(saved["labels"] == label), excluded),
                              size=16, replace=False).tolist())
            for label in (0, 1)
        ]
        positions = ids[0] + ids[1]
        frame = rows("test", positions, [*bundle.features, "label", "attack_cat"])
        if not np.array_equal(frame.label, saved["labels"][positions]) or not np.array_equal(
            frame.attack_cat, saved["attack_categories"][positions],
        ):
            raise ValueError("Reference identity alignment failed")
        raw, calibrated = bundle.scores(frame)
        parity = {}
        for name, actual in (("raw", raw), ("calibrated", calibrated)):
            reference = saved[f"{name}_probabilities"][positions]
            discrepancy = np.abs(actual - reference)
            parity[name] = {
                "maximum_delta": float(discrepancy.max()), "median_delta": float(np.median(discrepancy)),
                "threshold_agreement": int(np.count_nonzero((actual >= THRESHOLD) == (reference >= THRESHOLD))),
            }
            if discrepancy.max() > PARITY_ATOL or parity[name]["threshold_agreement"] != len(positions):
                raise ValueError("Frozen numerical parity gate failed")
    prior = json.loads(trusted("prior-adaptive").read_text())["validation_ids"]
    prior += json.loads(trusted("prior-final").read_text())["methods"]["shap"]["registry"]["development_ids"]
    labels = pq.read_table(trusted("val"), columns=["label"]).column(0).to_numpy()
    dev_ids = [
        pos for label in (0, 1) for pos in rng.choice(
            np.setdiff1d(np.flatnonzero(labels == label), prior), size=2, replace=False,
        ).tolist()
    ]
    dev = bundle.scale(rows("val", dev_ids, bundle.features))
    qualification_ids = ids[0][:3] + ids[1][:3]
    hold = bundle.scale(frame.loc[qualification_ids])
    training, background_ids = background(bundle)
    methods = {}
    for method, settings in SETTINGS.items():
        development = []
        for setting in settings:
            attempts = [[explanation(method, setting, seed, bundle, training, row)
                         for seed in SEEDS[:2]] for row in dev]
            development.append({"setting": setting, **summarize(attempts, method)})

        def rank(item, method=method, settings=settings):
            metric = item["median_quality_metric"]
            oriented = (metric if method == "lime" else -metric) if metric is not None else -np.inf
            return item["passes"], oriented, -settings.index(item["setting"])

        setting = max(development, key=rank)["setting"]
        attempts = [
            [{"observation": observation, **explanation(method, setting, seed, bundle, training, row)}
             for seed in SEEDS]
            for observation, row in zip(qualification_ids, hold, strict=True)
        ]
        final, state = qualification_summary(attempts, method, qualification_ids, len(bundle.features), setting)
        methods[method] = {
            "setting": setting, "development": development, "qualification": final, "state": state,
        }
    return {
        "parity": parity, "threshold": THRESHOLD, "tolerance": PARITY_ATOL,
        "features": bundle.features, "background_ids": background_ids,
        "observations": [
            {"position": pos, "label": int(frame.loc[pos, "label"]), "category": str(frame.loc[pos, "attack_cat"])}
            for pos in positions
        ],
        "development_ids": dev_ids, "qualification_ids": qualification_ids, "methods": methods,
        "inputs": {key: value[1] for key, value in INPUTS.items()},
        "packages": {name: importlib.metadata.version(name) for name in
                     ("torch", "numpy", "pandas", "pyarrow", "scikit-learn", "shap", "lime")},
    }


def interactive(operation, position, bundle):
    release = json.loads(RELEASE.read_text(encoding="utf-8"))
    original = next((row for row in release["observations"] if row["position"] == position), None)
    if original is None:
        raise ValueError("Original is outside the qualified registry")
    frame = rows("test", [position], [*bundle.features, "label", "attack_cat"])
    if int(frame.label.iloc[0]) != original["label"] or frame.attack_cat.iloc[0] != original["category"]:
        raise ValueError("Original identity differs from qualification")
    raw, calibrated = bundle.scores(frame)
    result = {
        "original": original, "raw": float(raw[0]), "calibrated": float(calibrated[0]),
        "threshold": THRESHOLD, "prediction": int(calibrated[0] >= THRESHOLD),
        "provenance": {key: INPUTS[key][1] for key in ("model", "scaler", "test")},
    }
    if operation == "shap":
        from .phase10b_release import QUALIFICATION_DIGEST, qualified_shap
        from .phase10b_shap import explain

        config = qualified_shap(ROOT)
        if bundle.features != config["features"]:
            raise ValueError("Model feature order differs from Phase 10B qualification")
        ids = config["background"]
        reference = bundle.scale(rows("train", ids, bundle.features))
        description = explain(
            config["algorithm"], config["setting"], config["seeds"][0], bundle, reference, bundle.scale(frame)[0],
        )
        if (
            abs(description["base_value"] - config["reference_mean"]) > 1e-7
            or abs(description["explained_probability"] - result["raw"]) > 1e-7
        ):
            raise ValueError("SHAP output or reference differs from the bound raw probability")
        description.update(
            method=operation, state="qualified" if description["quality_pass"] else "unreliable",
            output="raw_probability", qualification_sha256=QUALIFICATION_DIGEST, features=bundle.features,
            values=[float(frame.iloc[0][key]) for key in bundle.features],
            background={"count": len(ids), "train_sha256": INPUTS["train"][1]},
        )
        result["explanation"] = description
    elif operation == "lime":
        from .phase10c_live import explain_lime

        result["explanation"] = explain_lime(bundle, frame, position, result["raw"])
    return result


def highest_resident():
    import resource

    used = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return used if sys.platform == "darwin" else used * 1024


def peak_bytes(inherited=0):
    if os.name != "nt":
        # A new process can start with the peak of its parent. Only growth beyond that is its own.
        # Below it, the parent's regular measurements apply.
        used = highest_resident()
        return used if used > inherited else 0
    from ctypes import wintypes

    from scripts.run_phase6_guarded_diagnostics import ProcessMemory

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    counters = ProcessMemory()
    counters.size = ctypes.sizeof(counters)
    if not ctypes.WinDLL("psapi").GetProcessMemoryInfo(
        wintypes.HANDLE(kernel.GetCurrentProcess()), ctypes.byref(counters), counters.size,
    ):
        raise OSError("Could not read worker memory")
    return counters.peak_working_set


def stop_with_parent(parent):
    """Windows closes the worker with the application. Elsewhere the worker has to notice."""
    while os.getppid() == parent:
        time.sleep(1)
    os._exit(1)


def main():
    inherited = 0
    if os.name != "nt":
        inherited = highest_resident()
        threading.Thread(target=stop_with_parent, args=(os.getppid(),), daemon=True).start()
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "2"
    request = json.loads(sys.stdin.readline(4096))
    operation = request["operation"]
    if operation not in {
        "qualification", "phase9-replay", "phase9-screen", "phase10b-development",
        "phase10b-qualification", "phase10b-profile", "predict", "shap", "lime", "platform-check",
    }:
        raise ValueError("Unexpected operation")
    released = request.get("model", MODEL_ID) != MODEL_ID
    bundle = None if released else Bundle()
    if operation == "platform-check":
        from .platform_check import check_mlp, check_study

        result = check_study(request["model"], request["method"]) if released else check_mlp(request["method"], bundle)
    elif released:
        from .phase10e_models import run

        result = run(request["model"], request["position"], operation)
    elif operation == "qualification":
        result = qualify(bundle)
    elif operation == "phase9-replay":
        from .phase9_replay import replay

        result = replay(bundle)
    elif operation == "phase9-screen":
        from .phase9_explanation_screen import screen

        result = screen(bundle)
    elif operation in {"phase10b-development", "phase10b-qualification"}:
        from .phase10b_shap import develop
        from .phase10b_shap import qualify as qualify_shap

        result = develop(bundle) if operation == "phase10b-development" else qualify_shap(bundle)
    elif operation == "phase10b-profile":
        from .phase10b_profile import profile

        result = profile(bundle, request["candidate"])
    else:
        result = interactive(operation, request["position"], bundle)
    result["worker_peak_bytes"] = peak_bytes(inherited)
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
