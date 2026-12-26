"""Test AUC of the eight archived detectors, for the paper. Usage: STORE OUTPUT

Loads only files whose SHA-256 matches results/instability/checksums.txt. Trains nothing and chooses nothing.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]


def measure(tag, store):
    import pandas as pd
    from sklearn.metrics import average_precision_score, roc_auc_score

    from evasight.models import load
    from scripts.qualify_phase10e_predictions import digest, files

    model, calibrator, dataset, _ = files(tag)
    splits = [f"data/processed/{dataset}/{name}.parquet" for name in ("train", "test")]
    manifest = dict(line.split()[::-1] for line in
                    (ROOT / "results/instability/checksums.txt").read_text().splitlines() if line.strip())
    for path in (model, calibrator, *splits):
        if digest(store / path) != manifest[path]:
            raise SystemExit(f"SHA-256 mismatch: {path}")
    load.ART = store / "artifacts"
    feats, matrix, score, _ = load.load_model(tag, store / splits[0])
    test = pd.read_parquet(store / splits[1], columns=[*feats, "label"])
    label, found = test["label"].to_numpy(), score(matrix(test))
    return {"features": len(feats), "test_rows": len(test), "attack_rows": int(label.sum()),
            "roc_auc": round(float(roc_auc_score(label, found)), 6),
            "pr_auc": round(float(average_precision_score(label, found)), 6),
            "false_positive_rate": round(float((found[label == 0] >= 0.5).mean()), 8),
            "recall": round(float((found[label == 1] >= 0.5).mean()), 8)}


def main():
    from scripts.qualify_phase10e_predictions import TAGS

    store = Path(sys.argv[1]).resolve()
    with ThreadPoolExecutor(3) as pool:
        found = dict(zip(TAGS, pool.map(lambda tag: measure(tag, store), TAGS)))
    Path(sys.argv[2]).write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
