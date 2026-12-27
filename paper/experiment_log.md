# Evasight experiment log

This log records experiments and evidence discovered during maintenance. Documentation
updates are not experiments. Dates are included only when present in a repository record or
provided run description; artifact modification times are not treated as experiment dates.

## 2026-11-23 — Project status: XGBoost and attacks

- **Evidence:** `docs/STATUS.md`, README and model JSON artifacts.
- **Reported scope:** leak-aware splits, XGBoost baselines and perturbation attacks for all
  three datasets.
- **Status:** historical project-reported benchmark. Model files confirm features and best
  iterations, but not all test metrics. Different calibrated numbers appear in the status
  records and the later supplied metrics; reconcile run versions before final reporting.
- **Artifact paths:** `artifacts/xgb_improved.json`,
  `artifacts/xgb_cic2018_improved.json`, `artifacts/xgb_unsw.json` and matching calibration
  joblibs. Files are local or repository artifacts; no new files were created by this update.
- **Source revision:** current repository `HEAD` is `1b31bd1`; no matching per-run source
  commit is recorded in the artifacts.

## Date not recorded — CIC-IDS2017 MLP stratified smoke test

- **Evidence:** run values supplied in the research brief and a local smoke checkpoint.
- **Scope:** stratified 20,000/5,000/5,000 train/validation/test sample; 79 numeric features;
  two epochs; seed 42; batch size 2,048; shuffle buffer 8,192.
- **Outcome:** best epoch 2; validation BCE 0.346835; metrics recorded in
  `experimental_results.md`.
- **Classification:** preliminary smoke test, not a full-dataset benchmark.
- **Artifacts:** ignored local checkpoint/preprocessor under `artifacts/mlp_smoke_models/`.
- **Source revision and exact run command:** not embedded in the checkpoint or supplied run
  record.

## Date not recorded — Six-example MLP SHAP/LIME smoke test

- **Evidence:** supplied experiment notes and local
  `artifacts/mlp_smoke_explanations/mlp_cic2017_smoke_metadata.json`.
- **Scope:** six CIC-IDS2017 smoke-checkpoint observations, 79 features; SHAP
  GradientExplainer (100-row training background, 128 samples); LIME Tabular (1,000
  samples per observation).
- **Outcome:** both explainers returned results; no stability or inferential conclusion.
- **Classification:** exploratory software/behavior check only, using the MLP smoke
  checkpoint, not the completed full MLP checkpoint.
- **Source revision and exact run command:** not recorded.

## Date not recorded — Explainer functionality checks

- **Evidence:** user-supplied experiment record; no run manifests located.
- **Scope:** SHAP TreeExplainer on XGBoost, SHAP GradientExplainer on PyTorch, and LIME
  on a synthetic prediction function, a trained synthetic XGBoost model and the Evasight
  MLP smoke checkpoint.
- **Outcome:** the explainers generated outputs in the reported environment. This validates
  basic functionality only, not stability, correctness under perturbation or model fidelity.
- **Environment:** SHAP 0.51.0 and LIME 0.2.0.1 were reported; SHAP used a local MAPLE
  import guard as described in `reproducibility.md`.

## 2026-11-28 — Completed full CIC-IDS2017 MLP baseline

- **Evidence:** the complete training terminal output was supplied directly to the research
  assistant, and its reported configuration/results match the ignored local checkpoint
  `artifacts/mlp_full_models/mlp_cic2017_improved.pt` and preprocessor metadata.
- **Classification:** completed full CIC-IDS2017 MLP baseline. This is not a robustness
  experiment, and independent reproduction is not complete.
- **Partitions:** train 1,270,642; validation 267,435; test 274,132 rows. Full training and
  validation partition sizes were verified; the test partition size is also recorded.
- **Configuration:** architecture 79 → 128 → 64 → 32 → 1; learning rate 0.001; batch size
  4,096; maximum 50 epochs; patience 5; seed 42; CPU, four threads; shuffle buffer 65,536;
  dropout 0.2.
