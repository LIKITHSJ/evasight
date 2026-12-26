"""Install the qualified Phase 10E models and register 32 originals for each. Usage: STORE

Copies checksum-verified files from the Phase 10F store into artifacts/phase10e_models. Never
overwrites a different file. Attack scores must equal the archived study scores within 1e-6.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from application.phase8_model import PARITY_ATOL
from application.phase10e_models import (
    EVIDENCE,
    RELEASE,
    SHAP_EVIDENCE,
    Detector,
    verified,
    verified_bytes,
)

MODELS = {
    "cic2017-xgb-study": ("xgb_improved", "cic2017"),
    "cic2018-xgb-study": ("xgb_cic2018_improved", "cic2018"),
    "unsw-xgb-study": ("xgb_unsw", "unsw"),
}
UNSW_WARNING = (
    "High false-alarm rate: this model wrongly flagged 21.5% of normal test traffic, about 1 in 5 connections. "
    "Do not treat a malicious decision as confirmation of an attack."
)

# 21 of 232 test rows failed the fidelity comparison in docs/phase10e_shap_results.md.
UNSW_SHAP_CAUTION = (
    "Use this ranking with care: in about 1 in 11 test records, the 10 top-ranked features mattered no more to this "
    "model than 10 random ones."
)


def install(source, target, digest):
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(verified(source, digest), target)
    verified(target, digest)


def main():
    store = Path(sys.argv[1]).resolve()
    content = (ROOT / EVIDENCE).read_bytes().replace(b"\r\n", b"\n")
    report = json.loads(content)
    mlp = json.loads((ROOT / "application/phase8_qualification.json").read_text(encoding="utf-8"))
    released = []
    for model_id, (tag, dataset) in MODELS.items():
        result = report["results"][tag]
        if result["passed"] is not True:
            raise SystemExit(f"{tag} did not qualify")
        model, calibrator, _, _, test, archived = result["files"].items()
        files = {"test": test}
        for key, (path, digest) in (("model", model), ("calibrator", calibrator)):
            relative = f"artifacts/phase10e_models/{Path(path).name}"
            install(store / path, ROOT / relative, digest)
            files[key] = relative, digest
        verified(ROOT / test[0], test[1])
        detector = Detector(*(verified_bytes(ROOT / files[key][0], files[key][1]) for key in ("model", "calibrator")))
        frame = pd.read_parquet(ROOT / test[0], columns=[*detector.features, "label", "attack_cat"])
        labels = frame["label"].to_numpy()
        if dataset == "cic2017":  # same split as the MLP, so both can be compared on the same originals
            positions = [item["position"] for item in mlp["observations"]]
        else:
            rng = np.random.default_rng(101201)
            positions = [int(pos) for label in (0, 1) for pos in
                         sorted(rng.choice(np.flatnonzero(labels == label), size=16, replace=False))]
        chosen = frame.iloc[positions]
        _, scores = detector.scores(chosen)
        attack = labels[positions] == 1
        order = np.cumsum(labels == 1) - 1
        original = pd.read_parquet(verified(store / archived[0], archived[1]), columns=["score_orig"])["score_orig"]
        gap = np.abs(scores[attack].astype("float64") - original.to_numpy()[order[positions][attack]]).max()
        if attack.sum() != 16 or gap > PARITY_ATOL:
            raise SystemExit(f"{tag} differs from the archived scores by {gap}")
        released.append({
            "id": model_id, "tag": tag, "dataset": dataset, "label": "XGBoost (instability study)",
            "warning": UNSW_WARNING if dataset == "unsw" else None,
            "files": {key: list(files[key]) for key in ("model", "calibrator", "test")},
            "observations": [
                {"position": pos, "label": int(label), "category": str(category), "calibrated": float(score)}
                for pos, label, category, score in
                zip(positions, chosen["label"], chosen["attack_cat"], scores, strict=True)
            ],
        })
        print(tag, "installed; decisions", int((scores >= 0.5).sum()), "of 32 malicious; attack score gap", gap)
    shap = (ROOT / SHAP_EVIDENCE).read_bytes().replace(b"\r\n", b"\n")
    if not all(json.loads(shap)["results"][model_id]["passed"] for model_id in MODELS):
        raise SystemExit("A model did not pass the SHAP gates")
    release = {"evidence_sha256": hashlib.sha256(content).hexdigest(), "packages": report["packages"],
               "shap": {"evidence_sha256": hashlib.sha256(shap).hexdigest(),
                        "cautions": {"unsw-xgb-study": UNSW_SHAP_CAUTION}},
               "models": released}
    (ROOT / RELEASE).write_text(json.dumps(release, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
