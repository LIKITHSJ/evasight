"""Freeze and execute a single independent Phase 10C qualification."""

import hashlib
import json
import sys
from time import perf_counter

import numpy as np
import pyarrow.parquet as pq

from .phase8_model import INPUTS, ROOT, Bundle, rows, trusted
from .phase8_worker import SEEDS, passes_quality, qualification_record, summarize
from .phase10b_shap import pick_originals
from .phase10c_lime import measure, peak_working_set

AUDIT = ROOT / "docs/audit"
CANDIDATE = "empirical-expanded-local"
DEVELOPMENT = AUDIT / f"phase10c_development_{CANDIDATE}.json"
FREEZE = AUDIT / "phase10c_freeze.json"
RESULT = AUDIT / "phase10c_qualification.json"


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def bindings():
    paths = (
        DEVELOPMENT, ROOT / "docs/phase10c_protocol.md",
        ROOT / "application/phase10c_lime.py", ROOT / "application/phase10c_qualify.py",
        AUDIT / "phase10b_freeze.json",
    )
    return {str(path.relative_to(ROOT).as_posix()): digest(path) for path in paths}


def write(path, record):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, allow_nan=False, indent=2)
        stream.write("\n")


def freeze():
    development = json.loads(DEVELOPMENT.read_bytes())
    previous = json.loads((AUDIT / "phase10b_freeze.json").read_bytes())
    prior = previous["test_prior_positions"] | {"phase10b": previous["observations"]}
    labels = pq.read_table(trusted("test"), columns=["label"]).column(0).to_numpy()
    write(FREEZE, {
        "candidate": CANDIDATE, "seeds": list(SEEDS), "development": development["positions"],
        "exclusions": prior, "observations": pick_originals(labels, set().union(*prior.values()), 100303, 3),
        "features": development["features"], "bindings": bindings(), "inputs": INPUTS,
    })


def acceptance(attempts, observations, width):
    summary = summarize(attempts, "lime")
    complete = (
        len(attempts) == len(observations) == len(set(observations)) == 6
        and all(
            len(case) == len(SEEDS)
            and all(qualification_record(record, "lime", observation, seed, width, CANDIDATE)
                    for record, seed in zip(case, SEEDS, strict=True))
            for case, observation in zip(attempts, observations, strict=True)
        )
    )
    summary["complete_records"] = complete
    accepted = (
        complete and summary["numeric_failures"] == 0 and summary["passes"] == 12
        and summary["replay_comparisons"] == summary["rank_comparisons"] == 6
        and summary["max_replay_error"] <= 1e-7 and summary["median_rank"] >= 0.8
        and all(passes_quality(case[2], "lime") for case in attempts)
    )
    return summary, "qualified" if accepted else "experimental"


def qualify():
    started = perf_counter()
    if RESULT.exists():
        raise FileExistsError(RESULT)
    frozen = json.loads(FREEZE.read_bytes())
    if frozen["bindings"] != bindings() or frozen["inputs"] != json.loads(json.dumps(INPUTS)):
        raise ValueError("Frozen source or input bindings changed")
    bundle = Bundle()
    if frozen["features"] != bundle.features:
        raise ValueError("Frozen feature order differs from model")
    positions = frozen["observations"]
    count = pq.ParquetFile(trusted("train")).metadata.num_rows
    train_ids = sorted(np.random.default_rng(100302).choice(count, 65536, replace=False).tolist())
    reference = np.unique(bundle.scale(rows("train", train_ids, bundle.features)), axis=0)
    anchors = bundle.scale(rows("test", positions, bundle.features))
    attempts = [
        [dict(measure(bundle, reference, anchor, seed, CANDIDATE),
              setting=CANDIDATE, observation=position) for seed in SEEDS]
        for position, anchor in zip(positions, anchors, strict=True)
    ]
    summary, state = acceptance(attempts, positions, len(bundle.features))
    write(RESULT, {
        "state": state, "freeze_sha256": digest(FREEZE), "attempts": attempts,
        "summary": summary, "wall_seconds": perf_counter() - started,
        "peak_working_set_bytes": peak_working_set(),
    })
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    {"freeze": freeze, "qualify": qualify}[sys.argv[1]]()
