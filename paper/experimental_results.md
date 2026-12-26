# Evasight experimental results ledger

**Status:** living ledger; results below are not final benchmark claims unless explicitly
marked as artifact-backed and reproducibility-complete. This file distinguishes supplied
historical reports, tracked project records and local ignored artifacts.

## 1. Detection-model evidence

### 1.1 XGBoost metrics supplied as historical results

The following numerical metrics were supplied in the research brief as earlier experiment
outputs. The local XGBoost model files confirm the feature counts and `best_iteration`
attributes shown below, but do not store the full test metrics. The metrics are therefore
**previously reported, not independently reproduced or accepted as final results**.

| Dataset | Best iteration | Raw ROC-AUC | Raw PR-AUC | Raw Brier | Raw ECE | Raw TPR@1% FPR | Calibrated ROC-AUC | Calibrated PR-AUC | Calibrated Brier | Benign FPR@0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CIC-IDS2017 Improved | 283 | 1.00000 | 0.99999 | 0.00032 | 0.00048 | 0.9999 | 0.99937 | 0.99902 | Not supplied | 0.0042% |
| CSE-CIC-IDS2018 Improved | 306 | 1.00000 | 1.00000 | 0.00031 | 0.00029 | Not supplied | Not supplied | Not supplied | 0.00033 | 0.0284% |
| UNSW-NB15 | 475 | 0.96457 | 0.94728 | 0.11533 | 0.12676 | 0.6939 | 0.96395 | 0.94058 | Not supplied | 25.4233% |

The historical report also gives CSE-CIC-IDS2018 Slowloris recall 0.8187 and Dropbox
Download recall 0/13. Very small support makes the latter descriptive only.

### 1.2 What tracked records independently confirm

The local model JSON files report these XGBoost attributes:

| File | Features | Best iteration | Stored best validation score |
|---|---:|---:|---:|
| `artifacts/xgb_improved.json` | 79 | 283 | 0.0003188098 |
| `artifacts/xgb_cic2018_improved.json` | 79 | 306 | 0.0001688417 |
| `artifacts/xgb_unsw.json` | 42 | 475 | 0.13521797 |

These values corroborate model-selection metadata, not the test metrics above. The code
uses validation log loss for early stopping.

The earlier `docs/STATUS.md`/README baseline table reports calibrated AUCs and benign
false-positive rates of 0.9988/0.002% for CIC-IDS2017, 1.0000/0.0077% for CSE-CIC-IDS2018,
and 0.9661/25.4% for UNSW-NB15. These differ from the separately supplied historical
calibration metrics. The exact model/data revision behind each result has not been reconciled.
Do not silently substitute one set for the other; version each run and verify the split and
calibration outputs before a final comparison.

### 1.3 Previously reported attack outcomes

`docs/STATUS.md` reports these attack outcomes on the leak-aware test partitions. Evasion
counts are among attacks detected before perturbation; budgets are cumulative.

| Dataset | Detected attacks in denominator | Evasions at ε=0.1 | Evasions at ε=1.0 |
|---|---:|---:|---:|
| CIC-IDS2017 Improved | 60,083 | 39 (0.06%) | 93 (0.15%) |
| CSE-CIC-IDS2018 Improved | 524,539 | 23 (0.00% when rounded to 2 decimals) | 197 (0.04%) |
| UNSW-NB15 | 18,335 | 382 (2.08%) | 1,002 (5.46%) |

These are tracked status-record results, not independently rerun during this documentation
update. The development experiment in `docs/audit/attack_dev_results.md` used a random
split and a throwaway model and is explicitly **not a paper result**. The report
`docs/audit/findings_2026-11-19.md` is also development analysis; it warns that observed
SHAP changes may track attack-likeness rather than evasion specificity.

## 2. MLP evidence

### 2.1 CIC-IDS2017 stratified smoke test

**Classification: preliminary smoke test; not a full-dataset benchmark.** The supplied
run description and local checkpoint metadata identify 20,000 training, 5,000 validation
and 5,000 test examples sampled/stratified by class. The sampled partitions are not the
preserved full-dataset partitions.

| Configuration | Value |
|---|---|
| Features | 79 numerical; 0 categorical |
| Learning rate / dropout | 0.001 / 0.2 |
| Batch size | 2,048 |
| Maximum epochs / patience | 2 / 2 |
| Seed / CPU threads | 42 / 4 |
| Shuffle buffer | 8,192 |
| Best epoch | 2 |

| Epoch | Training BCE | Validation BCE |
|---:|---:|---:|
| 1 | 0.613723 | 0.548301 |
| 2 | 0.469437 | 0.346835 |

| Test metric | Raw | Isotonic calibrated |
|---|---:|---:|
| ROC-AUC | 0.970264 | 0.975514 |
| PR-AUC | 0.954773 | 0.944538 |
| Brier score | 0.089077 | 0.037351 |
| ECE | 0.234010 | 0.020390 |
| TPR@1% FPR | 0.749091 | 0.762545 |
| Benign FPR@0.5 | 0.7436% | 1.6667% |

The supplied notes report low or zero recall for several attack categories at threshold 0.5.
Treat the observation as preliminary; sample-level category support is not recorded here.

Local artifacts, ignored by Git:

- `artifacts/mlp_smoke_models/mlp_cic2017_improved.pt`
- `artifacts/mlp_smoke_models/mlp_cic2017_improved_preprocessor.joblib`

### 2.2 Completed CIC-IDS2017 full MLP baseline

