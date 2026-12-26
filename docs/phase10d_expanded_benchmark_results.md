# Phase 10D expanded benchmark results

## Intake hardening

The authoritative command is `python -m scripts.validate_phase10d_intake_v2
MANIFEST EVIDENCE_DIRECTORY`. End-to-end tests exercise root outcome
fields, unknown binding and prior-use fields, whitespace in prior-use
identifiers, and duplicate keys at the root and inside evidence bindings.
A successful result remains provisional. The historical CLI exits with
a migration message, and its original source remains in the earlier
review archives.

## Frozen eligibility and provenance rules

The expansion uses IoT-23 v1.0.0 precomputed flows under CC BY 4.0.
The provider allows appropriately cited use. Earlier checksums and the
published flow labels are retained. [Release](https://zenodo.org/records/4743746) /
[Provider FAQ](https://www.stratosphereips.org/datasets-faq).

The same-day and reported-gateway pairs 34/35 and 48/49 warrant
joint collection-context treatment pending session provenance.
The publisher also reports the same host address for scenarios 34
and 60, recorded months apart. The address alone establishes neither
physical-device reuse nor physical-device independence. The nine
candidate development and evaluation scenarios have seven distinct
day/gateway contexts before that host ambiguity is resolved. If 34 and
60 share a device, the conservative count falls to six even if all
nine scenarios have adequate class support. These are metadata-derived
bounds, not independently verified group counts.
[Group context](audit/phase10d_expanded_group_context.json).

The prior ten-capture label counts and source hashes reconciled through
the disk-backed audit. It ran in 9.85 seconds at 241,340,416 bytes
peak working set and required a 54,771,712-byte SQLite index.
[Baseline reconciliation](audit/phase10d_expanded_streaming_baseline.json).

## Completed flow audit and grouping assessment

The saved disk-backed audit covers 30,423,390 rows across 15 captures.
It records 8,785,649 benign and 21,637,741 malicious rows, with zero
unknown or ambiguous labels. Using the configured event identity, the
audit records zero within-capture event repeats and zero cross-capture
event overlaps. Repeated feature vectors still warrant leakage review.
The grouping assessment used the saved aggregates without repeating
the flow audit. [Full audit](audit/phase10d_expanded_flow_audit.json).

Nine of 13 mixed captures meet the preliminary threshold of 100
observations per class. The two same-day gateway pairs reduce the nine
captures to seven candidate contexts. Exact-event matching produced
no further links. Hash-verified publisher READMEs identify the same
origin-device ID, RPi02 (written RPi-02 in capture 60), in captures 34 and 60, strongly supporting shared
device reuse and conservatively reducing the upper bound to six. ID
stability has not been custodian-confirmed.
Captures 34/35 and 48/49 identify different devices but retain shared
collection contexts because their flow intervals overlap on the same day
and gateway. Four other candidate READMEs have no stable origin-device ID.
Zero groups meet the full device/session independence gate. The benchmark
is ineligible for partitioning and training on current evidence.
[Prior eligibility output](audit/phase10d_expanded_group_eligibility_v1.json);
[updated provenance assessment](audit/phase10d_iot23_provenance_assessment_v1.json).

The minimum route to seven requires independently reviewable collection
records that identify devices and session boundaries across the six
remaining upper-bound contexts, especially the four captures without
stable device IDs and both overlapping same-day pairs. Since matching
publisher origin IDs support 34/60 device reuse, conservatively grouping
them leaves a shortfall of at least one class-supported independent
context even if all six remaining contexts prove independent. Further
verified linkages could increase the shortfall. Before freezing the
two development, two validation and three evaluation groups, verify
label provenance and class support, document prior exposure and
feature overlap controls, and satisfy the prespecified power gate.
The flow labels support an intrusion-classification benchmark.
Operational evasion validation separately requires independently
adjudicated outcomes and controls. Independent review of the expanded
assessment is pending.
