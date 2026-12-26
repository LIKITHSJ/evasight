# Evasight reproducibility record

## 1. Repository and data

- Repository: `LIKITHSJ/evasight`.
- Revision inspected: `1b31bd1a63b7189a801a29a2a6e80021c119be22`.
- Working branch for the latest completed explanation and pilot work:
  `sharath-full-mlp-explainability`.
- Pilot source commit: `c985b8aa1e7fe70fb64762e2122ddd5fb246c081`.
- The worktree contains staged and unstaged changes to MLP source/tests. Model artifacts
  do not embed a commit hash; the observed `HEAD` must not be used as the model's source
  revision without a run record.
- Processed row counts are recorded in `04_datasets.md`.
- Dataset checksum manifests exist under `docs/checksums*.txt`; the CIC-IDS2017 archive
  checksum report says it has not been independently compared to a publisher checksum.
- Do not publish or commit ignored model, preprocessor, smoke-data or explanation artifacts.

## 2. Reported experiment environment

The supplied CIC-IDS2018 run record identifies the training environment as the separate
`evasight-sac-test` environment on Windows, with Smart App Control enabled, and reports
Python 3.11.6. Earlier run notes list NumPy 2.4.6, pandas 2.2.3, PyArrow 20.0.0, CPU
PyTorch 2.15.0, SciPy 1.17.1, scikit-learn 1.9.1, XGBoost 3.2.0, SHAP 0.51.0 and LIME
0.2.0.1. These were previously reported for the experiment environment, but the complete
`evasight-sac-test` environment itself is not available for direct inspection here.

The repository `.venv` was inspected locally. It runs Python 3.11.6 and contains PyTorch
2.15.0+cpu, NumPy 2.4.6, pandas 3.1.1, PyArrow 26.0.1, SciPy 1.17.1, scikit-learn 1.9.1,
XGBoost 3.2.0, SHAP 0.51.0 and LIME 0.2.0.1. This verifies the currently installed
repository-environment package versions, not that this `.venv` was the exact environment
used for the run; in particular, its pandas and PyArrow versions differ from the run notes.
An environment lock or archived `pip freeze` is still needed to bind package versions to
the experiment.

The system-path interpreter inspected separately is Python 3.11.6, PyTorch 2.2.2+cpu,
NumPy 1.26.4, pandas 2.0.3, PyArrow 23.0.1, scikit-learn 1.4.2 and XGBoost 3.2.0; SHAP
and LIME are not installed there. Loading the local MLP preprocessors with this interpreter
emitted `InconsistentVersionWarning` for StandardScaler and IsotonicRegression serialized
by scikit-learn 1.9.1. Do not use this interpreter to claim reproduction of the serialized
calibration/scaler behavior.

The original project `.venv` is to remain untouched. Reproduction should use the explicitly
documented compatible environment and record a lock file or full `pip freeze` output.

## 3. SHAP compatibility workaround

The explanation run notes report SHAP 0.51.0 and a local compatibility modification in a
Windows temporary environment: an optional scikit-learn MAPLE import was guarded because
Smart App Control blocked it. The workaround is not an Evasight methodology contribution,
is not committed here, and is not included in the repository. Its exact file, patch and
environment hash were not supplied. The explanation run therefore used a modified local
installation, not an unmodified SHAP installation. Preserve the patch and environment
details before claiming exact reproduction.

## 4. MLP run configuration present in artifacts

### Smoke checkpoint

- CIC-IDS2017 sample partitions: 20,000 train / 5,000 validation / 5,000 test, stratified.
- Seed 42; CPU, four threads; batch size 2,048; max epochs 2; patience 2; learning rate
  0.001; dropout 0.2; shuffle buffer 8,192.
- Checkpoint/preprocessor: `artifacts/mlp_smoke_models/`.
- The sampled Parquet partitions and exact invocation are not present in the inspected
  directory, so the smoke run is not independently reconstructible from the checkpoint
  alone.

### Completed full CIC-IDS2017 MLP baseline

The full CIC-IDS2017 MLP run completed successfully on 2026-11-28. The complete terminal
output was supplied directly to the research assistant, and the reported run metadata and
metrics match the local checkpoint and preprocessor. The full partition sizes were verified:
1,270,642 train / 267,435 validation / 274,132 test rows.

