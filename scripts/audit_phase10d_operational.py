"""Inventory Phase 10D inputs and audit historical score-only triage."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from application.phase8_model import INPUTS, ROOT, trusted

DATASETS = ("cic_ids2017_improved", "cic_ids2018_improved", "unsw_nb15")
BUDGETS = (0.01, 0.05, 0.10)
SEED = 100306


def inventory(root):
    output = {}
    for dataset in DATASETS:
        output[dataset] = {}
        for split in ("train", "val", "test"):
            file = pq.ParquetFile(root / "data/processed" / dataset / f"{split}.parquet")
            fields = set(file.schema_arrow.names)
            output[dataset][split] = {
                "rows": file.metadata.num_rows,
                "columns": len(fields),
                "binary_label": "label" in fields,
                "attack_category": "attack_cat" in fields,
                "evasion_label_column": "evasion_label" in fields,
                "capture_id_column": "capture_id" in fields,
            }
    return output


def screening(raw, calibrated, labels):
    raw, calibrated, labels = map(np.asarray, (raw, calibrated, labels))
    if (
        labels.ndim != 1 or not labels.size or raw.shape != labels.shape or calibrated.shape != labels.shape
        or not np.isin(labels, [0, 1]).all()
        or not all(np.isfinite(p).all() and ((0 <= p) & (p <= 1)).all() for p in (raw, calibrated))
    ):
        raise ValueError("Invalid probability or label inputs")
    decision = calibrated >= 0.5
    missed = (labels == 1) & ~decision
    false_alert = (labels == 0) & decision
    failures = missed | false_alert
    shuffle = np.random.default_rng(SEED).permutation(labels.size)
    scores = {"random": np.zeros(labels.size), "raw_margin": abs(raw - 0.5),
              "calibrated_margin": abs(calibrated - 0.5)}
    results = {}
    for method, margin in scores.items():
        order = shuffle[np.argsort(margin[shuffle], kind="stable")]
        results[method] = []
        for budget in BUDGETS:
            count = int(np.ceil(budget * labels.size))
            selected = order[:count]
            found = int(failures[selected].sum())
            results[method].append({
                "budget_fraction": budget, "reviewed": count, "errors_found": found,
                "false_negative_found": int(missed[selected].sum()),
                "false_positive_found": int(false_alert[selected].sum()),
                "precision": found / count, "recall": found / int(failures.sum()) if failures.any() else None,
                "boundary_tie_size": int(np.count_nonzero(margin == margin[selected[-1]])),
            })
    return {"rows": labels.size, "false_negative": int(missed.sum()),
            "false_positive": int(false_alert.sum()), "ranking_results": results}


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main():
    protocol = ROOT / "docs/phase10d_operational_validation_protocol.md"
    ledger = json.loads(trusted("ledger").read_bytes())["conservative_exclusion_ids"]
    followup = json.loads((ROOT / "docs/audit/phase10c_followup_v1_freeze.json").read_bytes())
    prior = followup["exclusions"] | {"phase10c_followup": followup["positions"]}
    labels = pq.read_table(trusted("test"), columns=["label", "attack_cat"])
    with np.load(trusted("reference"), allow_pickle=False) as saved:
        if not (np.array_equal(labels["label"].to_numpy(), saved["labels"])
                and np.array_equal(labels["attack_cat"].to_numpy(), saved["attack_categories"])):
            raise ValueError("Historical cache label or category mismatch")
        diagnostic = screening(saved["raw_probabilities"], saved["calibrated_probabilities"], saved["labels"])
    report = {
        "protocol_sha256_canonical_lf": digest(protocol),
        "source_sha256_canonical_lf": digest(Path(__file__)),
        "historical_diagnostic_inputs": {key: INPUTS[key][1] for key in ("reference", "test", "ledger")},
        "datasets": inventory(ROOT), "historical_ledger_count": len(ledger),
        "known_prior_use_counts": {key: len(set(value)) for key, value in prior.items()},
        "known_prior_use_union_count": len(set().union(*prior.values())),
        "eligible_independent_primary_cohort": None, "historical_failure_screening": diagnostic,
    }
    output = ROOT / "docs/audit/phase10d_operational_audit.json"
    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