- **Outcome:** best epoch 13; best validation BCE 0.08116819488130779; training stopped at
  epoch 18. Raw and isotonic-calibrated test metrics are in `experimental_results.md`.
- **Artifacts:** `artifacts/mlp_full_models/mlp_cic2017_improved.pt` and
  `artifacts/mlp_full_models/mlp_cic2017_improved_preprocessor.joblib`; ignored/local, do
  not commit.
- **Remaining provenance:** identify the source commit, associate exact dataset hashes with
  the run, and archive the complete execution log to enable stronger independent
  reproducibility. The checkpoint has no source hash or dataset checksum association.
- **Environment note:** loading the preprocessor in the inspected interpreter emitted
  scikit-learn version warnings (serialized 1.9.1, current interpreter 1.4.2).

## 2026-11-28 — Completed full CSE-CIC-IDS2018 Improved MLP baseline

- **Evidence:** full 39-epoch training/validation history and final results supplied in the
  experiment record; local checkpoint metadata matches the reported configuration, selected
  epoch, validation loss, features and test metrics. Category supports were counted from
  `data/processed/cic_ids2018_improved/test.parquet`.
- **Classification:** completed full-data detection baseline, not a robustness result or an
  independent reproduction.
- **Partitions:** 5,607,932 train / 1,167,746 validation / 1,210,959 test rows
  (7,986,637 total). The complete training partition was used; validation was used for early
  stopping and isotonic calibration, with test held out for final evaluation.
- **Configuration:** 79 numerical inputs; architecture 79 → 128 → 64 → 32 → 1; Adam;
  BCEWithLogitsLoss; learning rate 0.001; batch 4,096; max 50 epochs; patience 5; seed 42;
  CPU, four threads; shuffle buffer 65,536; dropout 0.2.
- **Outcome:** best epoch 34; best validation BCE 0.0017749854158630768; stopped at epoch
  39. The supplied epoch history is recorded in `experimental_results.md`.
- **Test result:** raw/calibrated ROC-AUC 0.9998328333/0.9996433201; PR-AUC
  0.9998393043/0.9996211737; Brier 0.0007066405/0.0005755883; ECE
  0.0011599217/0.0003442207; TPR@1% FPR 0.9993081023/0.9993067597; benign FPR@0.5
  0.0000611964/0.0001325922. Calibration improves Brier/ECE but slightly lowers AUCs and
  increases benign FPR at 0.5; details and per-category results are in the evidence ledger.
- **Category findings:** the test partition has 686,315 benign rows and 524,644 attack
  rows. Dropbox Download has 0/13 recall; DoS Slowloris recall is about 73.2% on 1,274
  rows; Web Attack - SQL recall is 4/6. These are weaknesses requiring follow-up; the tiny
  SQL support makes its recall highly uncertain.
- **Derived error counts:** multiplying the stored per-category recalls by the test supports
  gives 852 approximate raw attack false negatives and 685 calibrated false negatives.
  Slowloris (341 raw misses) and NMAP Portscan (427) account for 768/852, about 90%, of
  raw misses. The FPR metrics imply about 42 raw and 91 calibrated benign false positives
  at threshold 0.5. Calibration's reduction in estimated attack misses therefore comes
  with more benign false positives; it is not a universal detection improvement.
- **Count verification:** category supports were read from the actual CIC-IDS2018 test
  Parquet and sum to 1,210,959. The checkpoint stores per-category recalls, but no
  prediction arrays or confusion matrices were available; missed/false-positive counts are
  derived estimates, not direct confusion-matrix counts. Detailed category values are in
  `experimental_results.md`.
- **Operating-point caveat:** attacks are 43.32% of this test partition. ROC-AUC measures
  ranking across thresholds; the fixed-0.5 confusion trade-off and rare-category
  uncertainty must be considered separately for operational effectiveness.