**Classification: completed full CIC-IDS2017 MLP baseline, supported by user-supplied
execution evidence and matching local checkpoint metadata.** The full training run
completed successfully on 28 November 2026. Its terminal output was supplied directly to
the research assistant, and the checkpoint at
`artifacts/mlp_full_models/mlp_cic2017_improved.pt` and preprocessor are present locally.
The run used the full verified CIC-IDS2017 partitions:

| Partition | Rows |
|---|---:|
| Train | 1,270,642 |
| Validation | 267,435 |
| Test | 274,132 |

| Configuration | Value |
|---|---|
| Architecture | 79 → 128 → 64 → 32 → 1 |
| Learning rate | 0.001 |
| Batch size | 4,096 |
| Maximum epochs | 50 |
| Patience | 5 |
| Seed | 42 |
| Device / CPU threads | CPU / 4 |
| Shuffle buffer | 65,536 |
| Dropout | 0.2 |
| Best epoch | 13 |
| Best validation BCE | 0.08116819488130779 |
| Training stopped | Epoch 18 |

The terminal output reports the following untouched test-partition metrics after selecting
the best epoch and fitting isotonic calibration on validation probabilities:

| Test metric | Raw | Isotonic calibrated |
|---|---:|---:|
| ROC-AUC | 0.9995144622 | 0.9994083069 |
| PR-AUC | 0.9988095222 | 0.9982143313 |
| Brier score | 0.0028689960 | 0.0031982549 |
| ECE | 0.0024555096 | 0.0077651668 |
| TPR@1% FPR | 0.9944286922 | 0.9943791927 |
| Benign FPR@0.5 (fraction) | 0.0005705654 | 0.0003834948 |

At raw probability threshold 0.5, the checkpoint reports recall 0.3257 for DoS
Slowhttptest, 0.5181 for DoS Slowloris, 0 for Heartbleed, 0 for Infiltration, 0 for
Web Attack - SQL Injection, and 0.6667 for Web Attack - XSS. The current processed
CIC-IDS2017 test file has 261, 579, 2, 6, 2 and 3 examples in those categories,
respectively, but the checkpoint does not store a test-partition hash. These support counts
may not identify the checkpoint's exact evaluation subset. If they do correspond, the tiny
supports make category recall highly uncertain.

**Provenance qualification:** the checkpoint demonstrates that a CIC-IDS2017 artifact with
full-run configuration and test metrics exists locally; the user-supplied execution output
and verified partition sizes establish that this was a completed full-partition baseline.
This is a detection baseline, not a robustness or explanation-stability experiment, and it is
not an independently reproduced result. The terminal output has not been archived with the
repository, and the run lacks a source commit identifier and an explicit association to
dataset checksums. Preserve and archive those provenance items before claiming stronger
independent reproducibility. The model and preprocessor remain ignored local artifacts and
must not be committed.

### 2.3 Completed CSE-CIC-IDS2018 Improved full MLP baseline

**Classification: completed full CSE-CIC-IDS2018 Improved MLP baseline.** The supplied
execution record reports successful training on the complete training partition and final
evaluation on the reserved test partition. The locally inspected checkpoint metadata matches
the reported architecture, best epoch, validation loss, training configuration and test
metrics. The actual test Parquet was also inspected to count each attack category.

| Partition | Rows |
|---|---:|
| Train | 5,607,932 |
| Validation | 1,167,746 |
| Test | 1,210,959 |
| Total | 7,986,637 |

| Configuration | Value |
|---|---|
| Architecture | 79 → 128 → 64 → 32 → 1 |
| Optimizer / loss / class weighting | Adam / BCEWithLogitsLoss / none |
| Learning rate | 0.001 |
| Batch size | 4,096 |
| Maximum epochs / patience | 50 / 5 |
| Seed | 42 |
| Device / CPU threads | CPU / 4 |
| Shuffle buffer | 65,536 |
| Dropout | 0.2 |
| Calibration | IsotonicRegression fitted on validation probabilities |
| Best epoch | 34 |
| Best validation BCE | 0.0017749854158630768 |
| Training stopped | Epoch 39 |

The supplied epoch history is retained below; epoch 34 was selected by validation BCE.

| Epoch | Training BCE | Validation BCE |
|---:|---:|---:|
| 1 | 0.048008 | 0.854736 |
| 2 | 0.015988 | 0.267352 |
| 3 | 0.009170 | 0.354305 |
| 4 | 0.006270 | 0.549060 |
| 5 | 0.004889 | 0.336142 |
| 6 | 0.004136 | 0.110540 |
| 7 | 0.003288 | 0.117147 |
| 8 | 0.002771 | 0.106552 |
| 9 | 0.002459 | 0.148464 |
| 10 | 0.002150 | 0.106476 |
| 11 | 0.001897 | 0.142876 |
| 12 | 0.001805 | 0.404926 |
| 13 | 0.001724 | 0.041089 |
| 14 | 0.001586 | 0.254326 |
| 15 | 0.001417 | 0.025913 |
| 16 | 0.001329 | 0.018619 |
| 17 | 0.001222 | 0.037084 |
| 18 | 0.001183 | 0.011843 |
| 19 | 0.001080 | 0.007139 |
| 20 | 0.001002 | 0.007742 |
| 21 | 0.001025 | 0.005728 |
| 22 | 0.000958 | 0.004103 |
| 23 | 0.000945 | 0.011237 |
| 24 | 0.000888 | 0.003376 |
| 25 | 0.000948 | 0.006967 |
| 26 | 0.000918 | 0.008952 |
| 27 | 0.000840 | 0.002782 |
| 28 | 0.000810 | 0.004840 |
| 29 | 0.000848 | 0.003387 |
| 30 | 0.000883 | 0.002930 |
| 31 | 0.000779 | 0.002570 |
| 32 | 0.000808 | 0.002069 |
| 33 | 0.000751 | 0.003054 |
| 34 | 0.000728 | 0.001775 |
| 35 | 0.000708 | 0.002701 |
| 36 | 0.000668 | 0.002706 |
| 37 | 0.000735 | 0.002660 |
| 38 | 0.000740 | 0.001914 |
| 39 | 0.000739 | 0.002232 |

