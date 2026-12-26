"""Strict, outcome-free cohort intake layered over the original validator."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from scripts.validate_phase10d_followup import BINDINGS, LINKS, validate_manifest

IDENTITIES = (*LINKS, "id", "original_scenario", "device_group")
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9_.:-]{0,127}", re.ASCII)


def load_unique(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON object key")
            result[key] = value
        return result

    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)


def validate_v2(manifest, evidence_dir):
    if not isinstance(manifest, dict) or set(manifest) != {"endpoint", "bindings", "records", "prior_use"}:
        raise ValueError("Unexpected top-level manifest fields")
    prior, bindings, entries = (manifest[key] for key in ("prior_use", "bindings", "records"))
    if not isinstance(prior, dict) or set(prior) != set(IDENTITIES):
        raise ValueError("Unexpected prior-use fields")
    if not isinstance(bindings, dict) or set(bindings) != set(BINDINGS):
        raise ValueError("Unexpected evidence bindings")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Missing manifest records")

    for link, values in prior.items():
        if not isinstance(values, list) or any(not isinstance(x, str) or not IDENTIFIER.fullmatch(x) for x in values):
            raise ValueError(f"Noncanonical prior-use identifier for {link}")
    excluded = {key: set(values) for key, values in prior.items()}
    owners = {key: {} for key in ("original_scenario", "device_group")}
    base = []
    for record in entries:
        if not isinstance(record, dict) or set(record) != {"partition", *IDENTITIES}:
            raise ValueError("Unexpected record fields")
        if any(not isinstance(value, str) or not IDENTIFIER.fullmatch(value) for value in record.values()):
            raise ValueError("Noncanonical record identifier")
        for key in IDENTITIES:
            if record[key] in excluded[key]:
                raise ValueError(f"Prior-use overlap by {key}")
        for key, partitions in owners.items():
            if partitions.setdefault(record[key], record["partition"]) != record["partition"]:
                raise ValueError(f"Cross-partition overlap by {key}")
        base.append({key: record[key] for key in ("id", "partition", *LINKS)})

    reduced = {**manifest, "records": base, "prior_use": {key: prior[key] for key in LINKS}}
    result = validate_manifest(reduced)
    for key in BINDINGS:
        path = Path(evidence_dir) / f"{key}.json"
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != bindings[key]:
                raise ValueError(f"Evidence digest mismatch for {key}")
    if load_unique(Path(evidence_dir) / "prior_use.json") != prior:
        raise ValueError("Prior-use evidence differs from manifest")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("evidence_directory", type=Path)
    args = parser.parse_args()
    try:
        result = validate_v2(load_unique(args.manifest), args.evidence_directory)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Intake rejected: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
