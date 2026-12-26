# Phase 10D adaptive remediation findings

The original Phase 10D archive and diagnostic remain the historical
record. At 1%, it found 515 raw-margin, 232 calibrated-margin and 12
random disagreements. No result from that cache has entered the new
prospective evaluation.

## Additional routes

- HIKARI-2021 provides a distinct capture source with documented
  original-flow exports and scenario-derived labels. Its authors used
  Zeek and published features inspired by CICIDS2017. The extractor
  identity differs from the existing model's feature lineage. Similar
  feature counts and names cannot verify units, direction, packet
  handling or scaling. Capture membership for the exact evaluation
  table and independently audited intrusion labels still require review.
  A dataset-native model would need independent calibration and separate
  explanation qualification. The deposited intrusion labels do not
  establish evasion. [Dataset deposit](https://zenodo.org/records/6463389) /
  [Method and feature dictionary](https://www.mdpi.com/2076-3417/11/17/7868).
- CESNET-TLS-Year22 supplies longitudinal real traffic and time-aware
  partitions. Its published labels represent web services. This is
  relevant to testing temporal split methodology, but supplies neither
  an intrusion label for disagreement nor evasion adjudication.
  [Dataset paper](https://www.nature.com/articles/s41597-024-03927-4).
- Reprocessed CIC-IDS2017 records can improve feature extraction or
  label auditing, while inheriting the capture identity of the approved
  model's source data. They cannot become an external cohort by
  reprocessing. Earlier approved numerical results remain untouched.
  [Original source](https://www.unb.ca/cic/datasets/ids-2017.html).
- CSE-CIC-IDS2018 capture re-linkage remains the closest local
  alternative for a dataset-native study. Its flows need row-to-capture
  proof, its scenario labels need independent quality verification, and
  the correct local checkpoint and preprocessor must be bound before new
  screening. The registered SHAP and LIME qualifications apply to
  the existing CIC-IDS2017 detector. [Release archive description](https://registry.opendata.aws/cse-cic-ids2018/) /
  [Local model and schema audit](phase6_alternative_dataset_audit.md).

These checks used public documentation and local provenance records.
No candidate data was downloaded or redistributed. A credible
classification-review cohort would require independently established
intrusion labels and capture provenance. The separate evasion cohort
additionally requires independent event adjudication with suitable
controls.

## Work completed before data receipt

A label-free manifest validator checks capture, incident, session and
duplicate-group boundaries, requires prior-use exclusions and evidence
binding fields, and rejects unexpected outcome fields. Tests exercise
these on synthetic identifiers. A consistent manifest does not attest
that labels, permissions, grouping or lineage are genuine. A human
review and signed cohort freeze remain necessary.

The prospective protocol defines score, feature and explanation
comparators, a budget-matched primary endpoint, paired capture
uncertainty and abstention treatment. At the frozen 0.5 decision cutoff,
entropy is rank-equivalent to margin for a common probability stream
and tie rule. This prevents it from being counted as separate evidence.
Named evidence hashes and final thresholds remain contingent on
development support and a signed cohort-specific freeze. No candidate
ranker was trained, no independent performance or computational cost
was estimated, and no application readiness state was changed.

The custodian request is ready for review. It has not been sent.
[Prospective protocol](phase10d_followup_protocol.md) /
[Custodian request](phase10d_followup_custodian_request.md).
