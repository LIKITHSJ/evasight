# Phase 10D prospective prediction review protocol

This protocol specifies the design before any new evaluation outcomes.
A cohort-specific signed freeze is still required. No cohort has cleared
the intake gate. The operational evasion endpoint has a separate intake
and must remain disabled until its own qualification.

## Target and isolation

The unit is an original flow at the frozen detector's inference boundary.
The outcome is disagreement between its frozen decision and an
independently established intrusion label. Adjudicators must be blind
to the detector, explanation and competing rankings. Indeterminate
labels are excluded before unsealing scores and their count is reported.
Score, explanation and feature inputs must be available at review time.
Capture, incident and session keys are grouping variables only.

Allocate whole captures and keep linked incidents, sessions and duplicate
components within one partition. The custodian supplies globally stable
keys across datasets and prior use. Match training, calibration,
explanation references, prior development and entire previously exposed
test groups before allocation. Treat ambiguous capture identity,
unverifiable deduplication or undocumented feature conversion as
ineligible. The metadata validator rejects structural leakage and
missing evidence digests, while custodians and reviewers must verify the
underlying records, signatures and canonical identity. Keep final
membership and labels with the custodian until freeze.

## Comparison framework

Use the same flow universe and review budget for all methods.
Retain the frozen base detector and calibrated decision threshold.
Use the following review rankings on independent original flows.

| Method | Inputs |
| --- | --- |
| A | Absolute distance of the raw probability from the frozen cutoff |
| B | Absolute distance of the calibrated probability from the frozen cutoff |
| C | Predictive entropy from the frozen probability interface |
| D | Regularized logistic disagreement model on permitted original-flow features |
| E | Regularized logistic disagreement model on qualified SHAP attribution summaries |
| F | Regularized logistic disagreement model on qualified empirical LIME attribution summaries |
| G | Regularized logistic disagreement model on score and qualified SHAP/LIME summaries |

Binary entropy is a monotone transform of absolute distance from 0.5
when computed from the same probabilities. At a 0.5 cutoff it supplies
an equivalence check under a common tie rule rather than a distinct
information source. Never use reference labels or a clean counterpart
as inference inputs. Draw all tuning data from development captures.
Lock candidate feature summaries, admissibility rules, logistic
regularization grid, deterministic tie seed, fitted coefficients,
code, class support, signed provenance and cohort manifests before
opening the final labels. Use validation captures to choose the
strongest non-explanation baseline and one explanation challenger
using recall at the primary budget, breaking ties by average precision
and then by lower compute cost. Record the exact selection and freeze
before using the final cohort.

## Measurement and promotion

The primary budget is 1% of eligible flows, rounded up, with 5% and
10% secondary. Use a common seeded tie ordering fixed before unsealing
outcomes. Record precision, recall, false-positive rate and average
precision, with explicit denominators and undefined rates when
support is absent. Count failures as explanation abstentions. The
explanation-based full-cohort ranking uses the frozen strongest baseline
for abstained records and a common percentile scale fitted on development
data. Freeze that calibration rule before the final run. Report fallback
and coverage by capture, full-cohort results, and a paired common-coverage
sensitivity analysis. Measure wall time, peak working set and per-flow
explainer time within the existing guarded execution limits.

Use paired whole-capture resampling with 10,000 bootstrap draws and
PCG64 seed 100307. Preserve grouping across linked captures. Report
per-capture effects and the two-sided 95% interval for incremental recall
at the primary budget. Use the single locked comparison for promotion.
The interval lower bound must exceed a positive, operationally useful
gain set from review costs and development evidence. Lock coverage,
latency, minimum class counts and capture support via grouped development
power analysis. These cohort-specific numeric gates remain unset.
No final cohort may be opened without them. Historical cache results
remain descriptive and cannot enter development or final measurement
for this protocol.