The selected checkpoint's raw and isotonic-calibrated test metrics are:

| Test metric | Raw | Isotonic calibrated |
|---|---:|---:|
| ROC-AUC | 0.9998328333 | 0.9996433201 |
| PR-AUC | 0.9998393043 | 0.9996211737 |
| Brier score | 0.0007066405 | 0.0005755883 |
| ECE | 0.0011599217 | 0.0003442207 |
| TPR@1% FPR | 0.9993081023 | 0.9993067597 |
| Benign FPR@0.5 | 0.0000611964 (0.00612%) | 0.0001325922 (0.01326%) |

Calibration has a mixed effect: Brier score improves by approximately 18.5% and ECE by
approximately 70.3%; ROC-AUC and PR-AUC decrease slightly, TPR@1% FPR is nearly
unchanged, and benign FPR at the fixed 0.5 threshold increases by about 2.17 times. It is
not accurate to say calibration improved every metric.

Category supports were counted directly from `data/processed/cic_ids2018_improved/test.parquet`
(`attack_cat`). They sum to 1,210,959 observations: 686,315 benign and 524,644 attacks.
Attack missed counts below are derived by multiplying each stored checkpoint recall by
its observed support and rounding to the nearest integer. The product is integer-consistent
for every category, but the checkpoint directory contains no prediction arrays or confusion
matrices to independently confirm the derived counts.

| Category | Test support | Raw recall | Raw missed (approx.) | Isotonic recall | Isotonic missed (approx.) |
|---|---:|---:|---:|---:|---:|
| BENIGN | 686,315 | — | — | — | — |
| Botnet Ares | 21,439 | 0.9981342413 | 40 | 0.9986939689 | 28 |
| DDoS-HOIC | 162,344 | 0.9998952841 | 17 | 0.9999014438 | 16 |
| DDoS-LOIC-HTTP | 43,400 | 1.000000 | 0 | 1.000000 | 0 |
| DDoS-LOIC-UDP | 380 | 1.000000 | 0 | 1.000000 | 0 |
| DoS GoldenEye | 3,384 | 0.9997044917 | 1 | 1.000000 | 0 |
| DoS Hulk | 270,474 | 0.9999704223 | 8 | 0.9999778167 | 6 |
| DoS Slowloris | 1,274 | 0.7323390895 | 341 | 0.7346938776 | 338 |
| Infiltration - Communication Victim Attacker | 31 | 0.9677419355 | 1 | 0.9677419355 | 1 |
| Infiltration - Dropbox Download | 13 | 0.000000 | 13 | 0.000000 | 13 |
| Infiltration - NMAP Portscan | 7,732 | 0.9447749612 | 427 | 0.9637868598 | 280 |
| SSH-BruteForce | 14,130 | 1.000000 | 0 | 1.000000 | 0 |
| Web Attack - Brute Force | 20 | 0.950000 | 1 | 1.000000 | 0 |
| Web Attack - SQL | 6 | 0.6666666667 | 2 | 0.6666666667 | 2 |
| Web Attack - XSS | 17 | 0.9411764706 | 1 | 0.9411764706 | 1 |
| Attack total | 524,644 | — | **852** | — | **685** |
| All test observations | 1,210,959 | — | — | — | — |

Zero recall for Infiltration - Dropbox Download is an unresolved detection weakness; the
test support is 13. DoS Slowloris recall is lower than the other large categories (1,274
records), and Web Attack - SQL recall is 4/6 on a very small support. The latter and other
small-category recalls are descriptive and uncertain, not reliable population estimates.
Infiltration - NMAP Portscan also has a substantial derived miss count (427 of 7,732).
Slowloris and NMAP Portscan together account for 768/852, about 90%, of the derived raw
attack false negatives. Investigate these weaknesses before drawing operational conclusions.

At threshold 0.5, the benign FPR values imply approximately 42 benign false positives raw
and 91 after isotonic calibration (FPR multiplied by the 686,315 benign support). The
derived attack false negatives decrease from 852 to 685, but benign false positives increase.
The CIC-IDS2018 test set is attack-heavy (524,644/1,210,959, about 43.32% attack), so
aggregate metrics reflect this test prevalence. A fixed 0.5 threshold is only one operating
point; threshold choice and the relative cost of false negatives and false positives affect
operational utility. ROC-AUC summarizes ranking across thresholds and does not by itself
establish effective detection at a chosen operating point.

**Scientific qualification:** these exceptionally high benchmark discrimination metrics do
not establish adversarial robustness. The CIC-IDS2018 audit has unresolved version and
row-count discrepancies. `fwd_init_win_bytes` was previously identified as a potentially
strong capture/host-stack shortcut; it is among the 79 selected MLP features. Feature
ablation, capture-specific shortcut analysis, leakage checks and validation of partition
independence are required before interpreting the scores as generalizable detection
performance. No adversarial-evasion or explanation-stability experiment was run for this
MLP baseline.

**Local artifacts (verified, ignored by Git):**

| File | Size |
|---|---:|
| `artifacts/mlp_cic2018_models/mlp_cic2018_improved.pt` | 89,859 bytes |
| `artifacts/mlp_cic2018_models/mlp_cic2018_improved_preprocessor.joblib` | 6,034 bytes |

