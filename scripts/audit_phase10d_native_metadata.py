"""Aggregate capture and device-family support from the IoT-23 v2 README."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

SOURCE = "https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset-v2/README.md"


def audit(readme):
    counts = {"Malware": Counter(), "Benign": Counter()}
    captures = set()
    for line in readme.decode("utf-8-sig").splitlines():
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if not parts[0].startswith(("CTU-IoT-Malware-Capture-", "CTU-Honeypot-Capture-")):
            continue
        if len(parts) != 10 or parts[0] in captures or parts[1] not in counts or not parts[2]:
            raise ValueError("Malformed or duplicate provider capture row")
        captures.add(parts[0])
        counts[parts[1]][parts[2]] += 1
    if not all(counts.values()):
        raise ValueError("Both provider scenario types must be present")
    return {
        "source": SOURCE,
        "source_sha256": hashlib.sha256(readme).hexdigest(),
        "capture_files": len(captures),
        "capture_counts_by_scenario_and_device_family": counts,
        "shared_device_families": sorted(counts["Malware"].keys() & counts["Benign"].keys()),
        "benign_only_scenario_device_families": len(counts["Benign"]),
        "evaluation_membership_frozen": False,
        "scope": "provider_metadata_only",
    }


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]).read_bytes()), indent=2))
