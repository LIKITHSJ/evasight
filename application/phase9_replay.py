"""Replay a frozen original-flow sample against trusted historical scores."""

import json

from .phase8_model import PARITY_ATOL, ROOT, THRESHOLD, rows, trusted


def replay(bundle):
    import numpy as np

    registry = json.loads((ROOT / "application/phase8_qualification.json").read_text())
    excluded = set(json.loads(trusted("ledger").read_text())["conservative_exclusion_ids"])
    excluded.update(row["position"] for row in registry["observations"])
    previous = json.loads(trusted("prior-final").read_text())["methods"]
    for method in previous.values():
        excluded.update(method["registry"].get("test_ids", []))
    rng = np.random.default_rng(90001)
    with np.load(trusted("reference"), allow_pickle=False) as saved:
        positions = sorted(
            position
            for label in (0, 1)
            for position in rng.choice(
                np.setdiff1d(np.flatnonzero(saved["labels"] == label), list(excluded)),
                64,
                replace=False,
            ).tolist()
        )
        results = {"raw": [], "calibrated": []}
        for offset in range(0, len(positions), 32):
            batch = positions[offset:offset + 32]
            frame = rows("test", batch, [*bundle.features, "label", "attack_cat"])
            if not np.array_equal(frame.label, saved["labels"][batch]) or not np.array_equal(
                frame.attack_cat, saved["attack_categories"][batch],
            ):
                raise ValueError("Reference label or category mismatch")
            raw, calibrated = bundle.scores(frame)
            results["raw"].extend(raw)
            results["calibrated"].extend(calibrated)
        metrics = {}
        for name, scores in results.items():
            actual = np.asarray(scores)
            reference = saved[f"{name}_probabilities"][positions]
            discrepancy = np.abs(actual - reference)
            metrics[name] = {
                "maximum_delta": float(discrepancy.max()),
                "median_delta": float(np.median(discrepancy)),
                "threshold_agreement": int(np.count_nonzero((actual >= THRESHOLD) == (reference >= THRESHOLD))),
            }
            metrics[name]["passed"] = (
                metrics[name]["maximum_delta"] <= PARITY_ATOL
                and metrics[name]["threshold_agreement"] == len(positions)
            )
    return {"positions": positions, "excluded_positions": len(excluded), "metrics": metrics}


if __name__ == "__main__":
    from .phase8_guard import run_worker

    print(json.dumps(run_worker({"operation": "phase9-replay"}, seconds=120, memory=4 * 1024**3), indent=2))