- **Artifacts:** `artifacts/mlp_cic2018_models/mlp_cic2018_improved.pt` (89,859 bytes) and
  `artifacts/mlp_cic2018_models/mlp_cic2018_improved_preprocessor.joblib` (6,034 bytes);
  local generated artifacts, do not commit.
- **Environment:** the run record identifies Windows, Smart App Control enabled, and the
  separate `evasight-sac-test` environment. Repository `.venv` package versions and the
  previously reported run-environment package versions are distinguished in
  `reproducibility.md`; exact runtime binding still needs a lock/freeze record.
- **Remaining provenance and science:** source commit, dataset-hash association and an
  archived original terminal log are missing. The high benchmark AUCs do not establish
  adversarial robustness; test feature ablation and the `fwd_init_win_bytes` shortcut.
  Full-model SHAP/LIME and adversarial explanation-stability experiments are pending.

## 2026-11-28 — CIC-IDS2018 MLP exact reproducibility / deterministic rerun

- **Classification:** repeatability experiment using the same dataset partitions, code path,
  random seed and training configuration as the completed CIC-IDS2018 baseline. This is
  not a new independent benchmark, a separate architecture or a third independent trial.
- **Partitions/configuration:** 5,607,932 train / 1,167,746 validation / 1,210,959 test
  (7,986,637 total); 79 numerical features, zero categorical features; hidden layers
  128/64/32, ReLU, dropout 0.2, one-logit output; learning rate 0.001; batch 4,096; max 50
  epochs; patience 5; seed 42; four CPU threads; shuffle buffer 65,536.
- **Repeatability:** the supplied run records identical epoch-by-epoch training and
  validation BCE histories. Both selected epoch 34, best validation BCE
  0.0017749854158630768, and stopped after epoch 39.
- **Evaluation:** exact raw/calibrated metrics match the original baseline: ROC-AUC
  0.9998328332671429/0.9996433201263473; PR-AUC
  0.9998393042699056/0.9996211736990037; Brier
  0.0007066404796205461/0.0005755882593803108; ECE
  0.0011599216779981903/0.000344220710041977; TPR@1% FPR
  0.999308102256006/0.9993067596949815; benign FPR@0.5
  0.00006119638941302463/0.00013259217706155336. Calibration improves Brier/ECE while
  slightly reducing AUCs and increasing benign FPR, not every metric.
- **Artifact verification:** original and rerun checkpoints have identical SHA-256
  `B83FE5B80B2F20258C21A627A7B67B05D3FCB096618F09B2B89F2EF440425D4C`; original and
  rerun preprocessors have identical SHA-256
  `889432D5C95D19F9D36FEBC7CD9C08515D65A69AD43DF8BDE6072D933F182913`. All four file
  hashes were recomputed locally. Paths and file-specific values are in
  `experimental_results.md`.
- **Interpretation:** byte-identical saved artifacts and identical BCE histories support
  deterministic repeatability under this tested setup. This does not establish
  cross-platform reproducibility, independent benchmark performance, or validate the
  explanation-instability hypothesis.
- **Remaining limitations:** only seed 42 was tested; multi-seed variability is unknown.
  Partition counts were verified, but source dataset files were not checked against
  cryptographic hashes. A Git commit identifier and complete software-environment
  fingerprint are not independently associated with both runs. No new adversarial or
  explanation-stability experiment was performed.

## 2026-11-28 — Research documentation maintenance

- Created/updated the integrated manuscript and evidence ledgers.
- Verified local split sizes, tracked configuration row counts, model best-iteration
  attributes, MLP checkpoint metadata, and the relevant official publication/dataset pages.
- No model training, perturbation experiment or explanation experiment was run in this
  documentation pass.

## 2026-12-05 — Full CIC-IDS2017 MLP explanations and SHAP audits

- **Evidence:** local `artifacts/mlp_full_explanations/` metadata, CSV and NPZ artifacts.
- **Scope:** complete-test prediction consistency; 472-observation full-model SHAP/LIME
  cohort; 59-observation controlled SHAP convergence and corrected nested-background
  sensitivity audits.
