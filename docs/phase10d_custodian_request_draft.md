# Phase 10D custodian request draft — not sent

**Status:** draft for collaborator review. Do not send without approval.

## A. IoT-23 capture and label provenance

To the Stratosphere Laboratory data custodian:

We are assessing a narrowly scoped, capture-held-out research use of the
published IoT-23 v1.0.0 labeled Zeek flow tables. We have not reacquired the
tables. Could you provide or confirm, preferably as a small metadata-only
crosswalk:

1. Stable physical-device and capture-session identifiers for scenarios
   1, 3, 8, 9, 34, 35, 48, 49 and 60, including whether multiple captures
   share a collection session or device.
2. Whether the origin-device IDs `RPi02` (scenario 34) and `RPi-02` (scenario 60) denote
   the same physical device, and how the shared infected address in 34/35
   should be interpreted given their distinct `RPi02`/`RPi03` origin IDs
   and overlapping recorded flow intervals.
3. Whether scenarios 48/49's `RPi-07`/`RPi-00` IDs identify distinct
   physical devices and whether their overlapping flow intervals belong to
   one capture session or independently initiated collections.
4. Stable device or session identities, if available, for scenarios 1, 3,
   8 and 9; their public READMEs do not provide an origin-device ID.
5. The authoritative flow-label assignment procedure and any known cases
   where a label depends directly on a feature retained in the flow table.
6. The applicable reuse terms for derived flow tables. The public release
   and FAQ permit cited dataset use, while the individual capture READMEs
   include an authorization sentence. Please confirm how those statements
   apply to academic analysis and publication of aggregate results.

We do not need malware samples, payloads, personal information, or raw
traffic to answer these questions. Aggregate metadata and stable group keys
are sufficient. Final labels would remain sealed until an approved cohort
freeze.

## B. TON_IoT Network release and grouping

To the TON_IoT dataset custodian:

We are evaluating the feasibility of the published network-flow subset for
a separate intrusion-classification study. Could you confirm:

1. The canonical precomputed network-flow filename/version, row count and
   SHA-256; public descriptions and redistributed copies report different
   row counts.
2. Whether each flow can be mapped to a stable original capture, device,
   session and collection group, and whether a group crosswalk can be
   provided without releasing additional sensitive content.
3. The label-generation procedure: how timestamp, attacker address and
   event records map to each flow's binary and attack-type labels, and
   whether labels were independently adjudicated.
4. Per-group benign and malicious counts and any known duplicate or
   repeated-flow components across groups or supplied train/test files.
5. Applicable rights for academic use, creation of derived datasets, and
   publication or redistribution. The UNSW page describes free academic
   use with citation and commercial-use permission by request; the
   Research Data Australia record lists GPL-3.0. Please clarify the terms
   governing the actual files.

We will not acquire files or open evaluation labels until the dataset
version, group keys, rights, prior-use exclusions and Phase 10D cohort
protocol are approved.

## C. Operational evasion evidence (separate endpoint)

For any source that might support operational evasion evaluation, please
confirm whether it contains independently adjudicated deliberate
concealment/evasion events and comparable non-evasion controls from the
same collection context, with stable incident, device, session and capture
keys. Ordinary intrusion labels, simulated feature perturbations and
model disagreements are not substitutes. No benchmark model or reviewer
ranking will be evaluated against this endpoint until the outcome source,
blinding, controls and split procedure are independently reviewed and
frozen.

## D. CIC IoT-DIAD 2024 flow/device provenance (not sent)

To the Canadian Institute for Cybersecurity dataset custodian:

We are assessing whether the published CIC IoT-DIAD 2024 data can support a separate, capture-held-out dataset-native intrusion-classification study. We have not submitted the download form or acquired files. Before doing so, could you confirm:

1. The canonical academic-use flow-table release, file list, row counts, SHA-256 checksums, and terms for local analysis and publication of aggregate results.
2. Whether each CICFlowMeter flow record can be joined to the packet-based `device_mac` label and anomaly label, using a documented exact flow/session key rather than an inferred IP-only match.
3. Stable physical-device, original capture, attack-run, and session identifiers, including devices reused across attack runs and any common background capture.
4. Per connected device/capture/session group: benign and malicious counts before and after duplicate/repeated-flow removal, label ambiguity, and known dependencies.
5. The anomaly and attack label generation procedure, source records, whether labels were independently adjudicated, and whether any label construction uses features in the published flow table.
6. Known public prior-use or benchmark exposure records and the earliest available files needed to exclude previously exposed components.

Metadata and small aggregate tables are sufficient initially. If the keys and rights permit, we would request only a small precomputed flow-table sample for schema and group-count inspection; no malware, attacks, live target interaction, model evaluation, or outcome unsealing is needed.

## E. LANL Unified Host and Network Dataset (not sent)

To the LANL dataset contact `cyberdata@lanl.gov`:

We are reviewing the publicly released Unified Host and Network Dataset for a narrowly scoped defensive study. The public record describes linked deidentified host and network events across approximately 90 days but does not document independently adjudicated deliberate concealment/evasion outcomes. Could you confirm whether the release or an authorized related record contains:

1. A red-team or incident event ground-truth table, with stable event/incident identifiers and an independent adjudication rubric.
2. Evidence that distinguishes deliberate concealment from ordinary malicious activity, detection failure, or model uncertainty.
3. Per-event linkage to network-flow records, device, session and capture boundaries, and comparable non-evasion controls from the same collection process.
4. Research-use, export, retention and aggregate-publication permissions, plus a route to request a sealed cohort if the evidence exists.

If these records are absent, a brief confirmation is enough; we will not treat ordinary red-team or intrusion labels as the operational endpoint.

## F. Existing operational SOC/incident-response cohort (template; not sent)

To an authorized security-operations or incident-response custodian with an existing research relationship:

We seek access to an already collected, authorized defensive cohort for evaluating prediction-review screening against **independently adjudicated deliberate concealment/evasion outcomes**. We do not request malware, attack execution, live-system access, or evasion generation. Before any transfer or evaluation, please confirm whether the custodian can provide under written research and export terms:

- Pseudonymous incident, device, capture and session keys, with connected incidents/duplicates kept together.
- Original inference-time network-flow features and extractor/version provenance, and a documented distinction between features available before outcome adjudication and post-incident fields.
- A written rubric and two independent blinded adjudications of confirmed, ruled-out and indeterminate evasion, with disagreement resolution independent of Evasight scores.
- Comparable non-evasion controls from the same intended review population and capture process.
- Stable group-level class counts, prior-use matching, a custodian-sealed final evaluation partition, and the ability to estimate group-level support and power from development-only evidence.
- Written authorization for use, retention, derived aggregate results and publication.

No labels, cohort membership or final outcomes should be released until a cohort-specific protocol amendment, group exclusions, power plan, partitions, review budget and acceptance limits have passed independent review and been frozen.