The checkpoint and preprocessor must not be committed. The source commit and dataset hash
association are not recorded, and the original full terminal log is not present alongside
the artifacts; independent reproduction is not established.

### 2.4 CIC-IDS2018 MLP — Exact Reproducibility / Deterministic Rerun

**Classification: CIC-IDS2018 MLP — Exact Reproducibility / Deterministic Rerun.** This
repeatability experiment used the same CIC-IDS2018 partitions, code path, seed and training
configuration as the original full baseline. It is not a new independent benchmark, a new
architecture, or a third independent trial. The original benchmark results in Section 2.3
remain the primary results and are not replaced by this rerun.

| Partition | Rows |
|---|---:|
| Train | 5,607,932 |
| Validation | 1,167,746 |
| Test | 1,210,959 |
| Total | 7,986,637 |

The rerun used 79 numerical features and no categorical features; hidden layers 128 → 64
→ 32 with ReLU, dropout 0.2 and one output logit. Training used learning rate 0.001,
batch size 4,096, maximum 50 epochs, patience 5, seed 42, four CPU threads and a 65,536
record shuffle buffer. Both executions produced identical epoch-by-epoch training and
validation BCE histories, selected epoch 34 with best validation BCE
0.0017749854158630768, and stopped after epoch 39.

The rerun's test metrics are identical to the original benchmark:

| Test metric | Raw | Isotonic calibrated |
|---|---:|---:|
| ROC-AUC | 0.9998328332671429 | 0.9996433201263473 |
| PR-AUC | 0.9998393042699056 | 0.9996211736990037 |
| Brier score | 0.0007066404796205461 | 0.0005755882593803108 |
| ECE | 0.0011599216779981903 | 0.000344220710041977 |
| TPR@1% FPR | 0.999308102256006 | 0.9993067596949815 |
| Benign FPR@0.5 | 0.00006119638941302463 (0.0061196%) | 0.00013259217706155336 (0.0132592%) |

Isotonic calibration improved Brier score and ECE, but slightly reduced ROC-AUC and PR-AUC
and increased benign FPR at threshold 0.5, consistent with the original benchmark
interpretation.

| Artifact | Original SHA-256 | Rerun SHA-256 | Result |
|---|---|---|---|
| `mlp_cic2018_improved.pt` | `B83FE5B80B2F20258C21A627A7B67B05D3FCB096618F09B2B89F2EF440425D4C` | `B83FE5B80B2F20258C21A627A7B67B05D3FCB096618F09B2B89F2EF440425D4C` | Identical |
| `mlp_cic2018_improved_preprocessor.joblib` | `889432D5C95D19F9D36FEBC7CD9C08515D65A69AD43DF8BDE6072D933F182913` | `889432D5C95D19F9D36FEBC7CD9C08515D65A69AD43DF8BDE6072D933F182913` | Identical |

Original and rerun paths are `artifacts/mlp_cic2018_models/` and
`artifacts/mlp_cic2018_rerun_20261128_models/`, respectively. The four local artifact
hashes were recomputed and match the values above. These byte-identical hashes demonstrate
identity of the saved checkpoint and preprocessor and support deterministic repeatability
under the tested setup. They do not establish cross-platform reproducibility, independent
benchmark performance, or explanation-stability findings. Only seed 42 was tested; multi-
seed variability remains unmeasured. Partition row counts were verified, but source dataset
files were not independently verified by cryptographic checksums. A Git commit identifier
and complete software-environment fingerprint have not been independently associated with
both executions.

## 3. MLP explanation smoke test

The local explanation metadata and supplied run notes describe six observations from the
CIC-IDS2017 MLP **smoke checkpoint**, not the completed full MLP baseline: three benign and
three attack. SHAP used
GradientExplainer, 100 randomly sampled training rows as background and 128 samples;
the output shape was `(6, 79)`. LIME used `LimeTabularExplainer` with 1,000 samples per
observation. Both methods returned explanations. This is a functionality check, not an
estimate of global feature importance or explanation stability.

Top mean-absolute SHAP values reported across those six observations:

| Rank | Feature | Mean absolute SHAP |
|---:|---|---:|
| 1 | `bwd_packet_length_std` | 0.014670 |
| 2 | `bwd_packet_length_mean` | 0.011797 |
| 3 | `fwd_seg_size_min` | 0.011649 |
| 4 | `bwd_rst_flags` | 0.011465 |
| 5 | `packet_length_std` | 0.010986 |
| 6 | `bwd_packet_length_max` | 0.010379 |
| 7 | `packet_length_max` | 0.009882 |
| 8 | `packet_length_variance` | 0.009467 |
| 9 | `packet_length_mean` | 0.008575 |
| 10 | `average_packet_size` | 0.008482 |

| Test index | True class | Raw attack probability |
|---:|---|---:|
| 3261 | Benign | 0.225106 |
| 432 | Benign | 0.207080 |
| 3863 | Benign | 0.264195 |
| 484 | Attack | 0.464265 |
| 3500 | Attack | 0.454472 |
| 4296 | Attack | 0.718900 |

Overlapping SHAP/LIME features reported include `bwd_packet_length_std`,
`fwd_seg_size_min` and `subflow_fwd_packets`. Six cases cannot support a claim of
method agreement or global ranking stability.

Other explainer functionality checks reported by the project used SHAP TreeExplainer on
an XGBoost model, SHAP GradientExplainer on a PyTorch model, and LIME on a synthetic
prediction function and a trained synthetic XGBoost model. These establish only that the
interfaces ran in the reported environment; they are not Evasight stability experiments.

Ignored local explanation artifacts:

