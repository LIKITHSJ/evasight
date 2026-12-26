# Phase 10D dataset qualification and measured results

## Disposition

The primary operational evaluation is blocked at cohort eligibility.
There is no eligible final cohort, frozen operating threshold,
independent estimate, confidence interval or detector promotion.
The guarded application continues to expose the existing qualified SHAP
and LIME explainers.

| Route | Evidence, limits and disposition |
| --- | --- |
| A. CIC-IDS2017 Improved | The provider documents five scheduled source days with flow labels derived from identifiers, timestamps and attacks. The local frozen model has 79 numeric inputs. The Phase 6 audit found 265,313 unique interim matches and 8,819 ambiguous matches. Exact session identity remains unverified, and every malicious category is tied to one source day. The test prediction cache was previously exposed. Neither usage of the local benchmark nor an unused row establishes an independently adjudicated evasion label. [UNB](https://www.unb.ca/cic/datasets/ids-2017.html) / [Local capture audit](phase6b_cohort_qualification.md) |
| A. CSE-CIC-IDS2018 Improved | The provider describes captured attack scenarios, host logs and CICFlowMeter fields. The public data registry lists a usage license. The local processed data lacks independently verified row-to-capture lineage. Matching numeric dimensions across checkpoint families do not establish compatible preprocessing lineage or explainability parity. Benchmark scenario labels lack the primary target. [AWS registry](https://registry.opendata.aws/cse-cic-ids2018/) / [Local audit](phase6_alternative_dataset_audit.md) |
| A. UNSW-NB15 | The provider documents cyber-range captures, nine attack categories and separate ground-truth event tables. The existing split respects the official boundary, while independent session membership is unresolved. The local MLP uses a different numeric and categorical interface. Published attack labels do not establish evasion. This review used local metadata and redistributes no files. [UNSW](https://research.unsw.edu.au/projects/unsw-nb15-dataset) |
| B. Existing paired security research records | Prior checksum-based qualification found zero eligible independent archived pairs. The earlier paired scores themselves determine threshold crossing. That retrospective endpoint cannot establish a single-flow evasion target. No independent adjudication was recovered. [Phase 5 protocol](phase5_exploratory_protocol_v2.md) / [Phase 6 cohort audit](phase6b_cohort_qualification.md) |
| C. CTU-13 | Publication and dataset records describe 13 manually annotated scenarios with botnet, normal and background labels. Full background captures are withheld for privacy, and the public flow exports use Argus. Independent scenario membership is useful for botnet validation, but the published labels and schema cannot support the proposed endpoint and model as supplied. No files were downloaded or redistributed. [Provider](https://www.stratosphereips.org/datasets-ctu13/) |
| C. LITNET-2020 | The authors offer the benchmark for research and describe annotated academic-network flows with attack types and severity. Time coverage does not supply independently adjudicated evasion labels, incident-linked dependence groups or the existing model's ordered features. No files were downloaded or redistributed. [Dataset paper](https://www.mdpi.com/2079-9292/9/5/800) |
| D. Cross-dataset evaluation | The local metadata confirms 85/85/44 columns for CIC-IDS2017, CSE-CIC-IDS2018 and UNSW-NB15 respectively. The Phase 6 audit identifies distinct model and preprocessing dependencies. A shared feature engineering research benchmark is documented publicly, but it changes the feature and model contract and still uses intrusion labels. A cross-dataset evasion comparison requires verified semantic and preprocessing parity as well as common independent endpoint labels. [Harmonized benchmark](https://staff.itee.uq.edu.au/marius/NIDS_datasets/) |
| E. Collaboration data | No authorized collaboration cohort or independent adjudication file was identified in the supplied workspace. No access or redistribution permission can be inferred. Use the acquisition specification below. |

The [machine-readable audit](audit/phase10d_operational_audit.json)
records all nine current split layouts and row counts. None of the nine
schemas contains an explicit capture ID or evasion label field. This
schema observation supplements the provenance review. The cumulative
test-position ledger has 669 known exclusions from the frozen lineage.
Historical score exposure is broader than these individually identifiable
positions. No proposed final cohort was derived by subtracting this list.

## Historical benchmark failure screening

At the fixed calibrated 0.50 decision threshold, the historical cache
contains 878 benchmark disagreements across 274,132 examples, including
796 false negatives and 82 false positives. The input check matched
both the label and category arrays to the bound test partition. Rates
below use a common budget per row.

| Review budget | Random found | Raw margin found | Calibrated margin found | Raw margin precision | Raw margin recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1% | 12 | 515 | 232 | 18.78% | 58.66% |
| 5% | 44 | 691 | 463 | 5.04% | 78.70% |
| 10% | 94 | 831 | 476 | 3.03% | 94.65% |

Raw margin recovered 283 more historical label disagreements than
calibrated margin at the 1% budget. The calibrated cutoff fell in a
2,963-row tie group, compared with one row for raw margin. This is
evidence of ranking resolution and observed performance on this cache.
The comparison does not isolate the effect of ties from other effects
of calibration. It supports retaining raw margin as a strong candidate
comparator for a future failure-screening study. No reproduction of
attacks, row-level rankings, or tuning on a new test cohort was done.
No capture-aware intervals are available for this descriptive run.
Feature and explanation models were not fitted because there was no
eligible cohort for either independent endpoint.

## Acquisition and release decision

Request an existing, access-controlled incident collection from a
defensive monitoring custodian, with a signed research-use and
aggregate-reporting authorization. Request pseudonymous stable event,
flow, session and capture keys, timestamps with documented resolution,
feature extractor build and schema, and original inference-time
features. Keep adjudication evidence in the custodian enclave.

Require two blinded adjudicators to assign confirmed, ruled-out or
indeterminate status using an incident rubric and evidence independent
of evaluated detector scores. Record disagreements and their resolution.
Secure controls from the same collection process and report class
support by independent capture. Obtain a provenance manifest identifying
earliest available and post-outcome fields, plus prior-use matching
capability across archived incidents. Require enough independent
captures and both classes for development estimation and a sealed,
powered capture-held-out test. Select numerical sample minima only
after measuring eligible development support, and freeze a cohort-
specific amendment before the custodian releases final labels.

A separate classification-failure study can proceed with trustworthy
intrusion labels, independent captures and detector checkpoint lineage
even if incident adjudication is unavailable. It requires its own
protocol and final cohort. Integration of an operational evasion
detector remains gated on primary evaluation.

## Phase 10D evidence search update — 24 December 2026

The evidence search found no newly eligible benchmark or operational evasion cohort. Fully verified independent evaluation groups remain 0; the IoT-23 candidate upper bound remains six against the unchanged seven-group requirement. CTU-13 reuses host identities across scenarios; CTU-IDSEVAL-6 has only six captures; CICIoT2023 and TON_IoT do not publicly establish the required row-to-group keys. CIC IoT-DIAD 2024 is a promising metadata lead because it publishes device-labeled packet data and a separate flow table, but its flow-to-device/session crosswalk and per-group class support are not established; no registered download was attempted. Public DARPA E5 labels a lab engagement, LANL publishes linked host/network telemetry without the required adjudicated concealment endpoint, and other incident/IDS labels do not satisfy the operational evasion definition. No datasets were acquired and no model outcomes were opened. Details and verified source links: [Phase 10D evidence resolution](phase10d_evidence_resolution_2026-12-24.md).
