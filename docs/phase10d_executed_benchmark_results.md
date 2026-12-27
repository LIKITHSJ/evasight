# Phase 10D executed flow-level benchmark eligibility

## Release and acquisition

Selected IoT-23 v1.0.0, DOI 10.5281/zenodo.4743746. The Zenodo API
reported CC BY 4.0 for this release. The provider FAQ permits appropriately
cited use. Cite Agustin Parmisano, Sebastian Garcia and Maria Jose
Erquiaga, IoT-23: A labeled dataset with malicious and benign IoT network
traffic, version 1.0.0, Stratosphere Laboratory, 2020.
[Zenodo](https://zenodo.org/records/4743746) /
[Provider FAQ](https://www.stratosphereips.org/datasets-faq).

Downloaded ten full flow-only tables totaling 178,756,038 bytes
and their individual provenance READMEs. The digest-bound audit records
the exact URLs, file sizes, SHA-256 hashes, capture IDs and parsed field
names. It retains publisher binary and detailed class counts. It
normalizes binary label capitalization and recognizes both published
spellings of the last field. The v2 unfinished release was not mixed
with v1. No packet captures, payloads or executables were acquired.
The aggregate archive contains no flow rows or identifiers.

## Measured labels and eligibility

| Original scenario | Benign | Malicious |
| --- | ---: | ---: |
| Honeypot 4 | 452 | 0 |
| Honeypot 5 | 1,374 | 0 |
| IoT malware 1 | 469,275 | 539,473 |
| IoT malware 3 | 4,536 | 151,567 |
| IoT malware 8 | 2,181 | 8,222 |
| IoT malware 20 | 3,193 | 16 |
| IoT malware 21 | 3,272 | 14 |
| IoT malware 34 | 1,923 | 21,222 |
| IoT malware 42 | 4,420 | 6 |
| IoT malware 44 | 211 | 26 |
| Total | 490,837 | 720,546 |

All eight infected-device scenarios were mixed at flow level. Four
scenarios met the predeclared 100-per-class minimum before deduplication
or dependence checks. Seven verified groups are required by the
two-development, two-validation, three-evaluation feasibility screen.
The best-case count in this bounded audit is four. Larger candidate
files returned by the provider exceed the 150 MB cap, with measured
sizes from 467,559,811 to 10,885,361,439 bytes. The expected path for
scenario 43 returned 404. The expected Somfy parent log was absent,
and the provider indexes six fragments beneath that original scenario.
A HEAD request verified the first fragment was available. These files
cannot increase mixed-class support merely by being split into
additional filenames. No exhaustiveness claim is made for the entire
v1 release or alternative distributions.

The scan detected zero exact repeated timestamp/endpoint/protocol
tuples across these tables or within a table. This exact-match result
does not certify session or acquisition independence. The seven-field
candidate representation produced 46,751 distinct vectors, and 900,126
rows had a vector first encountered in another capture. Identical
vectors can arise from different events. They indicate a substantial
repeated input distribution and motivate overlap sensitivity checks.
The benign-only controls use different device families. A narrowly
scoped mixed-capture population reduces that contrast but requires more
eligible groups and verified linkage. The current shortlist cannot
qualify the model under the frozen screen.

No independent splits were assigned and no classifier, calibrator,
explainer or review ranker was fitted or evaluated. The CIC-IDS2017
release remains in place. The next scientific input is a larger
flow-only cohort with at least three additional mixed candidate groups
meeting class support and with sufficient verified device/session
lineage to retain seven groups after overlap checks. Profile and
authorize the storage/streaming budget for larger official tables or
obtain an authorized, group-preserving extract. Real-world evasion
labels remain a separate external dependency.
[Eligibility protocol](phase10d_executed_benchmark_protocol.md) /
[Measured audit](audit/phase10d_executed_iot23_v1.json).

## Manifest validator

The prior review's exact four defect descriptions were not available
in the workspace. The versioned intake validator leaves the archived
validator untouched and covers four independently identified gaps:
strict fields and duplicate JSON key rejection; canonical identifiers
and prior record-ID exclusion; explicit original-scenario and device
group partition isolation; and checked evidence bytes with the
prior-use manifest bound to its evidence file. A passed metadata
check remains provisional and requires provenance review.
