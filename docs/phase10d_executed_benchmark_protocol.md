# Phase 10D executed IoT-23 flow eligibility protocol

Use official IoT-23 v1.0.0 individual precomputed Zeek labeled logs and
corresponding READMEs. Use full files rather than HTTP prefixes. The
initial acquisition list was infected-device scenarios 1, 3, 8, 20, 21,
34, 42 and 44 and benign-only scenarios 4, 5 and 7, chosen for bounded
file sizes or contextual controls. Cap each log at 150,000,000 bytes.
No capture, executable or payload archive is needed.

Audit per-record publisher labels, exact timestamp and endpoint tuple
overlap, and overlap in the proposed native model representation. An
exact tuple is a duplicate-event candidate rather than proof of identity.
Repeated model vectors may represent distinct events. Retain their
aggregate counts and disclose first-seen attribution when several
captures share a vector. Enforce same-scenario fragment grouping and
review repeated device/session provenance before assigning splits.

For a narrow mixed-capture benchmark, require at least two verified
independent mixed groups for development, two for validation, and
three for final evaluation. Each must supply at least 100 labeled
examples per class before dependence and duplicate attrition. These
are minimum feasibility screens for class support and separation,
not power claims. The original narrower question concerns published
flow-label classification within comparable IoT device captures.
Exclude untouched or indeterminate labels if encountered and record
them before any fitting. Retain benign-only captures for contextual
description unless comparable device and collection support can be
established. The existing prospective model protocol governs
post-eligibility selection, calibration, explanation gates and review
screening. Independent operational evasion labels remain a separate
external requirement.

This protocol freezes the eligibility screen only. If it fails, do
not freeze a final split or train a qualification model.