- `artifacts/mlp_smoke_explanations/mlp_cic2017_smoke_shap.npz`
- `artifacts/mlp_smoke_explanations/mlp_cic2017_smoke_lime.json`
- `artifacts/mlp_smoke_explanations/mlp_cic2017_smoke_metadata.json`

## 4. Dataset and feature audit facts

- The current processed partitions contain 1,270,642/267,435/274,132 CIC-IDS2017,
  5,607,932/1,167,746/1,210,959 CSE-CIC-IDS2018 and 85,649/14,981/52,640
  UNSW-NB15 train/validation/test rows.
- `docs/audit/cic_ids2017_audit.json` reports 329,896 duplicates removed from 2,827,876
  rows (11.67%). The improved-release validation report has a different 2,099,976-row
  input population; the duplicate rate is not assigned to that version pending reconciliation.
- `docs/audit/unsw_nb15_audit.json` reports 94,928 duplicates removed from 257,673 rows
  (36.84%); this is a loader-level count, not the final processed split.
- `docs/audit/cic_ids2018_audit.json` and current processed partitions disagree on totals
  and apparent version. See `04_datasets.md` and `open_questions.md`.
- The legacy CIC controllability table has 77 columns (15/29/33 free/derived/fixed);
  the improved CIC table has 83 (15/30/38); UNSW has 42 (3/6/33).
- The CIC-IDS2017 audit reports `init_win_bytes_forward = -1` in 43.1% of benign and
  0% of attack flows; the status document reports a single-feature AUC of 0.937 and an
  approximately 40% CSE-CIC-IDS2018 gain association. These are potential dataset
  shortcut findings, not causal evidence.

## 5. Full CIC-IDS2017 MLP prediction consistency

The complete 274,132-row test partition was reconstructed and evaluated with the saved
checkpoint and matching preprocessor. The recomputed raw and calibrated metrics matched
the checkpoint metrics, including per-attack-category recall. The checkpoint and
preprocessor hashes are:

- Checkpoint SHA-256: `211825A46A924108A982220971FE2419BF42ED1E3F38B32B2F79B5CD04DB5712`
- Preprocessor SHA-256: `F38749A8142D608A1FB48346657D399E1DB2E14075F2ABDBD4A7DB0F862D9B93`

The completed 472-observation explanation cohort reproduced model probabilities with a
maximum difference of approximately `4.55e-13` in the initial experiment. The later
controlled validation reproduced probabilities exactly (maximum difference 0).

## 6. Full-model CIC-IDS2017 MLP SHAP and LIME

**Classification: exploratory full-model explanations, not completed paired
clean/adversarial stability analysis.** The 472-observation cohort was stratified by
attack category with 128 benign observations, at most 32 observations per attack category,
and seed 42. SHAP used GradientExplainer with 100 integration samples and a 128-row random
training background. LIME used LimeTabularExplainer with 1,000 perturbation samples per
observation. Neither method's magnitudes should be compared as though they share a scale.

| Rank | SHAP feature | Mean absolute SHAP |
|---:|---|---:|
| 1 | `fwd_seg_size_min` | 0.0935368866 |
| 2 | `packet_length_variance` | 0.0661609889 |
| 3 | `syn_flag_count` | 0.0546604680 |
| 4 | `down_up_ratio` | 0.0417278914 |
| 5 | `protocol` | 0.0307808645 |
| 6 | `bwd_packet_length_std` | 0.0266796580 |
| 7 | `bwd_iat_total` | 0.0265795904 |
| 8 | `fwd_iat_total` | 0.0260992542 |
| 9 | `flow_duration` | 0.0248423985 |
| 10 | `packet_length_std` | 0.0229335899 |
| 11 | `fwd_psh_flags` | 0.0224682424 |
| 12 | `dst_port` | 0.0218811284 |
| 13 | `fin_flag_count` | 0.0204569991 |
| 14 | `bwd_psh_flags` | 0.0199942830 |
| 15 | `bwd_packet_length_mean` | 0.0195856437 |
| 16 | `bwd_segment_size_avg` | 0.0184321209 |
| 17 | `bwd_packets_s` | 0.0181914406 |
| 18 | `fwd_act_data_pkts` | 0.0178337192 |
| 19 | `fwd_packet_length_max` | 0.0178230023 |
| 20 | `fwd_init_win_bytes` | 0.0177063472 |

| Rank | LIME feature | Mean absolute local weight |
|---:|---|---:|
| 1 | `bwd_packet_bulk_avg` | 0.2106370236 |
| 2 | `subflow_fwd_packets` | 0.1551130496 |
| 3 | `packet_length_variance` | 0.1257106188 |
| 4 | `fwd_seg_size_min` | 0.1179611263 |
| 5 | `bwd_bytes_bulk_avg` | 0.1158405532 |
| 6 | `bwd_psh_flags` | 0.0981379132 |
| 7 | `bwd_packet_length_std` | 0.0672085379 |
| 8 | `psh_flag_count` | 0.0597991610 |
| 9 | `fwd_bytes_bulk_avg` | 0.0561753206 |
| 10 | `fwd_bulk_rate_avg` | 0.0553519449 |
| 11 | `packet_length_std` | 0.0517866553 |
| 12 | `idle_mean` | 0.0434907574 |
| 13 | `bwd_packet_length_mean` | 0.0414613494 |
| 14 | `bwd_segment_size_avg` | 0.0387911990 |
| 15 | `fwd_packet_bulk_avg` | 0.0349049326 |
| 16 | `rst_flag_count` | 0.0341942563 |
| 17 | `fwd_init_win_bytes` | 0.0334690211 |
| 18 | `fwd_psh_flags` | 0.0326479841 |
| 19 | `fwd_packet_length_max` | 0.0323690677 |
| 20 | `active_std` | 0.0300163308 |