- Architecture: 79 → 128 → 64 → 32 → 1; learning rate 0.001; batch size 4,096.
- Maximum 50 epochs; patience 5; seed 42; CPU with four threads; shuffle buffer 65,536;
  dropout 0.2.
- Best epoch 13; best validation BCE 0.08116819488130779; training stopped at epoch 18.
- Raw and isotonic-calibrated test metrics: see `experimental_results.md`.
- Checkpoint/preprocessor: `artifacts/mlp_full_models/`.
- Checkpoint SHA-256:
  `211825A46A924108A982220971FE2419BF42ED1E3F38B32B2F79B5CD04DB5712`.
- Preprocessor SHA-256:
  `F38749A8142D608A1FB48346657D399E1DB2E14075F2ABDBD4A7DB0F862D9B93`.

This is a completed full-data detection baseline, not a robustness experiment. Its run is
supported by the user-supplied execution evidence and matching local checkpoint metadata;
independent reproduction is not complete. The checkpoint does not identify the source
commit or associate dataset hashes with the run. The complete terminal log has not been
archived alongside the artifacts. Source commit identification, dataset hash association and
archival of the full execution log remain required for stronger independent reproducibility.

### Completed full CSE-CIC-IDS2018 Improved MLP baseline

The full CIC-IDS2018 experiment completed on 2026-11-28. The supplied run record contains
the complete 39-epoch training/validation BCE history and the test metrics; local checkpoint
metadata matches the reported selected epoch, validation loss, configuration, selected
features and raw/calibrated test metrics. The training record states that all training rows
were used and the test partition was held back for final evaluation. Locally inspected
Parquet metadata and test labels show:

- Partitions: 5,607,932 train / 1,167,746 validation / 1,210,959 test rows.
- Test categories: 686,315 benign rows and 524,644 attack rows; per-category supports and
  raw/calibrated recall are listed in `experimental_results.md`.
- Configuration: 79 numerical inputs; hidden layers 128/64/32; one logit; Adam;
  BCEWithLogitsLoss; learning rate 0.001; batch size 4,096; max 50 epochs; patience 5;
  seed 42; CPU, four threads; shuffle buffer 65,536; dropout 0.2.
- Selection and stopping: best epoch 34; best validation BCE
  0.0017749854158630768; training stopped at epoch 39.
- Calibration: IsotonicRegression fit to validation probabilities after epoch selection.
- Test evaluation: performed after selection/calibration; no test use for stopping or
  calibration is reported.
- Checkpoint and preprocessor: `artifacts/mlp_cic2018_models/`.

The locally observed files are `mlp_cic2018_improved.pt` (89,859 bytes) and
`mlp_cic2018_improved_preprocessor.joblib` (6,034 bytes). The checkpoint does not identify
the source commit or bind the run to dataset checksums. The supplied terminal history is
transcribed into the evidence ledger, but a separately archived original execution log and
run manifest are not present. Thus this is a completed full-data baseline, not an
independently reproduced result or a robustness result.

### CIC-IDS2018 MLP — Exact Reproducibility / Deterministic Rerun

The 2026-11-28 rerun is a repeatability experiment against the original full CIC-IDS2018
baseline. The supplied run record says it reused the same dataset partitions, code path,
seed and training configuration; it is not a new independent benchmark, a new architecture,
or a third independent trial. Partition counts were verified as 5,607,932 train, 1,167,746
validation and 1,210,959 test (7,986,637 total). Both executions used 79 numerical features,
zero categorical features, hidden layers 128/64/32, ReLU, dropout 0.2 and one output logit;
learning rate 0.001, batch size 4,096, max 50 epochs, patience 5, seed 42, four CPU threads
and shuffle buffer 65,536.

The two runs produced identical epoch-by-epoch training and validation BCE histories, both
selected epoch 34 with best validation BCE 0.0017749854158630768, and both stopped after
epoch 39. Their raw and isotonic-calibrated evaluation metrics are identical to the original
benchmark (full-precision values are in `experimental_results.md`).

