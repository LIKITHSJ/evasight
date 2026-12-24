# Phase 7 application completion report

The research viewer ran locally from the Windows launcher at
`http://127.0.0.1:8765`. Phase 7 starts from Phase 6 commit
`49e9a946dfd811f3b7e6556fb09a61f623995cb5`. Phase 6 PR #52 is stacked on
the unmerged Phase 5 branch, with LIKITHSJ requested as reviewer.

The application provides a dataset explorer for three processed datasets,
seven model checkpoint metadata records, archived full-MLP performance and
prediction browsing, SHAP and LIME viewers, historical attribution stability,
original-flow qualification and benchmark diagnostics, CSV exports and
methodology documents. The registry separates content integrity from
scientific status. Local files are optional and absent evidence is visibly
reported. The dataset aggregates were computed from local processed Parquet
snapshots. Their hashes identify the source snapshots.

The reviewed Phase 6 ZIP matched the working files before the authorized
documentation edits. The final Phase 6 commits preserved the measured
diagnostics and historical numeric evidence. Phase 7 adds a static compact
catalog and reads the existing artifacts without modifying them. The audit
and integration results are in [application testing](application_testing.md).

Offline classification remains disabled because this release did not
demonstrate implementation parity across the trusted model and preprocessor
bundles. Live SHAP and LIME remain disabled pending quality qualification and
service-level quotas. There is no operational detector, arbitrary model
loading, scanner, or traffic generation surface. Research claims retain
their recorded exploratory scope.

Phase 8 work is to verify model bundle parity and calibration provenance,
qualify explanation quality and latency under controlled workloads, define
release authentication and distribution, and review any deployment
separately. The current release is localhost-only.