Initial SHAP completeness residuals were mean absolute `0.1635896415`, median absolute
`0.1278022294`, and maximum absolute `0.8280836342`. Initial LIME local fidelity was
mean R² `0.3515510161`, median R² `0.3369333618`, and minimum R² `0.1846466883`.
`4.87%` of 472 explanations reached R² at least 0.5 and none reached R² at least 0.7.
These findings describe explanation-quality limitations, not stable global causal
feature importance.

## 7. SHAP integration-sample convergence

The fixed audit cohort contained 59 observations across 16 categories and the fixed 128-row
training background. The controlled run used 500, 1,000, 2,000 and 5,000 integration
samples; the initial 100-sample values are retained for historical comparison.

| Integration samples | Mean absolute residual | Median residual |
|---:|---:|---:|
| 100 | 0.18977797 | 0.16301989 |
| 500 | 0.07910401 | 0.05938379 |
| 1,000 | 0.05483221 | 0.04091301 |
| 2,000 | 0.03769498 | 0.03114158 |
| 5,000 | 0.02286324 | 0.01989239 |

| Comparison | Spearman | Top-20 Jaccard |
|---|---:|---:|
| 500 vs 1,000 | 0.998392 | 1.00 |
| 1,000 vs 2,000 | 0.998417 | 1.00 |
| 2,000 vs 5,000 | 0.999172 | 1.00 |
| 500 vs 5,000 | 0.999026 | 1.00 |

Relative L1 attribution differences were 20.04% for 500 vs 1,000, 12.92% for 1,000 vs
2,000, and 9.32% for 2,000 vs 5,000. Rankings are therefore highly consistent while
individual attribution magnitudes continue to change.

Corrected Monte-Carlo standard-error diagnostics at 2,000 samples were mean
`0.0015464422`, median `0.0007012386`, p90 `0.0039964071`, maximum `0.0235740444`.
At 5,000 samples they were mean `0.0009685103`, median `0.0004453788`, p90
`0.0025208902`, maximum `0.0147232201`.

## 8. Corrected SHAP background sensitivity

The corrected sensitivity experiment compared nested uniform training backgrounds of 128,
256 and 512 observations on the same 59-observation cohort with 5,000 integration samples.
The earlier 256-row background sorted random indices before taking the first 128 additional
rows and is superseded. Only artifacts with the `_corrected` suffix are authoritative.

Corrected background mean predicted attack probabilities were 0.2345730513 (128),
0.2462851256 (256), and 0.2380298078 (512). Mean completeness residuals were 0.0228632372,
0.0210966527, and 0.0228621656, respectively. Feature ranking correlations and top-20
overlap were:

| Comparison | Spearman | Top-20 Jaccard |
|---|---:|---:|
| 128 vs 256 | 0.99680893 | 1.00 |
| 256 vs 512 | 0.99922050 | 1.00 |
| 128 vs 512 | 0.99792946 | 1.00 |

Attribution relative L1 differences were 8.2425521% (128 vs 256), 7.6579246% (256 vs
512), and 8.8431438% (128 vs 512). The 512-row background is the provisional configuration
selected for subsequent CIC-IDS2017 experiments. This 59-observation audit does not
comprehensively validate sensitivity across the full test population.

## 9. Historical CIC-IDS2017 MLP adversarial pilot

This section records the earlier pilot; it is not the corrected Phase 4 sensitivity result.
Its 5 threshold crossings at epsilon 1.0 and associated score reductions are historical
only. The corrected experiment is reported separately below.

The most recent completed experiment used 24 final observations selected from initially
sampled detected candidates across 12 attack categories, with two observations per
category. All 68 initially sampled candidates and all 24 final observations passed the 13
clean-flow validity rules. The pilot used isotonic-calibrated MLP probabilities, threshold
0.5, cumulative budgets, and the existing `grid_attack` search.

| Epsilon | Perturbed observations | New best observations | Evaded observations | Evasion rate |
|---:|---:|---:|---:|---:|
| 0.10 | 2 | 2 | 0 | 0.00% |
| 0.25 | 3 | 3 | 2 | 8.33% |
| 0.50 | 6 | 3 | 2 | 8.33% |
| 1.00 | 11 | 10 | 5 | 20.83% |

| Epsilon | Mean clean score | Mean adversarial score | Mean reduction |
|---:|---:|---:|---:|
| 0.10 | 0.853712 | 0.846742 | 0.006970 |
| 0.25 | 0.853712 | 0.804585 | 0.049127 |
| 0.50 | 0.853712 | 0.788100 | 0.065611 |
| 1.00 | 0.853712 | 0.699467 | 0.154244 |

Maximum realized padding was 48, 121, 217 and 426 bytes per forward data packet at
epsilon 0.1, 0.25, 0.5 and 1.0. Maximum additional forward inter-arrival delay was
32,709, 84,603, 84,603 and 258,274 microseconds, respectively.

All budgets passed all 13 validity rules, MSS, activity-timeout and flow-timeout checks;
packet counts, victim-direction features and fixed features remained unchanged. Recomputed
calibrated scores exactly matched the search scores.

This was a small exploratory pilot of 24 correctly detected attack observations across 12
categories. Its evasion percentages are not estimates of full-test evasion. The pilot does
not establish that explanation instability detects evasion. These were feature-space flow
perturbations under the stated threat model, not empirically executed network attacks.

## 10. Phase 4 corrected conservative-sensitivity v2 pilot

