"""Check that this computer reproduces the qualified results. Usage: python -m application.platform_check

The models were qualified on Windows. Another processor or system can round differently, so other
systems stay locked until this check passes there. Limits: scores and TreeSHAP completeness as in
the application, and 1e-4 between every recorded and repeated SHAP or LIME weight.
"""

import importlib.metadata
import json
import os
import platform
import sys

from .phase8_model import MODEL_ID, PARITY_ATOL, ROOT, THRESHOLD, rows, trusted
from .phase10e_models import PACKAGES, load_release

RECORD = "artifacts/platform_check.json"
WEIGHTS = 1e-4
PAIRS = {"shap": (0, 3), "lime": (0, 4)}


def signature():
    names = sorted({*PACKAGES, "torch", "shap", "lime"})
    return {"system": platform.system(), "machine": platform.machine(), "python": platform.python_version(),
            "packages": {name: importlib.metadata.version(name) for name in names}}


def blocked(root, model_id, operation):
    """The reason this computer may not run an operation, or None."""
    try:
        record = json.loads((root / RECORD).read_text(encoding="utf-8"))
        current = record["signature"] == signature()
        passed = record["results"].get(f"{model_id}/{operation}") is True
    except (FileNotFoundError, importlib.metadata.PackageNotFoundError):
        current = passed = False
    except (AttributeError, KeyError, OSError, TypeError, ValueError):
        return "The self-check record is damaged. Run: run_evasight.py check"
    if not current:  # Windows is the qualification system and needs no record.
        return None if os.name == "nt" else "This computer has not passed the self-check. Run: run_evasight.py check"
    return None if passed else "This computer did not reproduce the qualified results in its self-check"


def check_mlp(operation, bundle):
    import numpy as np

    if operation == "predict":
        release = json.loads((ROOT / "application/phase8_qualification.json").read_text(encoding="utf-8"))
        positions = [item["position"] for item in release["observations"]]
        found = bundle.scores(rows("test", positions, bundle.features))
        with np.load(trusted("reference"), allow_pickle=False) as saved:
            expected = [saved[f"{name}_probabilities"][positions] for name in ("raw", "calibrated")]
        gap = max(float(np.abs(a - b).max()) for a, b in zip(found, expected, strict=True))
        same = all(((a >= THRESHOLD) == (b >= THRESHOLD)).all() for a, b in zip(found, expected, strict=True))
        return {"passed": bool(same and gap <= PARITY_ATOL), "largest_difference": gap}
    from .phase10b_release import qualified_shap
    from .phase10b_shap import explain
    from .phase10c_live import explain_lime

    if operation == "shap":
        config = qualified_shap(ROOT)
        attempts = json.loads((ROOT / "docs/audit/phase10b_qualification.json").read_bytes())["attempts"]
        reference = bundle.scale(rows("train", config["background"], bundle.features))
    else:
        record = json.loads((ROOT / "docs/audit/phase10c_followup_v1_qualification.json").read_bytes())
        attempts = record["methods"][str(record["selected"])]["attempts"]
    gaps, passed = [], True
    for index in PAIRS[operation]:
        expected = attempts[index][0]
        frame = rows("test", [expected["observation"]], bundle.features)
        if operation == "shap":
            result = explain(config["algorithm"], config["setting"], expected["seed"], bundle, reference,
                             bundle.scale(frame)[0])
            passed &= abs(result["base_value"] - config["reference_mean"]) <= 1e-7
        else:
            result = explain_lime(bundle, frame, expected["observation"], float(bundle.scores(frame)[0][0]))
        gaps.append(float(np.abs(np.subtract(result["weights"], expected["weights"])).max()))
        passed &= result["quality_pass"] == expected["quality_pass"]
    return {"passed": bool(passed and max(gaps) <= WEIGHTS), "largest_difference": max(gaps)}


def check_study(model_id, operation):
    from .phase10e_models import run

    model = next(item for item in load_release(ROOT)["models"] if item["id"] == model_id)
    gap = 0.0
    for item in model["observations"]:
        result = run(model_id, item["position"], operation)
        if operation == "predict":
            gap = max(gap, abs(result["calibrated"] - item["calibrated"]))
            passed = gap <= PARITY_ATOL and result["prediction"] == (item["calibrated"] >= THRESHOLD)
        else:
            gap = max(gap, abs(result["explanation"]["residual"]))
            passed = result["explanation"]["quality_pass"]
        if not passed:
            return {"passed": False, "largest_difference": gap}
    return {"passed": True, "largest_difference": gap}


def main():
    from .phase8_guard import run_worker

    results, passed = {}, True
    tasks = [(MODEL_ID, operation) for operation in ("predict", "shap", "lime")]
    tasks += [(item["id"], operation) for item in load_release(ROOT)["models"] for operation in ("predict", "shap")]
    for model_id, operation in tasks:
        try:
            result = run_worker({"operation": "platform-check", "model": model_id, "method": operation}, seconds=180)
        except (MemoryError, OSError, RuntimeError, TimeoutError) as error:
            result = {"passed": False, "largest_difference": f"{type(error).__name__}: {error}"}
        results[f"{model_id}/{operation}"] = result["passed"]
        passed &= result["passed"]
        print("PASS" if result["passed"] else "FAIL", f"{model_id} {operation}", result["largest_difference"], flush=True)
    path = ROOT / RECORD
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"signature": signature(), "results": results}, indent=1) + "\n", encoding="utf-8")
    print("This computer reproduces the qualified results." if passed else
          "Some results differ on this computer. Those features stay locked. Everything else works.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
