"""Combine flow class support with explicitly qualified capture-context bounds."""

import json
import sys
from pathlib import Path

MINIMUM_PER_CLASS = 100
REQUIRED_GROUPS = 7


def components(names, links):
    groups = {name: {name} for name in names}
    for link in links:
        members = [name for name in link if name in groups]
        shared = set().union(*(groups[name] for name in members))
        for name in shared:
            groups[name] = shared
    return sorted({tuple(sorted(group)) for group in groups.values()})


def assess(flow_audit, context):
    captures = flow_audit["captures"]
    order = flow_audit["capture_order"]
    eligible = sorted(
        name for name, row in captures.items()
        if all(row["labels"].get(label, 0) >= MINIMUM_PER_CLASS for label in ("benign", "malicious"))
    )
    if set(eligible) - context["candidate_context"].keys():
        raise ValueError("Missing provenance for class-supported capture")
    event_links = [
        (name, order[int(owner)])
        for name, row in captures.items()
        for owner, count in row["event_overlap_by_first_owner"].items()
        if count > 0
    ]
    all_names = list(captures)
    day_links = context["same_day_and_reported_gateway"]
    context_groups = components(all_names, [*day_links, *event_links])
    conservative_groups = components(all_names, [*day_links, *event_links, *context["same_reported_host_address"]])
    supported = set(eligible)
    context_count = sum(bool(supported.intersection(group)) for group in context_groups)
    conservative_count = sum(bool(supported.intersection(group)) for group in conservative_groups)
    return {
        "minimum_per_class": MINIMUM_PER_CLASS, "required_independent_groups": REQUIRED_GROUPS,
        "preliminary_class_supported_captures": eligible,
        "mixed_captures": sum(all(row["labels"].get(label, 0) for label in ("benign", "malicious"))
                              for row in captures.values()),
        "context_upper_bound_after_exact_event_links": context_count,
        "context_upper_bound_if_reported_host_reuse_links_devices": conservative_count,
        "minimum_extra_supported_groups_if_host_links_hold": max(0, REQUIRED_GROUPS-conservative_count),
        "unverified_physical_device_or_session_independence": True,
        "approved_evaluation_partitions": None,
        "state": "pending_verified_independence",
    }


if __name__ == "__main__":
    print(json.dumps(assess(*(json.loads(Path(name).read_bytes()) for name in sys.argv[1:3])), indent=2))
