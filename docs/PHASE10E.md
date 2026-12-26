# Phase 10E: remaining model qualification

**Status, 26 December 2026:** accepted by Sharath with the limits below. Independent review by
Likhith is still open.

## Outcome

| Dataset | Model | Prediction | SHAP | LIME |
|---|---|---|---|---|
| CIC-IDS2017 | Full MLP (Phases 8, 10B, 10C) | Qualified | Qualified | Qualified |
| CIC-IDS2017 | XGBoost, instability study | Qualified | Qualified | Locked, not tested |
| CSE-CIC-IDS2018 | XGBoost, instability study | Qualified | Qualified | Locked, not tested |
| UNSW-NB15 | XGBoost seed 0, instability study | Qualified, with a false-alarm warning | Qualified, with a caution | Locked, not tested |

These models are also decided, and stay locked:

- **UNSW-NB15 MLP, all three study seeds, and UNSW-NB15 XGBoost seed 2.** They reproduce their
  original scores but failed the frozen calibration-refit gate, probably through rounding between
  computers. The gate was not loosened.
- **UNSW-NB15 XGBoost seed 1.** It passed prediction, but seed 0 has the lower validation loss, and
  one model per family was planned.
- **CIC-IDS2018 MLP, the older UNSW-NB15 MLP and the three unverified XGBoost files.** No row-level
  scores exist to test them against.

## Roadmap requirements

| Requirement | Status | Evidence |
|---|---|---|
| Schema, preprocessing, score and threshold parity, class order, calibration | Met for the released models | [Prediction results](phase10e_prediction_results.md) |
| Missing or changed files lock the model | Met | `application/tests/test_phase10e_models.py` |
| Rules frozen before the results | Met | Commits `1de0c7e` and `884acd3` |
| Separate numerical, fidelity, replay, coverage and resource checks for explanations | Met for SHAP | [SHAP results](phase10e_shap_results.md) |
| Capture-held-out performance only with verified independent data | None reported, because no such data exists | Phase 10D stays open |
| Existing model and browser regression | Met | 349 Python, 3 frontend unit and 15 Edge tests passed |
| Independent review | **Open** | Likhith to review |

## Limits to keep in view

- All test partitions were used in earlier work. The results show that models reproduce their
  original behaviour, not how they perform on new traffic.
- Archived row-level scores cover attack rows only. Benign rows were checked through the archived
  false-positive rate.
- The UNSW-NB15 model wrongly flags 21.5% of benign test traffic at 0.5. Its SHAP fidelity passed
  narrowly: 211 of 232 rows, with 209 needed.
- SHAP for the XGBoost models explains log-odds and cannot be compared in size with the MLP's.
- Everything ran on one Windows computer. This is not a portability test.
- No claim is made about detecting evasion in operation.

## Corrections made

- The CIC-IDS2018 MLP was listed twice. Both copies are byte-identical, so it is listed once, and
  `phase8_model_qualification.md` carries a dated correction beside its original text.
- The LIME result line showed "?" in place of "·" and "²". Only the display was affected.

## For the reviewer

1. Check that the frozen rules in the [prediction](phase10e_prediction_protocol.md) and
   [SHAP](phase10e_shap_protocol.md) protocols are sound, especially the calibration gate that four models failed.
2. If the raw validation scores of those four models are available, compare them with the stored
   calibrators. That would settle the rounding question.
3. Rerun both scripts. They need the recovered study files from Phase 10F:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -B scripts/qualify_phase10e_predictions.py <study files> predictions.json
python -B scripts/build_phase10e_release.py <study files>
python -B scripts/qualify_phase10e_shap.py test shap.json
```

   On the original setup, `predictions.json` and `shap.json` match the files in `docs/audit` exactly.
