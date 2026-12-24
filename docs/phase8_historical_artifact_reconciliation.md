# Phase 8 historical artifact reconciliation

Audit baseline: `663729ec4be6a219cb1fba1de66178ce76375ee3`. The five manifests
contain 54 distinct expected paths and 54 distinct expected SHA-256 digests.
Identical digest matches in multiple locations are copies of the same expected
bytes. No manifest rows were duplicates.

| Status at expected path | Count | Recovery evidence |
| --- | ---: | --- |
| Verified | 9 | Exact bytes at the registered path |
| Missing | 40 | 19 exact copies located elsewhere, 18 entries with differing same-name candidates, 3 with no same-name candidate |
| Digest mismatch | 5 | Local bytes measured; no exact historical counterpart located |

The [reconciliation CSV](audit/phase8_historical_artifacts.csv) records each
manifest row, full digests, sizes, evidence locations and recovery status.
Paths are relative to the current worktree unless anchored at %USERPROFILE%.
An exclamation mark separates an archive path from its member. A basename
match records a search candidate only. Generic names such as train.parquet
and attack_summary.csv occur in multiple dataset and run directories.

## Located historical bytes

The sibling Evasight worktree has the eight original CIC-IDS2017 CSVs and ten
CIC-IDS2018 CSVs at the same repository-relative paths. The v3 tar in Downloads
matches the bundle digest. These are verified alternate locations. No recovery
copy was written into the audit worktree. The remaining 21 missing entries
require original backups. Sixteen are from the CIC-IDS2018 and UNSW v1
manifest and five are from the CIC-IDS2017 v2 manifest. The verified v3 tar
contains improved CIC-IDS2018 and v5 outputs, whose same-name files did not
match the older entries. Their coexistence does not establish migration of
any missing bytes.

## Five mismatches

Full expected and observed digests are in the CSV. The prefixes below
identify the pairs.

| Expected path | Expected SHA-256 prefix | Observed SHA-256 prefix | Bytes |
| --- | --- | --- | ---: |
| data/interim/cic_ids2017_improved_splitmeta.parquet | 9629b76e6cb8 | fda9cd9d2215 | 17,294,371 |
| artifacts/xgb_improved.json | 9e7d635cee51 | 9df94552bae2 | 935,391 |
| artifacts/xgb_improved_cal.joblib | 574b8308e645 | 1cdd1c18da15 | 2,071 |
| artifacts/xgb_unsw.json | d4164470b109 | 24c684fc3829 | 2,588,518 |
| artifacts/xgb_unsw_cal.joblib | 52d5ab77c350 | 363b4aa4e171 | 1,673 |

Commits 7f26f8c and 4b80ee6 document the historical manifest checkpoints.
Reachable Git history had no version or rename for the five artifact paths.
The paths are Git-ignored. The exact historical versions remain unresolved,
and the evidence did not establish a migration or a cause for any mismatch.
The [results ledger](../paper/experimental_results.md) already distinguishes
reported XGBoost metrics from inspected checkpoint metadata. The exact model,
calibrator and data revision behind those historical numerical results still
needs to be established. The split-metadata discrepancy limits exact
reconstruction of the corresponding historical split provenance.

## Scope and impact

The audit hashed 280 physical files in the project worktrees, approved project
backup locations and the identified review archives. It streamed archive
members of manifest-relevant file types. It did not extract archives, load
serialized models, modify artifacts or change expected digests.

- Phase 4 and Phase 5 retained findings remain scoped to their documented
  research artifacts. This audit did not reproduce those experiments. The
  unresolved historical outputs and split metadata limit end-to-end replay
  where the original inputs or upstream run history are required.
- Phase 6 diagnostic evidence and its bound historical inputs verified.
  Independent paired validation remains unresolved.
- Phase 7 viewer evidence and Phase 8 execution inputs are separate hash
  sets. All seven viewer artifacts and nine execution inputs verified. None
  of the five mismatched files is an input to the registered CIC-IDS2017 MLP
  or its SHAP and LIME workflows. This supports retaining local application
  acceptance independently of historical reproducibility.

Both Phase 8 review archives matched their recorded SHA-256 digests.

| Archive | SHA-256 |
| --- | --- |
| Final review | 8b9c85b9529aa0a81fd38b960356f47e83f37a75e3aa8f41da19a769f459deec |
| Closure review | 10e00271ae221bcdda1b15bb7c18d3b366d4e9dafbfe44b76a8b7545d69728c6 |
