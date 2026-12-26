# Phase 10E SHAP qualification results

Run on 26 December 2026 under the [protocol](phase10e_shap_protocol.md) frozen in commit
`3023f0f`. Full values are in
[phase10e_shap_qualification.json](audit/phase10e_shap_qualification.json). A repeat run gave an
identical file. Nothing was unlocked in the application by this run.

All three detectors passed all five gates on 232 test rows each.

| Gate | Limit | CIC-IDS2017 | CIC-IDS2018 | UNSW-NB15 |
|---|---:|---:|---:|---:|
| Completeness, largest log-odds difference | 1e-4 | 1.4e-5 | 1.3e-5 | 9.8e-6 |
| Separate calculation, largest difference | 1e-4 | 3.9e-6 | 4.2e-6 | 2.5e-6 |
| Separate calculation, largest relative L1 | 1e-4 | 2.8e-7 | 3.4e-7 | 4.8e-7 |
| Replay, largest difference | 1e-6 | 0 | 0 | 0 |
| Fidelity, share of rows | at least 90% | 99.1% | 100% | **90.9%** |

Coverage also passed: every value was finite and no row was all zero.

## Reading the results

- The calculation is correct and repeatable for all three.
- The UNSW-NB15 detector passed fidelity narrowly, with 211 of 232 rows against a minimum of 209.
  In 21 rows, replacing the 10 highest-ranked features moved the output no more than replacing
  10 random ones. Its explanations need a caution beside the false-alarm warning.
- Values explain log-odds, not the calibrated probability, and cannot be compared in size with the
  MLP's SHAP values.
- A correct explanation does not make a correct decision. The UNSW-NB15 detector still flags about
  one in five benign flows.
- LIME was not tested for these detectors and stays locked.

## Use in the application

SHAP was turned on for the three detectors on 26 December 2026 with Sharath's approval.

- The application checks this evidence by SHA-256 before each explanation. If it is missing or
  changed, SHAP locks and predictions keep working.
- Each result is checked for completeness (1e-4) and labelled if it fails.
- The page states that weights are in log-odds and must not be compared in size with the MLP's.
  The UNSW-NB15 detector also shows a caution about its ranking.
- Resource gate: one explanation per detector in the guarded worker took 1.3 to 1.4 seconds and
  at most 763 MiB, against limits of 30 seconds and 2 GiB.
- On all 96 registered originals the application's values equal the qualified calculation within
  1e-6 and the separate calculation within 1e-4.

Checks: 348 Python tests, 3 frontend unit tests and 15 Edge tests passed. LIME stays locked.
