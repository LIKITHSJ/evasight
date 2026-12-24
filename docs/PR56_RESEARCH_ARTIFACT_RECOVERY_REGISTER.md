# PR #56 research artifact recovery register

Checkpoint: 2026-12-24 (Asia/Kolkata). Repository: `LIKITHSJ/evasight`; merged PR commit `ef6501f5f92e0160ecdeec669b16a687f9960433`.

Search covered project `artifacts/`, `data/processed/`, PR #56 source/document contracts, and existing PR review notes. Existing files were read and checksummed; no historical experiment was rerun and no substitute artifact was treated as equivalent.

| Evidence needed | Located exact evidence | Status / recovery action |
|---|---|---|
| Per-run `summary.json` and `instability.parquet` | None found in project artifacts or documented locations | Missing for the historical threshold-0.5 analyses and fixed-FPR result cases. Request original files, exact run IDs, commands/configs, and checksums from the custodian. |
| UNSW XGBoost model bundles and calibrators for seeds 0, 1, 2 | One `artifacts/xgb_unsw.json` and `artifacts/xgb_unsw_cal.joblib` only | Not the three exact seeded bundles. SHA-256: model `24c684fc3829615d1893bfc2c93522a51b618bcb5617bec02efb9bda699ee71f`; calibrator `363b4aa4e171cf4bd1772c72e519eaa5e11e39a2c0ea3b350ffcdcc3a0992e79`. Do not substitute for seed-specific models. |
| UNSW MLP checkpoints/preprocessors for seeds 0, 1, 2 | `artifacts/mlp_unsw_models/mlp_unsw.pt` and `mlp_unsw_preprocessor.joblib` | Existing single bundle has another directory contract and no per-seed identity. SHA-256 checkpoint `0e9cb1fde0f776461cfdcd3d55362c8562ee7c46b43989e39395ebda45541395`; preprocessor `c04c1b0ea001ebeeab71e6c995676344154c70ca5c453c9d18433cd2ca980379`. Not an exact replacement. |
| CIC XGBoost model/calibrator used by PR #56 | Existing `xgb_improved` and `xgb_cic2018_improved` model/calibrator files are present | These are one existing bundle per dataset, but PR run-specific model provenance/configuration and result outputs are missing. Recompute is not authorized here. |
| UNSW split files | `data/processed/unsw_nb15/{train,val,test}.parquet` found | Present; SHA-256: train `caab9e5d463912537a4b710a69475d23608b190d4f89bb2a6f021c8e132b2d86`; val `7992155d8602903105bdcfb5e5aab7cb761e998fdc101fa975342efa70089420`; test `0e2fb4e2c86ea85ab57557e11f8a72a84ea9a8a7adb6cbfcb1431c1ab8e26653`. A matching dataset hash alone cannot establish the exact run bundle or table lineage. |
| CIC splits and exact split manifests for PR results | Locally processed CIC split material exists; no PR-bound manifest/run packet located | Need exact source hashes, row order/identity, seed/model link, and exclusion/matching manifests. |
| Threshold selection | `paper/06_instability.md` says 1% FPR selected on validation; reports test FPR 4.1–5.5% | Scientific description exists, but no machine-readable selected thresholds, validation score hash, code revision, or per-model selection record was recovered. |
| Statistical outputs | Markdown tables in `paper/06_instability.md` | Reported estimates/intervals remain claims in the paper. No machine-readable inputs/outputs sufficient to independently recompute intervals were found. |
| Raw-margin/calibrated-score link | PR loader docs say contributions sum to XGBoost margin / MLP logit; operating threshold uses calibrated score | Interpretation mismatch remains. Request exact calibrated score-to-margin mapping, scale diagnostics, and definitions used by second-stage models. |

## Qualified application artifacts

The integrated candidate's existing CIC-IDS2017 application evidence was available and matched the catalog hashes before candidate testing. Thirteen exact files (the 3 processed CIC splits, model, preprocessor, and catalog-bound evidence payloads) were copied into the isolated temp candidate only, with source and copy hashes checked. The candidate registry then verified all seven entries. These files are excluded from the review ZIP; original workspace files remain untouched. Their exact digests and paths are present in the captured `artifact_copy_verification.log` and source manifest within the archive.

## Recovery packet requested

Request from the artifact custodian: one read-only archive with checksummed per-seed models and matching calibrators/preprocessors, exact train/validation/test manifests, selected validation thresholds and their source rows, run commands/configurations, all per-run `summary.json` and `instability.parquet`, and table/interval generation code. Record provenance and hashes before any later reproduction. No approximate bundle should be used to backfill a missing historical result.
