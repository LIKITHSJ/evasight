# Phase 10E prediction qualification protocol

Frozen before the run. Sharath D T chose the detectors from the instability study by
Likhith (PR #56 and #57) because their evidence is the strongest available.

## Candidates

`xgb_improved`, `xgb_cic2018_improved`, `xgb_unsw`, `xgb_unsw40_s1`, `xgb_unsw40_s2`,
`mlp_unsw_s0`, `mlp_unsw_s1` and `mlp_unsw_s2`. Files come from the Phase 10F verified
store and are bound to `results/instability/checksums.txt`. The XGBoost files with the
same names in `artifacts/` are different models. They are not candidates and stay locked.

## Known before freezing

- Phase 10F already matched the archived attack scores of all eight within 1e-5, and
  the false-positive rate and recall at 0.5 exactly.
- Test results of every seed have been seen. All test partitions have been used before.
- This run uses the application environment (scipy 1.17.1, xgboost 3.2.0), not the
  producer's (1.18.1, 3.4.1). Agreement within 1e-6 has not been checked.

## Gates

Every gate must pass. A failure is recorded and the detector stays locked. No tolerance,
model or data change is allowed after the run.

1. **Files.** Model, calibrator or preprocessor, three splits and score file match SHA-256.
2. **Schema.** Ordered feature names agree between model and calibrator, are unique, number
   79 (CIC) or 40 (UNSW), and exist in every split. XGBoost objective is `binary:logistic`.
3. **Row binding.** The score file has one row per test attack. Features the study does not
   modify are equal row by row.
4. **Score parity.** Calibrated scores for every test attack differ from `score_orig` by at
   most 1e-6, with identical decisions at 0.5.
5. **Aggregate parity.** False-positive rate and recall at 0.5 equal the archived values.
6. **Feature order.** Shuffled input columns give identical scores. A missing column fails.
7. **Output.** Scores are finite, within 0 to 1, and identical when repeated.
8. **Calibration.** The calibrator is nondecreasing. Isotonic regression refitted on the
   validation split reproduces its scores on validation rows within 1e-6.

## Choosing one UNSW detector per family

Among seeds that pass, take the lowest validation log loss stored in the model file: XGBoost
`best_score`, MLP `best_validation_bce`. Test results are not used. The other seeds remain
research records.

## Limits

Row-level parity covers attacks only. Benign rows are covered by the aggregate rate, because
no archived benign scores exist. A pass shows that a detector reproduces its original
results. It does not show performance on new traffic, qualify SHAP or LIME, or validate
evasion detection. Nothing is unlocked in the application by this run.