SHA-256 was recomputed on the original and rerun files. The original and rerun model
checkpoints are byte-identical:
`B83FE5B80B2F20258C21A627A7B67B05D3FCB096618F09B2B89F2EF440425D4C`. The original and
rerun preprocessors are also byte-identical:
`889432D5C95D19F9D36FEBC7CD9C08515D65A69AD43DF8BDE6072D933F182913`. The original
directory is `artifacts/mlp_cic2018_models/`; the rerun directory is
`artifacts/mlp_cic2018_rerun_20261128_models/`.

This is evidence of deterministic repeatability and byte-level identity under the tested
setup, not cross-platform reproducibility. The partition row counts were checked, but source
dataset files were not independently verified with cryptographic checksums. A Git commit
identifier and complete software-environment fingerprint have not been independently
associated with both runs. Only seed 42 was tested, so multi-seed variability remains
unmeasured. This rerun evaluates training repeatability only and does not validate the
hypothesis that explanation instability detects adversarial evasion.

The MLP protocol fits the numerical scaler and category vocabularies from training data
only. The validation partition is used both for early stopping and, after epoch selection,
for isotonic calibration. The test partition is evaluated after selection/calibration and is
not used for either. This validation reuse matches the established project protocol but
should be disclosed as a limitation.

## 5. Explanation smoke-test configuration

- Reported additional compatibility checks: SHAP TreeExplainer on XGBoost; SHAP
  GradientExplainer on PyTorch; LIME on a synthetic predictor, a trained synthetic
  XGBoost model and the Evasight MLP smoke checkpoint.
- Model: CIC-IDS2017 MLP smoke checkpoint, not either completed full-dataset MLP checkpoint.
- Six observations; 79 numerical features; three benign and three attack examples.
- SHAP GradientExplainer; background of 100 random training examples; 128 samples.
- LIME Tabular; 1,000 samples per observation.
- Seed: 42.
- Outputs and metadata are under `artifacts/mlp_smoke_explanations/`, ignored by Git.
- No repeated-seed or perturbation stability evaluation was performed.

## 6. Full-model explanation and adversarial-pilot artifacts

The full CIC-IDS2017 explanation metadata records 79 numerical features, seed 42,
1,270,642 training rows, a 472-observation initial explanation cohort and a 128-row
training background. Packages retrieved from the actual experiment metadata were NumPy
2.4.6, pandas 2.2.3, PyArrow 20.0.0, scikit-learn 1.9.1, PyTorch 2.15.0, SHAP 0.51.0
and LIME 0.2.0.1.

- Initial SHAP: GradientExplainer, 100 integration samples.
- Controlled SHAP: fixed 59-observation cohort, 128-row initial background, 500/1,000/
  2,000/5,000 integration samples.
- Corrected SHAP background sensitivity: nested 128/256/512-row backgrounds, 5,000
  integration samples, seed 42 for experiments and seed 43 for corrected background
  selection.
- LIME: LimeTabularExplainer, 1,000 samples per observation.
- Corrected 512-row background SHA-256:
  `C7FAE9558FEF172DC372D7AA9DBA2A9002AB604B4C545B5F66A71E9B01439244`.

The earlier 256-row sensitivity artifacts are historical only. Files with the
`_corrected` suffix are authoritative.

The 24-observation MLP pilot used epsilon values 0.10, 0.25, 0.50 and 1.00; seed 42;
cumulative grid search; isotonic-calibrated probability scoring; 13 applicability rules;
MSS 1,460 bytes; 5-second activity timeout; 120-second flow timeout; unchanged packet
counts and victim-direction features. The pilot metadata records source commit
`c985b8aa1e7fe70fb64762e2122ddd5fb246c081` and branch
`sharath-full-mlp-explainability`.

The prediction archive was converted to a pickle-free NumPy archive for safe loading.
The verified safe archive is
`artifacts/mlp_full_explanations/cic2017_full_test_predictions_safe.npz`, with SHA-256
`205A4FD2D2A9F2A34298A212DD43D96C8B6FC44217F5A291CC2EBDA130F1FDFF`.

## 7. Commands and missing run manifests

The project CLI supports full MLP runs such as:

