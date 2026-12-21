# Phase 5 exploratory analysis protocol, revision 2

The [revision 1 protocol](phase5_exploratory_protocol_v1.md), original analysis
script, manifest, tables, and figures retain their original provenance.
Independent review reproduced the original descriptive contrasts. This revision
improves error handling, capture audit reproducibility, and figure presentation.
It uses the same retrospective metric, budget, cohort, and definitions.

## Commands and output safety

Run from the repository root with the existing environment.

```powershell
& .\.venv\Scripts\python.exe -B scripts/analyze_paired_shap_conservative_v2_revision2.py
& .\.venv\Scripts\python.exe -B scripts/audit_phase5_capture_mapping_v1.py
& .\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_analyze_paired_shap_conservative_v2.py tests/test_analyze_paired_shap_conservative_v2_revision2.py
& .\.venv\Scripts\python.exe -B -m pytest -ra -p no:cacheprovider
& .\.venv\Scripts\ruff.exe check --no-cache scripts/analyze_paired_shap_conservative_v2.py scripts/analyze_paired_shap_conservative_v2_revision2.py scripts/audit_phase5_capture_mapping_v1.py tests/test_analyze_paired_shap_conservative_v2.py tests/test_analyze_paired_shap_conservative_v2_revision2.py
git diff --check
```

The original entry point keeps its default destination
`artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1`.
Revision 2 defaults to
`artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v2`.
Use `--output-dir PATH` to select a new destination. Paths are resolved before
checking them. Existing destinations, protected data and Git paths, and
subdirectories of research artifact inputs are rejected. A new analysis
sibling under `artifacts/mlp_full_explanations` is permitted.

When either comparison group has no defined values, its median and the
cross-group effect sizes are undefined and written as `NA`. An available
group's median remains reportable. The cross-group comparison count is zero.
All six observed CSVs match revision 1 byte for byte. The [revision 2 manifest](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v2/manifest.json)
records the input and source digests, environment, tolerances, and eight
analytical output hashes.

The new vector matched-seed figure plots the eleven changed observations with
horizontal observed seed ranges, end caps, and a diamond for the MAAD of
seed-averaged vectors. The thirteen unchanged control rows had zero MAAD and
zero matched-seed ranges. The vector margin figure gives coincident points
multiplicity labels at their original coordinates.

## Capture linkage boundary

The audit utility writes JSON to stdout. It verifies the saved SHA-256 digests
of the paired archive and processed test partition and the recorded local
digests of the interim data and timestamp sidecar. It hashes comparison rows
as a candidate lookup and checks exact equality on 83 processed float32
features, label, and category. All 24 requested test positions matched exactly
one interim record. The audit compared source values in sequence over all
2,099,971 interim and sidecar rows. Capture day uses the matched interim
source field. The sidecar contains source and timestamp but no independently
verified within-source row key. Agreement in source sequence does not verify
the assignment of an individual timestamp within that source.

## Evidence boundary

The epsilon 1.00 comparison remains four crossings versus seven changed flows
that stayed detected, with thirteen unchanged controls. Capture day, category,
and clean calibrated score margin separate the primary groups. The analysis
remains descriptive and retrospective. Evaluation of incremental predictive
value beyond scores and the paired LIME comparison require independent
follow-up. No primary operator has been approved. The aggregate checks leave
packet-level realism unverified.

The focused tests passed 16 cases, and the full regression suite passed 171
tests with zero failures and zero skips. Ruff and Git whitespace checks passed.
