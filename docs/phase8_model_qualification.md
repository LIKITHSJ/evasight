# Phase 8 model qualification

| Bundle | State | Evidence and remaining gate |
| --- | --- | --- |
| CIC-IDS2017 Improved full MLP | Qualified for bounded original-flow prediction | Checkpoint, preprocessor, splits and score archive match the fixed digests. All 32 selected originals passed exact raw and calibrated parity and threshold agreement. |
| CIC-IDS2018 Improved original and rerun MLPs | Partially qualified | Distinct checkpoint/preprocessor digests, numeric 79-input schemas and previously inspected isotonic preprocessors. Historical score and split lineage still require binding for each checkpoint. **Corrected 26 December 2026: the digests are not distinct, see below.** |
| UNSW-NB15 MLP | Partially qualified | Ordered 42 inputs, 39 scaled numeric coordinates and categorical embeddings for protocol, service and state. Vocabulary/unknown-category and score parity require separate qualification. |
| CIC-IDS2017, CIC-IDS2018 and UNSW-NB15 XGBoost | Missing evidence for execution | All three checkpoint hashes matched their catalog values and named schemas were inventoried. Calibration bundle digests were recorded. No qualified row-level score and calibrator cross-check was performed. |

**Correction, 26 December 2026.** The original and rerun folders of the CIC-IDS2018 MLP hold
byte-identical files: checkpoint SHA-256 `b83fe5b8…25d4c` and preprocessor `889432d5…82913`. They are
one model, so the application now lists it once and the audit below covers six distinct models. Whether
the second folder came from a new training run or a copy is not established. The model stays locked.

The seven-model audit checked recorded checkpoint digests, named or selected input order, input count and available processed test schema types. It recorded each digest and inspectable architecture or objective in the review package. The Phase 6 dataset audit records the numerical and categorical preprocessors that were previously inspected. Phase 8 did not deserialize the six out-of-scope serialized calibration/preprocessing objects.

The enabled model is the frozen full MLP with its 79 ordered numeric features, float32 StandardScaler output, sigmoid raw output and saved isotonic calibrated output. Nonfinite or missing inputs fail closed. Calibrated class uses an inclusive threshold of 0.50. Both raw and calibrated maximum and median absolute prediction discrepancies were **0.0** under the predeclared 1e-6 tolerance. Threshold agreement against the same saved score semantics was **32/32** for each score. Labels and category arrays aligned exactly on those rows. These are software parity checks. The data labels are shown separately from inferred classes.

The release registry binds the eligible IDs, input digests, fit and qualification IDs and package versions. The API accepts only positions in this pool and refuses to score an uploaded feature vector. The 491 conservative exclusions were applied. Historical score exposure and incomplete earlier case-level provenance still limit scientific interpretation.