The original 24-observation CIC-IDS2017 MLP cohort was independently revalidated against
its checkpoint, preprocessor, safe prediction archive and clean pilot data. It contains 24
observations (two in each of 12 attack categories), with 83 canonical flow features and 79
numerical MLP inputs. The checkpoint reproduced raw and calibrated predictions with
maximum difference zero. Every clean observation passed all 13 validity rules and was
detected at the calibrated 0.5 threshold.

The corrected execution modes are `blocked`, `historical` and `conservative_sensitivity`.
Nonzero searches are blocked by default; the historical path is retained for reproducible
comparison, while conservative sensitivity requires explicit selection. The latter
preserves temporal and Category B/C features and packet counts, allows only the documented
padding-related features and `flow_bytes_s` policy, and validates feature consistency and
physical constraints. Epsilon budgets are cumulative and retain the best result found up
to each budget.

| Epsilon | Changed observations | Evaded observations | Evasion proportion in selected cohort |
|---:|---:|---:|---:|
| 0.10 | 0 | 0 | 0/24 |
| 0.25 | 2 | 0 | 0/24 |
| 0.50 | 3 | 2 | 2/24 |
| 1.00 | 11 | 4 | 4/24 |

Evasion uses isotonic-calibrated MLP probability and threshold 0.5. Mean calibrated scores
were 0.853712 clean, then 0.853712, 0.842922, 0.804585 and 0.724782 at epsilon 0.10,
0.25, 0.50 and 1.00. The maximum padding per data packet was 0, 121, 242 and 435 bytes.
No temporal feature change was made. Every condition passed the 13 validity rules,
preserved all non-allowlisted features, and reproduced stored search scores exactly.

These are sensitivity results on 24 selected observations, not primary-approved attacks,
population evasion estimates or proof of real-world evasion. Delay-only evasion was not
measured, and aggregate flow-feature changes do not establish packet-level realism.

## 11. Newly reconstructed paired-SHAP experiment

The paired explanation experiment uses the same original 24-observation cohort and the
five conditions clean, epsilon 0.10, 0.25, 0.50 and 1.00. It is a newly reconstructed and
documented computation; the historical generator was not recovered. The verified model,
cohort, feature order and 512-row background were reused. SHAP GradientExplainer (SHAP
0.51.0) explains raw MLP attack probability before isotonic calibration; calibrated
probability remains the evasion score. The background contains 512 rows selected with seed
43 and is byte-for-byte identical to the background in the historical paired-SHAP archive.
Each of 10 independent explanation seeds (42 through 51) used 100,000 integration samples.
Because epsilon 0.10 changed no inputs, its explanation values reuse the clean explanation
for each matching seed.

| Condition | Mean absolute ensemble completeness residual | Maximum absolute residual |
|---|---:|---:|
| Clean | 0.002361 | 0.005258 |
| Epsilon 0.10 | 0.002361 | 0.005258 |
| Epsilon 0.25 | 0.002321 | 0.005258 |
| Epsilon 0.50 | 0.002233 | 0.005258 |
| Epsilon 1.00 | 0.001931 | 0.005258 |

The independent audit confirmed exactly five expected output files, pickle-free NPZ loading,
no object arrays, finite numeric arrays, correct shapes and row identities, matching source
hashes, reproduced SHAP means and variance calculations, completeness residuals and
across-seed uncertainty, and reproduction of all 96 paired-metric Spearman and top-20
Jaccard records. The audit concluded: `AUDIT PASSED: paired-SHAP artifacts are internally
consistent.` Completeness and repeatability diagnostics do not show that explanations
detect evasion. Four observations crossed at epsilon 1.00. The subsequent descriptive
comparison appears in Section 12.

## 12. Phase 5 exploratory statistical analysis

Phase 5 analyzed the saved corrected paired-SHAP inputs retrospectively. It is a separate
analysis of the corrected Phase 4 pilot. Independent review accepted the supplied evidence,
including all five saved numerical contrasts. The revision 2 tables match revision 1 byte
for byte. Prospective validation remains pending.

| Epsilon | Unchanged | Changed but detected | Crossed |
|---|---:|---:|---:|
| 0.10 | 24 | 0 | 0 |
| 0.25 | 22 | 2 | 0 |
| 0.50 | 21 | 1 | 2 |
| 1.00 | 13 | 7 | 4 |

At epsilon 1.00 the four crossing flows had median MAAD 0.0192066099995689 compared
with 0.0029865734281723597 for the seven changed-but-detected flows. The
crossed-minus-detected difference was +0.01622003657139654, with Cliff's delta +1.000
(28 greater, zero smaller, zero tied comparisons among the 11 flows).
The observed MAAD ranges were 0.014599–0.022893 and 0.002469–0.011459, respectively.
All ten matched-seed and all eleven leave-one-out comparisons retained delta +1.000.
The crossing group had larger absolute and relative L1 differences and lower Spearman
similarity, with higher top-20 overlap. [Full contrasts](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/effects.csv)

All four crossing flows came from Thursday Web captures and had clean calibrated margin
0.162806. The changed-but-detected flows came from Tuesday, Wednesday, and Friday, with
different categories and margins of 0.369185–0.486256. Capture day is taken from the
uniquely matched interim record. The sidecar shares the interim source sequence, and exact
within-source timestamp alignment remains unverified. This separation prevents assigning
the observed attribution difference specifically to evasion. No formal tests or predictive
evaluation were performed. [Protocol](../docs/phase5_exploratory_protocol_v1.md)

### Supplementary figure candidates

