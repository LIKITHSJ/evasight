# Phase 10D expanded IoT-23 benchmark protocol

Published v1.0.0 flow labels remain the benchmark endpoint. The
expansion uses the five smallest remaining complete publisher tables
with recorded sizes: scenarios 60, 48, 49, 9 and 35. Their total size is
4,186,567,535 bytes. The acquisition checks HTTPS source identity,
published size, exact returned byte ranges and final SHA-256. Only
precomputed Zeek label tables and accompanying READMEs are in scope.
The budget is 6,000,000,000 bytes. Reserve 8 GB of free storage in
addition to planned flow bytes and a 12 GB index allowance.

The overlap audit uses the existing event key and model-vector fields.
Full SHA-256 keys are stored in a local SQLite index in 65,536-row
batches, with a 64 MiB page cache and disk-backed temporary tables.
The first owner of each key is stable under the published capture order.
Exact cross-owner overlap is a linkage candidate. Identical feature
vectors can reflect independent events. Unknown binary labels are
counted separately, with detailed classes retained. The aggregate
output records execution time, index size and process peak working set.

The earlier class support minimum is unchanged. Require two independent
development groups, two independent validation groups and three
independent evaluation groups with at least 100 examples per class per
qualifying group before attrition. Sufficient class support does not
prove independence or power. Freeze no partitions until capture,
original scenario, device, session, incident and duplicate-event
dependencies have been reviewed. Reused gateway settings or matching
public device names are evidence to investigate, not proof that
individual physical devices match. The earlier prospective protocol
controls any subsequent model calibration, explanation qualification
and review ranking. The operational evasion label gate remains separate.

New metadata intake has one command:

    python -m scripts.validate_phase10d_intake_v2 MANIFEST EVIDENCE_DIRECTORY

It uses strict JSON parsing, exact schemas, canonical identifiers,
prior-use exclusions, group isolation and evidence digest checks.
A successful status remains provisional until provenance is
independently verified. The legacy command rejects all prospective
intake. Its original executable source remains in the prior review
archives and its historical validation function is retained in code.
