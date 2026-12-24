# Phase 10D operational validation protocol

## Primary endpoint and eligibility gate

The endpoint is a confirmed evasion event, defined by independent
adjudication of evidence of deliberate concealment from intrusion
monitoring. Record unresolved cases as indeterminate. Use verified
non-evasion controls sampled from the same intended review population.
Evaluate inference-time information from the original observation only.
Keep ordinary intrusion classification, classification failure triage and
retrospective paired explanation analysis as separate endpoints.

Require a custodian's research and export permission, an adjudication
record and rubric independent of the evaluated model, and stable capture
and incident linkage. Keep connected components of incidents, sessions,
duplicates and near duplicates in one partition. Exclude all prior-use
components. Hold out entire captures. The test custodian must seal labels
and membership until the development-only design and rules are locked.
Do not assign partitions or define a detector promotion threshold until
capture and class support, expected review capacity, and the minimum
useful effect can be estimated from eligible development evidence.

A cohort-specific amendment must freeze development, validation and final
manifests, minimum positive and negative counts per capture, capture
count and power targets, review budget and acceptance limits. Use
development-only grouped resampling for power and threshold selection.
Use paired capture-level bootstrap intervals on the final held-out
cohort for differences from the strongest locked non-explanation
comparator. Repeat seeds do not add independent sample units. The
primary comparison is recall at the locked alert budget with a paired
95% interval for incremental recall, alongside precision, PR-AUC,
calibration, per-capture results and abstention. Require the lower bound
to clear a prespecified minimum practically useful improvement. Freeze
that improvement and class support before unsealing any test outcomes.
Compare raw score, calibrated score or uncertainty, and permitted-feature
screeners before testing SHAP, LIME and combined alternatives. Score the
same observations and count explanation failures as abstentions.

Retain the existing qualified explainer implementations and their
per-result gates. Use one worker and the existing two-core, 30-second and
2 GiB per-request limits. Hash the protocol, dataset and preprocessing
provenance, code, prior-use ledger and cohort manifests. Primary
evaluation is closed until a qualifying cohort and its amendment exist.

## Fixed historical failure-screening diagnostic

This secondary analysis uses previously exposed CIC-IDS2017 test
predictions only. It is descriptive, with no final holdout and no
acceptance or deployment claim. Confirm the safe prediction cache
against the checksum-bound test labels and use the inclusive calibrated
0.50 classifier cutoff. The endpoint is disagreement with the published
binary benchmark label, not an adjudicated incident.

Measure shared budgets of 1%, 5% and 10%, rounded up. Compare rankings
by absolute raw score distance to 0.50, absolute calibrated score
distance to 0.50, and a fixed random ordering. Break all score ties with
the same NumPy PCG64 permutation (seed 100306). Report found errors,
precision, recall, and breakdown by error direction in aggregate only.
Report the maximum tied group at the selection boundary. No feature
inputs, explanations, model training, individual scores or row
identifiers are part of this diagnostic output. Do not derive
row-independent uncertainty intervals from the historical test cache.
