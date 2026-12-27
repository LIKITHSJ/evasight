"""Validate a custodian's prospective split metadata before opening any labels."""

import re
import sys

PARTITIONS = ("development", "validation", "evaluation")
LINKS = ("capture", "incident", "session", "duplicate_group")
BINDINGS = ("permission", "adjudication", "feature_contract", "extractor",
            "checkpoint", "preprocessor", "prior_use", "sealed_evaluation")
ENDPOINTS = ("classification_failure", "confirmed_evasion")


def validate_manifest(manifest):
    """Check metadata consistency. External evidence still requires human verification."""
    if not isinstance(manifest, dict) or manifest.get("endpoint") not in ENDPOINTS:
        raise ValueError("Unknown endpoint")
    bindings = manifest.get("bindings")
    if not isinstance(bindings, dict) or any(
        not isinstance(bindings.get(key), str) or not re.fullmatch("[0-9a-f]{64}", bindings[key])
        for key in BINDINGS
    ):
        raise ValueError("Missing evidence bindings")
    entries = manifest.get("records")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Missing manifest records")
    prior = manifest.get("prior_use")
    if not isinstance(prior, dict) or any(
        not isinstance(prior.get(link), list)
        or any(not isinstance(value, str) or not value.strip() for value in prior[link])
        for link in LINKS
    ):
        raise ValueError("Missing or invalid prior-use exclusions")
    exclusions = {link: set(prior[link]) for link in LINKS}
    owners = {link: {} for link in LINKS}
    counts = {partition: 0 for partition in PARTITIONS}
    records = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"id", "partition", *LINKS}:
            raise ValueError("Invalid record fields")
        if any(not isinstance(value, str) or not value.strip() or value.strip() != value
               for value in entry.values()):
            raise ValueError("Invalid record identifier")
        partition = entry["partition"]
        if partition not in counts or entry["id"] in records:
            raise ValueError("Invalid partition or duplicate record")
        records.add(entry["id"])
        counts[partition] += 1
        for link in LINKS:
            key = entry[link]
            if key in exclusions[link]:
                raise ValueError(f"Prior-use overlap by {link}")
            if owners[link].setdefault(key, partition) != partition:
                raise ValueError(f"Cross-partition overlap by {link}")
    if not all(counts.values()):
        raise ValueError("A partition is empty")
    return {
        "records": counts,
        "captures": {name: sum(value == name for value in owners["capture"].values()) for name in PARTITIONS},
        "state": "metadata_consistent_pending_evidence_review",
    }


if __name__ == "__main__":
    sys.exit("Historical validator only. Use python -m scripts.validate_phase10d_intake_v2 MANIFEST EVIDENCE_DIR.")