- [Fig. S1. Counts for the 24 selected flows across budgets](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/01_group_counts.pdf).
- [Fig. S2. Individual MAAD trajectories colored by group at epsilon 1.00](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/03_maad_trajectories.pdf).
- [Fig. S3. Secondary differences and similarity metrics at epsilon 1.00](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/04_secondary_metrics.pdf).
- [Fig. S4. Observed matched-seed MAAD ranges and seed-averaged-vector MAAD points](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v2/05_matched_seed_variability.pdf). This vector revision shows 11 changed flows.
  The 13 unchanged controls had zero MAAD and zero matched-seed ranges.


## Phase 6 original-flow development results

The test partition contains 274,132 observations. The conservative ledger excludes 491,
leaving at most 273,641 before further qualification. Across the full test partition,
265,313 observations had a unique interim match and 8,819 had multiple matches.
Zero archived pairs qualified for independent evaluation.

| Diagnostic | Completed development result |
| --- | --- |
| SHAP | Median absolute completeness residual 0.0161. Six of twelve distinct runs exceeded 0.02. Median between-seed rank correlation 0.866. Worker wall time 4.43 s and peak working set 660 MiB. |
| Continuous LIME | Median held-out weighted R² 0.291 and median anchor error 0.054. Zero of twelve distinct runs passed both thresholds. |
| Discretized LIME | Median held-out weighted R² 0.147 and median anchor error 0.396. Zero of twelve distinct runs passed both thresholds. |
| Combined LIME benchmark | 5.82 s wall time, 668 MiB peak working set and 36 calls including replay. |

Six model-development originals support exploratory quality diagnostics and
resource measurements at the tested workload. See the
[quality results](../docs/phase6_explanation_quality_results.md) and
[guarded benchmark](../docs/phase6_shap_lime_benchmark.md).

## Phase 10C empirical-neighborhood LIME

Six development configurations were measured. The selected expanded
empirical candidate with stronger locality passed 10/12 development and
10/12 independent test checks. Held-out test fidelity and reproducibility
improved over the historical tabular result, but two anchor errors on one
test original exceeded 0.05. The historical results and qualification
thresholds are retained. [Per-case evidence and comparison](../docs/phase10c_lime_results.md).

## Phase 10C anchor-weighting follow-up

Increasing fitted anchor weight from a median of 0.138% to 25% reduced
the maximum development anchor error from 0.25545 to 0.01566. The
selected variant passed every independent qualification check, with
minimum held-out R² of 0.55250 and maximum anchor error of 0.02556.
The original failed qualification remains in the ledger.
[Evidence](../docs/phase10c_followup_v1_results.md).


The locally executed fresh cohort had median held-out weighted R²
0.8567417496366396, maximum anchor error 0.025564505801692117, median
attribution-rank correlation 0.9492818889970789, six exact replays, six
defined rank comparisons and zero numerical failures. Final independent
review checked arithmetic for 126 recorded calls across development,
confirmation and qualification. [Review record](../docs/phase10_acceptance.md).


## Phase 10D operational validation

Phase 10D historical failure-screening results are reported at 1%, 5% and 10% review budgets. Raw margin recovered 515, 691 and 831 benchmark disagreements respectively. The table includes comparator counts and precision and recall. [Results](../docs/phase10d_operational_validation_report.md).


## Phase 10D adaptive follow-up

The original 1% diagnostic remains 515 raw-margin, 232 calibrated-margin, and 12 fixed-random disagreements. No historical scores were reused for prospective qualification. No independent explanation benefit was estimated. [Follow-up disposition](../docs/phase10d_followup_results.md).


## Phase 10D dataset-native alternative

The dataset-native investigation measured capture and device-family support from publisher metadata. It produced no classification, calibration, explanation, review screening or evasion estimates. [Audit](../docs/phase10d_native_model_results.md).


## Phase 10D executed dataset eligibility

The bounded IoT-23 v1 audit measured 490,837 benign and 720,546 malicious labeled flows. There were zero exact repeated event tuples under the declared identity key, with substantial cross-capture overlap in candidate feature vectors. No predictive results were generated. [Measured audit](../docs/audit/phase10d_executed_iot23_v1.json).
## Phase 10D expanded eligibility addendum

The expanded full flow audit recorded 8,785,649 benign and 21,637,741
malicious rows, zero unknown or ambiguous labels and zero exact
cross-capture event overlap under the audit key. The run took
1,124.78 seconds, peaked at 266,051,584 bytes working set and produced
a 1,473,830,912-byte final index. Nine of 13 mixed captures met initial
class support. Seven candidate contexts remain, or six under the
reported host-reuse assumption. Zero independent groups were verified.
No native performance or review ranking was measured.
[Expanded results](../docs/phase10d_expanded_benchmark_results.md).

## Phase 10D evidence search update — 24 December 2026

The evidence search found no newly eligible benchmark or operational evasion cohort. Fully verified independent evaluation groups remain 0; the IoT-23 candidate upper bound remains six against the unchanged seven-group requirement. CTU-13 reuses host identities across scenarios; CTU-IDSEVAL-6 has only six captures; CICIoT2023 and TON_IoT do not publicly establish the required row-to-group keys. CIC IoT-DIAD 2024 is a promising metadata lead because it publishes device-labeled packet data and a separate flow table, but its flow-to-device/session crosswalk and per-group class support are not established; no registered download was attempted. Public DARPA E5 labels a lab engagement, LANL publishes linked host/network telemetry without the required adjudicated concealment endpoint, and other incident/IDS labels do not satisfy the operational evasion definition. No datasets were acquired and no model outcomes were opened. Details and verified source links: [Phase 10D evidence resolution](../docs/phase10d_evidence_resolution_2026-12-24.md).
