"""Summarize published capture context without exporting network addresses."""

import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path


def summarize(readme, candidates):
    selected = set(candidates)
    context = {}
    by_day_gateway = defaultdict(list)
    by_reporting_host = defaultdict(list)
    for line in readme.decode("utf-8-sig").splitlines():
        fields = [part.strip() for part in line.strip().strip("|").split("|")]
        if fields[0] not in selected:
            continue
        if len(fields) != 10 or fields[0] in context:
            raise ValueError("Malformed or duplicate candidate provenance row")
        name, kind, family, _, date, host, gateway, *_ = fields
        context[name] = {"scenario_type": kind, "device_family": family, "capture_start_date": date}
        by_day_gateway[date, gateway].append(name)
        by_reporting_host[host].append(name)
    if set(context) != selected:
        raise ValueError("Missing candidate provenance rows")
    return {
        "provider_readme_sha256": hashlib.sha256(readme).hexdigest(),
        "candidate_context": context,
        "same_day_and_reported_gateway": [names for names in by_day_gateway.values() if len(names) > 1],
        "same_reported_host_address": [names for names in by_reporting_host.values() if len(names) > 1],
        "day_and_gateway_context_count": len(by_day_gateway),
        "independent_device_or_session_count": None,
        "interpretation": "Shared contexts warrant linkage review; addresses do not attest device identity.",
    }


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1]).read_bytes(), sys.argv[2:]), indent=2))