- **Prediction consistency:** the complete test partition reproduced checkpoint raw and
  calibrated metrics and category recalls. Checkpoint SHA-256
  `211825A46A924108A982220971FE2419BF42ED1E3F38B32B2F79B5CD04DB5712` and preprocessor
  SHA-256 `F38749A8142D608A1FB48346657D399E1DB2E14075F2ABDBD4A7DB0F862D9B93`.
- **Full-model explanations:** SHAP used GradientExplainer, 128 training-background rows
  and 100 initial integration samples. LIME used LimeTabularExplainer and 1,000
  perturbation samples per observation. Initial completeness and local-R² findings are
  recorded in `experimental_results.md`.
- **Convergence:** mean absolute completeness residuals decreased from 0.18977797 at 100
  samples to 0.02286324 at 5,000 samples. Feature rankings remained highly stable while
  relative attribution magnitudes continued to differ.
- **Background sensitivity:** nested 128/256/512-row backgrounds were rerun with corrected
  256-row sampling. The `_corrected` artifacts are authoritative; the earlier 256-row
  result is superseded for experiment history. The 512-row background is provisional.
- **Limitation:** these are exploratory explanation-quality audits on cohorts of 472 or
  59 observations, not a demonstration that explanation instability detects evasion.

## 2026-12-05 — CIC-IDS2017 MLP controlled adversarial pilot

- **Evidence:** `artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot/`.
- **Scope:** 24 correctly detected attack observations across 12 categories, 13 validity
  rules, cumulative epsilon values 0.1/0.25/0.5/1.0, and the existing grid attack.
- **Outcome:** 0.00%, 8.33%, 8.33%, and 20.83% pilot evasion at the four budgets. Mean
  calibrated score reductions were 0.006970, 0.049127, 0.065611 and 0.154244.
- **Validation:** all pilot flows passed validity and physical checks; recomputed calibrated
  scores exactly matched attack-search scores.
- **Provenance:** source commit
  `c985b8aa1e7fe70fb64762e2122ddd5fb246c081`, branch
  `sharath-full-mlp-explainability`, and corrected SHAP background SHA-256
  `C7FAE9558FEF172DC372D7AA9DBA2A9002AB604B4C545B5F66A71E9B01439244`.
- **Limitation:** this was a 24-observation feature-space perturbation pilot, not a
  full-test evasion estimate or live-network attack. The paired clean/adversarial SHAP
  experiment was generated later as a separate reconstructed run; see the Phase 4 entry.

## 2026-12-05 — Phase 4 corrected attack and paired-SHAP validation

- **Correction and safeguards:** added explicit `blocked`, `historical` and
  `conservative_sensitivity` modes; nonzero searches are blocked by default. Added input,
  budget, score-output and feature-consistency validation, conservative allowlisting and
  exact zero-action safeguards. Historical execution remains available for reproducibility.
- **Regression:** the supplied Phase 4 validation record reports 142 passing tests. A rerun
  in this checkout could not start: `.venv` points to a missing Python 3.11 base install,
  and the available standalone Python 3.13 has no pytest or project dependencies. All
  modified Python files passed `py_compile`; Ruff and `git diff --check` passed. The suite
  therefore was not independently rerun during this documentation/commit pass.
- **Original cohort validation:** revalidated all 24 CIC-IDS2017 observations, the 83-column
  canonical/79-feature MLP alignment, clean predictions, labels, categories, hashes, and
  all 13 validity rules. Clean raw and calibrated predictions reproduced with maximum
  difference zero.
- **Conservative-sensitivity v2:** cumulative epsilon 0.10/0.25/0.50/1.00 produced
  0/0/2/4 evaded observations and 0/2/3/11 changed observations. These are sensitivity
  results, not primary attack approval or population estimates. Temporal features were
  preserved; delay-only evasion and packet-level realism were not established.
