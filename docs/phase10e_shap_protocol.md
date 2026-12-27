# Phase 10E SHAP qualification protocol

Frozen before any test-partition run. It covers the three prediction-qualified detectors in
`application/phase10e_release.json`.

## Method

Exact path-dependent TreeSHAP, computed by XGBoost (`pred_contribs`) with the trees up to the best
iteration, as in the instability study. Values explain the log-odds before calibration. They add
up to that output from a base value set by the training data the trees saw. They do not explain
the calibrated probability shown as the decision score.

This differs from the MLP, whose permutation SHAP explains the raw probability against 32
training rows. SHAP values of the two must not be compared in size.

The method has no sampling, so the seed-stability gate of Phase 10B does not apply. The separate
calculation in gate 3 takes its place.

## Data

The 32 registered originals and 200 further test rows, 100 per class, drawn with seed 101301.
Replacement rows for gate 5 are 64 validation rows.

## Gates

All must pass for a detector. A failure is recorded, and no limit, row or method changes after the run.

1. **Coverage.** Every row gives one finite value per feature, and no row is all zero.
2. **Completeness.** Values plus base differ from the log-odds output by at most 1e-4, and the
   probability they imply differs from the raw probability by at most 1e-4.
3. **Separate calculation.** Values computed from the Shapley definition, read directly from the
   model file without XGBoost, differ by at most 1e-4 for every value and by at most 1e-4 in
   relative L1 distance for every row. The `shap` package is not used, because it calls XGBoost
   for this method.
4. **Replay.** Rows computed one at a time, and by a freshly loaded model with reversed input
   columns, differ by at most 1e-6.
5. **Fidelity.** Replacing the 10 highest-ranked features with validation values moves the log-odds
   more than replacing 10 random features (mean of 20 draws) in at least 90% of rows.

Time and memory (30 seconds, 2 GiB) are checked in the guarded worker if a method is added to the
application. That is a separate gate.

## Known before freezing

- A rehearsal on 200 validation rows per detector passed. Results are in
  [phase10e_shap_validation.json](audit/phase10e_shap_validation.json). The limits in gates 2 and 3
  were then tightened from 1e-3 to 1e-4. No limit was loosened.
- Fidelity in the rehearsal was 99.5%, 100% and 93.5%, so the UNSW-NB15 margin is small.
- All test partitions were used in earlier work. This is a check of the calculation, not of new traffic.

## Limits

A pass shows that the values are calculated correctly and reflect the model. It does not show that
the model's reasons are right, that a feature causes attacks, or that the values are stable when
traffic changes. The instability study found that they move under small changes. Nothing is unlocked
by this run.
