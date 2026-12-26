# Phase 10E prediction qualification results

Run on 26 December 2026 under the [protocol](phase10e_prediction_protocol.md) frozen in
commit `1de0c7e`. Full values are in [phase10e_predictions.json](audit/phase10e_predictions.json).
A repeat run gave an identical file. Nothing was unlocked in the application.

| Detector | Largest score difference | False-positive rate at 0.5 | Recall at 0.5 | Calibration refit difference | Result |
|---|---:|---:|---:|---:|---|
| `xgb_improved` (CIC-IDS2017) | 6.0e-8 | 0.002% | 99.63% | 0 | Pass |
| `xgb_cic2018_improved` | 6.0e-8 | 0.008% | 99.98% | 0 | Pass |
| `xgb_unsw` | 1.2e-7 | 21.45% | 95.03% | 0 | Pass |
| `xgb_unsw40_s1` | 1.2e-7 | 23.36% | 95.92% | 0 | Pass |
| `xgb_unsw40_s2` | 6.0e-8 | 22.12% | 95.26% | 3.2e-6 | **Fail, gate 8** |
| `mlp_unsw_s0` | 6.0e-8 | 29.48% | 96.50% | 1.4e-4 | **Fail, gate 8** |
| `mlp_unsw_s1` | 1.2e-7 | 31.36% | 96.77% | 1.1e-4 | **Fail, gate 8** |
| `mlp_unsw_s2` | 6.0e-8 | 28.36% | 95.87% | 2.4e-3 | **Fail, gate 8** |

All eight pass gates 1 to 7: they reproduce every archived attack score within 1e-6, change
no decision at 0.5, and match the archived rates exactly.

## The calibration failures

Gate 8 refits the calibration curve from validation data and compares it with the saved curve.
A diagnosis after the run found, for all four failures:

- the refitted curve has the same number of points and identical heights;
- point positions differ by at most 1.2e-7, the size of 32-bit rounding;
- 1 to 22 of 14,981 validation rows differ by more than 1e-6, all without a changed decision
  at 0.5. The curve is steep there, so a tiny shift in position becomes a larger one in score.

This points to rounding differences between computers, not to a wrong or damaged calibrator.
The producer's raw validation scores are not archived, so it is not proven. The gate was
stricter than this rounding allows, but it was frozen first. The four results stay failures
and the tolerance is unchanged.

## Outcome

- Prediction-qualified: `xgb_improved`, `xgb_cic2018_improved` and, for UNSW-NB15, `xgb_unsw`.
  Among the UNSW XGBoost seeds that passed, `xgb_unsw` has the lowest validation loss.
  `xgb_unsw40_s2` has a lower loss but failed.
- No UNSW-NB15 MLP qualified. That family stays locked.
- `xgb_unsw` flags about one in five benign flows at 0.5. This must be shown wherever it is offered.
- SHAP and LIME are not qualified for any of these detectors.

## Use in the application

Added on 26 December 2026 with Sharath's approval, at first for predictions only. The three detectors
appear as "XGBoost (instability study)", each with 32 registered test records, 16 benign and
16 attack.

- `scripts/build_phase10e_release.py` copies the checksum-verified files into
  `artifacts/phase10e_models` and writes `application/phase10e_release.json`. The different files
  with the same names in `artifacts/` are untouched and stay locked.
- Before each prediction the worker checks the model, calibrator and test split against their
  SHA-256 and this evidence. The score must also match its registered value within 1e-6.
- Registered attack scores equal the archived study scores within 1e-6. No archived scores exist
  for benign records, so those were recorded from this qualified setup.
- The UNSW-NB15 detector shows its false-alarm warning before and after a prediction, and in the
  exported report.
- LIME requests for these detectors are refused. SHAP was added later, see the
  [SHAP results](phase10e_shap_results.md).

Checks: 342 Python tests, 3 frontend unit tests and 15 Edge tests passed.