- **Paired-SHAP convergence:** SHAP 0.51.0 GradientExplainer, raw MLP probability output,
  calibrated probability for evasion, 512-row seed-43 background, 100,000 integration
  samples and ten seeds (42–51). The five conditions and five output files are documented
  with checksums in `reproducibility.md`. The computation is newly reconstructed, not an
  exact historical-generator reproduction.
- **Independent artifact audit:** verified exactly five files, safe NPZ contents, finite
  arrays, row identity and shape, source hashes, SHAP means/variance, completeness,
  across-seed uncertainty and all 96 paired metric records. Audit passed.
- **Phase boundary at that checkpoint:** the paired artifacts were available. The subsequent
  Phase 5 descriptive analysis is recorded below.

## Phase 5 — Retrospective analysis of corrected paired SHAP

The local exploratory analysis used the verified Phase 4 inputs and created a separate
versioned output directory. It compared four crossing with seven changed-but-detected
observations at epsilon 1.00 and retained 13 unchanged flows as controls. The analysis
also audited matched-seed variation, single-observation sensitivity, and capture provenance.
No formal inference or predictive validation was performed. Independent acceptance of the
supplied exploratory evidence is recorded in the subsequent checkpoint. See [the Phase 5 record](experimental_results.md#12-phase-5-exploratory-statistical-analysis)
and [the versioned protocol](../docs/phase5_exploratory_protocol_v1.md).

### Phase 5 final correction checkpoint

Independent review accepted the supplied evidence, including the five descriptive effects.
Revision 2 adds explicit
unavailable-contrast handling, a protected output argument, and two vector figure revisions.
The six saved CSVs are byte-identical to revision 1. The separately versioned capture audit
reproduces exact flow-to-interim links and source-day attribution. Within-source timestamp
alignment remains unverified. [Revision 2 protocol](../docs/phase5_exploratory_protocol_v2.md)


## Phase 6 development closure

Completed prior-use and capture qualification, froze the original-flow diagnostic
protocol, and ran the sequential resource-guarded SHAP and LIME workers on six
validation originals. Same-seed replay reproduced the numerical weights.
The local review archive and the diagnostic manifests bind the recorded inputs
and outputs. The user authorized publication for collaborator review.
See the [decision register](../docs/phase6_research_decision_register.md).


## Phase 10C closure

Local execution evaluated the anchor-weighting grid, confirmed the
selected 25% weight on untouched validation originals, and qualified it
on a fresh test cohort. Each selected configuration run passed all 12
distinct checks. Final independent approval followed the arithmetic,
qualification, archive and patch verification recorded in the
[acceptance register](../docs/phase10_acceptance.md). The original
10/12 qualification and development evidence were preserved.


## Phase 10D operational validation

Phase 10D inventoried nine processed partitions, audited the historical cache and ran the frozen score-only diagnostic. No primary evaluation was performed. [Audit](../docs/phase10d_operational_validation_report.md).


## Phase 10D adaptive follow-up

The adaptive follow-up examined new source and compatibility routes, tested outcome-free cohort intake, and drafted a data request. The independent comparison is awaiting custodian evidence. [Follow-up](../docs/phase10d_followup_results.md).

The expanded IoT-23 v1 grouping assessor used the saved 30,423,390-row
audit and publisher context aggregate. Seven candidate contexts
remained after exact-event and collection-context grouping, or six
if the conditional host link holds. Device or session independence
remains unverified. No cohort was frozen and no model was fitted.
[Expanded benchmark results](../docs/phase10d_expanded_benchmark_results.md).

## 2026-12-26 — Phase 10F rerun of the instability study

- **Scope:** unmodified `run_stability.py` and `check_gain.py`, all 14 archived configurations, inputs verified
  by SHA-256, on Windows x86-64 instead of macOS on ARM.
- **Outcome:** counts match in 12 of 14. On the main measure four of six models match to four decimals, and
  the other two move by at most 0.003. No model shows a clear gain, as before.
- **Limit:** the 1% threshold depends on last-digit rounding of tied calibrated scores.
- **Outputs:** `results/instability_replay/`. See [Phase 10F](../docs/PHASE10F.md).

## 2026-12-26 — Phase 10E prediction and SHAP qualification

- **Scope:** eight archived study detectors, with gates frozen before the runs. No training.
- **Prediction:** four pass. `xgb_unsw40_s2` and the three UNSW-NB15 MLPs fail the calibration-refit gate, probably
  through rounding, which is not proven. The gate was not loosened.
- **SHAP:** the three released XGBoost detectors pass on 232 test rows each. UNSW-NB15 passes fidelity
  narrowly, 211 of 232 with 209 needed.
- **Records:** [prediction](../docs/phase10e_prediction_results.md), [SHAP](../docs/phase10e_shap_results.md).

## 2026-12-26 — Phase 10J detector scores for the paper

- **Scope:** test AUC, false-positive rate and recall of the same eight detectors, recomputed from verified files.
- **Outcome:** false-positive rate and recall equal the archived values. XGBoost AUC is 0.9988, 1.0000 and 0.9642 to
  0.9652 for CIC-IDS2017, CSE-CIC-IDS2018 and UNSW-NB15.
- **Record:** `docs/audit/phase10j_detectors.json`.

## 2026-12-27 — Main result in the application, first run on a Mac

- **Reason:** the application had the instability study models but not the result. The stability page showed only
  the 24-flow pilot, which could be read as support for instability as a sign of evasion.
- **Changes:** Overview shows the gain for the six UNSW-NB15 models (Table 4 of the paper) and lists Phases 10E and 10F.
  The stability page is marked as pilot only. A note explains that the quality label does not compare SHAP with LIME.
- **Mac run:** complete copy on an Apple M2 with Python 3.13.7. All 21 files verified and all nine self-checks passed,
  with a largest difference of 1.03e-5. Test position 12104 gives the same probabilities as on Windows.
- **Tests on the Mac:** 377 passed and 7 skipped, with each test file run on its own. The two paper tests and the
  style check also passed. The browser tests were not run.
- **Open:** running all test files in one process ends in a segmentation fault on the Mac. The cause is not confirmed.
- **Limit:** no model, data or result file was changed.

## 2026-12-27 — New design and page fixes in the application

- **Reason:** the pages were hard to read, and the prediction page hid its paging and gave no reason for an empty search.
- **Design:** new layout for all pages. Overview shows the three steps of the instability analysis (Tables 2, 3 and 4 of the
  paper) and an example flow at the five attack budgets. The stability page plots the 24 pilot flows by three measurements.
- **Prediction page:** all records are in one list with their types, a result is marked when it belongs to an earlier
  choice, SHAP and LIME can be compared for one record, and reports can be saved after the service has discarded the job.
- **Other fixes:** a short connection loss no longer ends a job, saved predictions can be opened at a position, the group
  filter also applies to the plot, and the About page links to the final paper.
- **Tests on the Mac:** 377 passed and 7 skipped, with each test file run on its own. Style check and paper tests passed.
  One browser test was added. The browser tests still have to be run with the real models.
- **Limit:** no model, data or result file was changed.

## 2026-12-27 — MLP training corrected in the paper, Phase 10D closed

- **MLP training:** the paper said that validation data was used to stop training. The saved UNSW-NB15 checkpoints give
  best epochs 50, 49 and 50 (seeds 0, 1 and 2) with a limit of 50 and a patience of 5, so early stopping never
  triggered. Validation data selected the best epoch and set the calibration. The text is corrected and a limitation added.
- **Phase 10D:** closed as search finished, goal not met. ASNM and DReLAB contain deliberate evasion but do not meet the
  requirements. Both are now cited. They were assessed from their papers, and no data was downloaded.
- **Windows check of the application change:** 15 of 15 Edge tests and 383 Python tests passed, 4 skipped. The Python
  tests ran in three groups, so the Mac crash with all files in one process was not tested on Windows.
- **Windows check of the new design:** 16 of 16 Edge tests and 383 Python tests passed, 4 skipped, run in the same way.
- **Limit:** no model, data or result file was changed.