```powershell
python -m evasight.models.mlp cic2017
python -m evasight.models.mlp cic2018
python -m evasight.models.mlp unsw
```

These are instructions for a future/repeated run, not a claim that the observed artifacts
were produced by these exact commands. Save the command, environment lock, `git rev-parse
HEAD`, dirty-tree diff hash, dataset checksum, stdout log, artifact checksums and test
partition identity alongside every future run.

## 8. Corrected conservative-sensitivity v2 and paired-SHAP artifacts

The corrected sensitivity outputs are under
`artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot_conservative_sensitivity_v2/`.
The separately generated paired-SHAP outputs are under
`artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot_conservative_sensitivity_v2_paired_shap/`.
Both directories and all contents are ignored by the repository's `artifacts/` rule and
are intentionally not committed; metadata and checksums below preserve traceability.

- Cohort: original 24 CIC-IDS2017 test observations, two each across 12 categories; exact
  row indices are recorded in paired metadata. Canonical flow width 83; MLP input width 79.
- Attack modes: `blocked` (default), `historical` and explicitly selected
  `conservative_sensitivity`. Budgets 0.10/0.25/0.50/1.00 are cumulative; evasion uses
  isotonic-calibrated score and threshold 0.5. The historical pilot is distinct.
- Paired SHAP: GradientExplainer, SHAP 0.51.0; raw pre-calibration attack probability as
  the explained output; 512-row background selected with seed 43; 100,000 integration
  samples per run; independent seeds 42–51. Epsilon 0.10 reuses clean explanations because
  the inputs are identical. Ten-seed spread is a repeatability diagnostic, not a formal
  confidence interval.
- Background SHA-256: `C7FAE9558FEF172DC372D7AA9DBA2A9002AB604B4C545B5F66A71E9B01439244`.
- Source artifact SHA-256 values: checkpoint
  `211825A46A924108A982220971FE2419BF42ED1E3F38B32B2F79B5CD04DB5712`; preprocessor
  `F38749A8142D608A1FB48346657D399E1DB2E14075F2ABDBD4A7DB0F862D9B93`; clean pilot
  `BC682869A4BB29CB89A24353236A9C0F12BEEFFDD53CB097894B7AB7F9BA03A9`; historical
  paired archive `3C014E29FE87F89550613839ADBB50B786E1AE8DACAD6A2180CE60DB5704462F`.
  V2 epsilon files: 0.10 `919BCFAF19A11AD714B48E332E7F11C689159A023A0FB58A0EF50955542E3566`; 0.25
  `7C4333AA44AA4898C5EB2AFA611E3D1F6DEA282FC8A17D5EB352F591612C0F7C`; 0.50
  `AB8FACFC27217BB61E505BA0CC16D685FC35FE090F6C5DBE7B593FE186D40D7A`; 1.00
  `BC6BD133F961F0EAFF11DD59507B5B272ECBA1CE36194F6ED4DA38EC9BF743F5`.
- Recorded packages: NumPy 2.4.6, pandas 3.1.1, PyArrow 26.0.1, scikit-learn 1.9.1,
  PyTorch 2.15.0, SHAP 0.51.0 and SciPy 1.17.1.
- Five output files: `cic2017_mlp_paired_shap_conservative_sensitivity_v2.npz`,
  `paired_shap_summary.csv`, `paired_shap_by_observation.csv`,
  `paired_shap_paired_metrics_by_observation.csv` and `paired_shap_metadata.json`.
- Independent audit verified these files internally, including source hashes, arrays,
  row identities, completeness, uncertainty calculations and all 96 paired metric records.
  This is not an exact reproduction of the unavailable historical generator. Do not rerun
  the expensive SHAP computation to validate these existing outputs.

## 9. Phase 5 exploratory analysis

The analysis script is [analyze_paired_shap_conservative_v2.py](../scripts/analyze_paired_shap_conservative_v2.py).
The [versioned protocol](../docs/phase5_exploratory_protocol_v1.md) records the exact command,
input identities, metric definitions, and retrospective scope. The [observation dataset](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/observations.csv)
has 96 unique budget–flow pairs. The [output manifest](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/manifest.json) records script,
inputs, tolerances, package versions, and outputs.

