# Phase 10D dataset-native protocol proposal

## Scope and intake

The candidate task is binary intrusion classification on original IoT
flow records. A second experiment asks which frozen predictions should
be reviewed by a human. An operational evasion study requires separate
incident adjudication and is outside these two endpoints.

IoT-23 v2 is the preferred intake lead because the provider documents
per-capture expert-labeled Zeek connection logs. Use a provider-approved,
versioned flow-only export. Bind its permission, capture-file hashes,
extractor and labeling versions, labels and ordered feature contract.
Obtain a physical device/session map and independently checked
class-by-group and ambiguous-label counts, including benign examples
from comparable devices and settings. Keep capture fragments from the
same acquisition together. Require a prior-use audit against previous
Evasight data and against externally supplied baseline artifacts.

A custodian must allocate disjoint development, validation and final
components using verified session, incident, device, capture overlap
and duplicated-event lineage. Distinguish duplicates of an event from
independent events with identical numerical features. Document overlap
audits for both. Inspect development and validation only to determine
whether there is enough class and error support across independent
groups, and to set minimum worthwhile gains and precision, recall and
false-alert bounds for the intended review budget. Freeze the criteria
and exact membership before any evaluation results. A manifest that
only separates filenames cannot authorize training or evaluation.

## Native model and numerical checks

Start with logistic regression on a fixed, ordered allowlist of
connection-end summaries with verified availability. Consider duration,
directional byte and packet counts, and protocol after confirming the
export's semantics. Exclude row identifiers, addresses, wall-clock time,
capture and device identifiers, label fields and any field used to
derive labels unless independently justified for the intended use.
Reject malformed records and unknown schema versions. Lock units,
missing-value handling and categorical encodings on development data.
Fit all preprocessing, vocabulary and model coefficients on development
groups only. Select ridge regularization using grouped cross-validation
with log loss, resolving ties toward stronger regularization.

Use grouped out-of-fold development scores to fit a sigmoid calibrator.
Keep raw scores for explanation and use validation groups to compare
calibrated versus raw probability via Brier score, log loss and
reliability bins. Freeze the calibration and operating threshold
using validation data only. For independent replay, bind source,
artifacts and software versions by SHA-256. Compare reference and worker
probabilities to absolute tolerance 1e-6 with identical decisions at
the locked cutoff, including missingness and threshold-boundary cases.
Separate numerical parity from statistical discrimination and
calibration. Report per-capture results and uncertainty after unsealing.

## Separate explanation and review gates

Qualify SHAP on the new model's raw positive-class probability using
a training-only reference, frozen feature groups, a deterministic
permutation schedule and independently checked completeness. Require
absolute residual at most 0.02. For empirical LIME, fit from unmodified
original training observations, deduplicate, keep fitting and scored
holdout rows disjoint, and report the native weighted surrogate objective.
Treat any anchor weight as an explicit fit objective. Require held-out
weighted R-squared at least 0.50 and absolute anchor error at most 0.05.
Anchor accuracy is in-sample. Held-out fidelity measures approximation
on the defined empirical neighborhood. For both methods retain the
existing 12 distinct checks, six exact-schedule replays with tolerance
1e-7, six defined rank comparisons, median rank Spearman at least 0.80
and zero numerical failures. Select references and hyperparameters
on development, then qualify on independent capture groups reserved
for explanation qualification. Reserve another group-disjoint cohort
for final review ranking.

Use the existing prospective Phase 10D review framework with frozen
score-only comparators, a permitted-feature comparator, and predictors
using qualified SHAP, qualified LIME, or both. Compute training review
targets from out-of-group base predictions so the review model cannot
learn from detector resubstitution errors. Compare at identical budgets,
count abstentions and fallback, and compare incremental recall via
paired group resampling. Use validation to lock one explanation
challenger against the strongest non-explanation comparator. Do not
start the final review evaluation until useful-gain and support gates
have numerical values signed off from eligible development data.

No dataset-native release, fold assignments or final thresholds exist
yet. All work is offline. Preserve the qualified CIC-IDS2017 application.