The recorded environment was Python 3.11.6, NumPy 2.4.6, pandas 3.1.1, SciPy 1.17.1,
Matplotlib 3.11.2, and PyArrow 26.0.1 for the capture audit. Stored-metric
verification used `atol=1e-12` and `rtol=1e-9`. Nine new analytical regression
cases passed. The original revision 1 checkpoint recorded 164 passing tests. The current
revision 2 suite passed 171 tests with zero failures or skips, including 16 focused cases.

Six analytical CSVs and six figures in both PNG and PDF constitute 18 manifest-verified
outputs. All 16 trusted Phase 4 artifact hashes matched. Six ancillary artifacts matched
prospective baselines recorded in Phase 4R. Those prospective hashes document continuity
from the audit and do not independently establish earlier provenance. Independent review
accepted the supplied Phase 5 analytical evidence for retrospective exploratory use. The
full local test suite, original SHAP computation, and source-data capture audit are separate
records.

### Analysis revision 2 and capture-provenance audit

[Revision 2 source](../scripts/analyze_paired_shap_conservative_v2_revision2.py) retains the
original source and [revision 1 manifest](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/manifest.json).
Its [own manifest](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v2/manifest.json) records environment, input hashes, source hashes,
and its six CSV and two vector PDF hashes. The CSVs match revision 1 byte for byte.
Unavailable effect sizes are recorded as undefined. [Revision 2 protocol](../docs/phase5_exploratory_protocol_v2.md)

The [read-only capture utility](../scripts/audit_phase5_capture_mapping_v1.py) verifies input
hashes, hashes candidate rows, checks exact agreement across all 83 features plus label and
category, and requires one interim match per pilot flow. Capture day uses the matched
interim source field. The utility checks source-sequence alignment over the entire sidecar.
That check cannot establish individual timestamp order within a source.

The analytical outputs and figures are stored in Git-ignored versioned artifact directories.
The review package contains the actual CSVs, figures, and manifests. See the revision 2
protocol for commands and input requirements.


## Phase 6 original-flow evidence

The [experiment and reproducibility record](../docs/phase6_reproducibility.md)
lists the controlled benchmark command, dependencies, and checksum for the
canonical diagnostic JSON. The [frozen protocol](../docs/phase6_original_flow_protocol_v1.md)
specifies selection, thresholds, seed replay, and resource ceilings. The
[Phase 6B qualification report](../docs/phase6b_cohort_qualification.md) binds
the exclusion ledger to the test snapshot. The registered diagnostics are
development results. Timing and memory can vary across reruns.

## Phase 8 application and diagnostics

See the [frozen Phase 8 protocol](../docs/phase8_execution_protocol.md) and the
[local release guide](../docs/phase8_release_readiness.md) for artifact handoff,
software versions and the original-flow execution workflow.

## Historical reconciliation follow-up

The audit located digest-exact copies for 19 of 40 historical entries absent
from the release worktree. The other 21 and all five historical mismatch
versions still require original backups. All seven viewer artifacts and nine
execution inputs still verify. Historical reproducibility remains open while
local release acceptance stands. The original closure run remains on record.
Eleven additional rejection-only checks passed during reconciliation.
See the [artifact reconciliation](../docs/phase8_historical_artifact_reconciliation.md) and [regression coverage](../docs/phase8_historical_regression_coverage.md).

## Phase 10B original-flow SHAP

The [frozen numerical protocol](../docs/phase10b_protocol.md) and
[qualification report](../docs/phase10b_shap_qualification.md) link immutable
input hashes, ordered features, full-frame training sample positions, prior-use
exclusions, software versions and the frozen qualification evidence. The
development comparison and selected setting were recorded before qualification.
The published historical Phase 8 and 9 records remain available for comparison.

## Phase 10C LIME qualification

Use the workspace Python and LIME 0.2.0.1. Set OMP_NUM_THREADS and
OPENBLAS_NUM_THREADS to 2. Run the development comparisons via
`python -m application.phase10c_lime <candidate>`. The freeze and
single qualification execution use `python -m application.phase10c_qualify
freeze` and `python -m application.phase10c_qualify qualify`, respectively.
The runners create evidence exclusively. For reproducibility use a
separate checkout with the output paths available, retaining the original
evidence and the fixture tests in this checkout. Preserve the frozen
configuration and ledger when reproducing the historical result.
[Protocol](../docs/phase10c_protocol.md).

## Phase 10C anchor-weighting follow-up

The versioned runner is `python -m application.phase10c_followup`.
Use OMP_NUM_THREADS=2 and OPENBLAS_NUM_THREADS=2. Run development,
confirmation, freeze and qualification in that order in an isolated
reproduction checkout. Output files are created exclusively. Consult
the frozen record for the exact cohort and source hashes. Each
qualification payload retains ordered reference identifiers and ordered
fit and holdout membership SHA-256 hashes computed over little-endian
64-bit training row identifiers. The attempted fits include the anchor
separately from the training-member hash.
[Protocol](../docs/phase10c_followup_v1_protocol.md).


The approved follow-up archive hash and the scope of independent
verification are recorded in the [Phase 10 acceptance register](../docs/phase10_acceptance.md).
Verification of the recorded arithmetic and provenance was independent
of local execution of the experiments.


## Phase 10D operational validation

Run python -m scripts.audit_phase10d_operational in a reproduction checkout where the exclusive output path is absent. The aggregate JSON binds the source, protocol, historical score cache, test data and prior-use ledger. [Protocol](../docs/phase10d_operational_validation_protocol.md).


## Phase 10D adaptive follow-up

For prospective intake, use python -m scripts.validate_phase10d_intake_v2 MANIFEST EVIDENCE_DIRECTORY inside the authorized environment. A successful metadata check remains provisional until supporting records are verified. The original command is retained in the historical review archives. [Prospective protocol](../docs/phase10d_followup_protocol.md).


## Phase 10D dataset-native alternative

Run python -m scripts.audit_phase10d_native_metadata against the IoT-23 v2 provider README. The versioned result records the exact input digest. The audit reads metadata only. [Protocol proposal](../docs/phase10d_native_model_protocol.md).


## Phase 10D executed dataset eligibility

Retrieve the versioned labeled-flow files and README paths from the executed audit, verify sizes and SHA-256, and run python -m scripts.audit_phase10d_iot23_flows on the downloaded directory. Name local files as capture.conn.log.labeled and capture.README.md. [Protocol](../docs/phase10d_executed_benchmark_protocol.md).
## Phase 10D handover reproduction

Review the saved aggregates without opening the raw flow tables.
From the repository root, reproduce the eligibility result with
`python -m scripts.assess_phase10d_expanded_groups docs/audit/phase10d_expanded_flow_audit.json docs/audit/phase10d_expanded_group_context.json`.
Compare the JSON with the [versioned eligibility record](../docs/audit/phase10d_expanded_group_eligibility_v1.json).
The original and expansion receipts contain the per-file public sources,
sizes and SHA-256 values. Verify an authorized durable backup against
its manifest before using any files. The [portable handover](../docs/EVASIGHT_COLLABORATOR_HANDOVER.md)
lists runtime artifacts, application commands and recovery paths.

## Phase 10D evidence search update — 24 December 2026

The evidence search found no newly eligible benchmark or operational evasion cohort. Fully verified independent evaluation groups remain 0; the IoT-23 candidate upper bound remains six against the unchanged seven-group requirement. CTU-13 reuses host identities across scenarios; CTU-IDSEVAL-6 has only six captures; CICIoT2023 and TON_IoT do not publicly establish the required row-to-group keys. CIC IoT-DIAD 2024 is a promising metadata lead because it publishes device-labeled packet data and a separate flow table, but its flow-to-device/session crosswalk and per-group class support are not established; no registered download was attempted. Public DARPA E5 labels a lab engagement, LANL publishes linked host/network telemetry without the required adjudicated concealment endpoint, and other incident/IDS labels do not satisfy the operational evasion definition. No datasets were acquired and no model outcomes were opened. Details and verified source links: [Phase 10D evidence resolution](../docs/phase10d_evidence_resolution_2026-12-24.md).


## Phase 10F

Only 28/54 historical and 9/33 PR #57 inputs verified. See [recovery requirements](../docs/PHASE10F.md).
