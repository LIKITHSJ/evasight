# Phase 10D evidence resolution update

**Prepared:** 24 December 2026  
**Disposition:** no eligibility gate passed; no data was acquired, no labels or model outcomes were opened, and no application/model/artifact changed.

This is an evidence search and screening update to the frozen Phase 10D protocols. Existing thresholds and methodology remain unchanged. The original IoT-23 flow audit was not rerun.

## A. Independent evaluation groups

### Existing IoT-23 cohort

The existing 15-capture/30.4-million-flow audit and README assessment remain the controlling local evidence. There are six preliminary collection contexts after conservatively linking captures 34/60 by publisher origin ID `RPi02` (written `RPi-02` in capture 60); four candidate READMEs lack stable origin IDs. Fully verified independent groups remain **0**, with an upper bound of six contexts and a requirement of seven groups, each with at least 100 examples per class after attrition. No partition or model evaluation is authorized. The records do not prove that publisher origin IDs are globally stable. See the existing [provenance assessment](audit/phase10d_iot23_provenance_assessment_v1.json) and [group assessment](audit/phase10d_expanded_group_eligibility_v3.json).

### Additional public candidates

| Candidate | Verified evidence | Eligibility result |
| --- | --- | --- |
| CTU-13 | The publisher documents 13 scenarios, manually labeled bidirectional flow exports, CC-BY use, and capture-level files. Its scenario 1 and 2 READMEs reuse infected host `147.32.84.165` and named normal hosts; scenario 3 also lists that infected host. These are same-university network captures, not 13 established device-independent groups. The unidirectional labels are explicitly described as address-based; the publisher recommends the detailed bidirectional tables and warns that “To-Botnet” flows are not necessarily malicious. | A candidate for separate botnet intrusion classification only. Device/session-linked independent group count is not established, and label semantics/feature leakage and prior-use checks remain open. No files were downloaded. Do not count its 13 scenario names as 13 groups or combine it with IoT-23. [Publisher overview](https://www.stratosphereips.org/datasets-ctu13), [scenario 1](https://mcfp.felk.cvut.cz/publicDatasets/CTU-Malware-Capture-Botnet-42/), [scenario 2](https://mcfp.felk.cvut.cz/publicDatasets/CTU-Malware-Capture-Botnet-43/), [scenario 3](https://mcfp.felk.cvut.cz/publicDatasets/CTU-Malware-Capture-Botnet-44/). |
| CTU-IDSEVAL-6 (v1, published 29 June 2026) | Publisher record specifies six captures total: one benign user capture, two malware captures and three port-scan captures; labeled Zeek flows; CC BY 4.0. The compressed files total about 45.7 MB. | Fails the seven-group minimum before class-support and prior-use checks. Not acquired. [Versioned record](https://zenodo.org/records/21027042). |
| CIC IoT-DIAD 2024 | Official UNB page documents 105 devices, 33 attack scenarios, packet-level data with device MAC labels, and a distinct 84-column CICFlowMeter-based anomaly-detection flow table. The published flow feature list contains flow ID, IPs and timestamp but no stated device/session key. The download route requires an identity/organization form; its page currently reports a server error. | Strongest new **custodian metadata lead**, but not an eligible cohort yet. There are no verified group-level benign/malicious counts, device-to-flow crosswalk, session IDs, post-attrition support, or prior-use inventory. The flow feature contract differs from Evasight's CIC-IDS2017 bundle; any valid study requires a new dataset-native model and protocol, not transfer of existing qualifications. No form was submitted and no files were acquired. [Official dataset record](https://www.unb.ca/cic/datasets/iot-diad-2024.html), [official download form](https://cicresearch.ca/IOTDataset/CIC-IoT-IDAD-Dataset-2024/). |
| CICIoT2023 | Official page documents 105 devices and 33 scripted attacks, but the published CSV is built from merged/split capture data and does not document stable per-row device/session membership in its listed feature contract. | Not eligible from current public evidence. Need a custodian-provided flow-to-device/session crosswalk and post-dependence group counts before bounded inspection can be justified. No registration form was submitted and no files were acquired. [UNB record](https://www.unb.ca/cic/datasets/iotdataset-2023.html). |
| TON_IoT Network | Previously assessed: academic research permission is stated by UNSW; another registry lists GPL-3.0. Aggregate support and published row counts do not establish seven independent groups. The available consolidated flow feature table lacks documented stable capture/session/device group keys. | Not eligible; no sample acquired. Ask the dataset author to reconcile the exact version, rights, labels, keys and group counts. [UNSW record](https://research.unsw.edu.au/projects/toniot-datasets), [RDA record](https://researchdata.edu.au/new-generations-internet-toniot-datasets/1957406). |

**Verified independent group count across eligible candidates remains 0.** No candidate has passed independence, per-group two-class support, duplicate/dependence attrition, prior-use exclusion and power gates. CIC IoT-DIAD 2024 is the best bounded next feasibility request because it has device labels and a separately documented flow table, but this evidence does not permit cohort freeze or model work.

## B. Operational evasion ground truth

No qualifying cohort was found. Public evidence was screened against independent adjudication, incident/session/capture linkage, comparable controls, usable flow features and authorized research use.

| Candidate | What the evidence establishes | Why it does not qualify |
| --- | --- | --- |
| DARPA Transparent Computing Engagement 5 | Public-domain release with TA3 annotations and a TA5.1 ground-truth report; background activity and red-team activity occurred in an isolated engagement range. | Research test-range activity, not independently adjudicated operational evasion outcomes; no qualifying same-context controls and sealed held-out incident cohort are established. [Official release](https://github.com/darpa-i2o/Transparent-Computing). |
| LANL Unified Host and Network Dataset | Official record describes about 90 days of enterprise host and network events, cross-linked deidentified host identities, daily network files and public research access after use-purpose registration. | Its public description supplies no independently adjudicated deliberate-concealment endpoint, incident rubric, comparable controls, or sealed per-capture outcome cohort. Network and host telemetry alone are not evasion ground truth. [LANL record](https://csr.lanl.gov/data/2017/). |
| CERT Insider Threat Database | Public SEI description covers incident actions and concealment steps in insider-threat scenarios. | It does not establish flow-level inference-time features linked to independent device/session/capture groups and comparable controls for this protocol. [SEI overview](https://www.sei.cmu.edu/blog/the-cert-insider-threat-database/). |
| EuRepoC Global Dataset of Cyber Incidents | Public incident-level rows are consolidated and reviewed by subject-matter experts. | Incident records do not contain flow/session telemetry or an outcome that adjudicates deliberate concealment from an intrusion monitor. [Dataset record](https://zenodo.org/records/14965395). |
| CTU-13, IoT-23, CICIoT2023, CIC IoT-DIAD 2024, TON_IoT and CTU-IDSEVAL-6 | Labeled intrusion, attack, scenario or anomaly datasets. | Their native labels are not independent operational evasion adjudications. They can support intrusion classification only if their own eligibility gates pass. |

No operational evaluation, threshold selection or detector promotion occurred. Benchmark class labels, model disagreement, confidence, SHAP/LIME instability and synthetic feature changes remain excluded as operational outcomes.

## C. Acquisition requests prepared, not sent

1. **Stratosphere/IoT-23:** retain the existing metadata-only crosswalk request for device, capture/session, scenario, label lineage, duplicates and reuse rights. The publisher FAQ says cited dataset use does not require permission; scenario metadata still requires clarification. The contact is on the publisher site; do not send without approval. [FAQ](https://www.stratosphereips.org/datasets-faq).
2. **TON_IoT:** retain the existing exact-file/version, checksum, flow-to-event label mapping, group keys, per-group support, duplicate and rights request. The contact is on the official UNSW dataset page. [UNSW contact and terms](https://research.unsw.edu.au/projects/toniot-datasets).
3. **CIC IoT-DIAD 2024:** ask the CIC custodian for the canonical processed flow files and checksums, whether the packet device-MAC label can be joined to each CICFlowMeter row, original capture/session and device crosswalk, benign and malicious counts by connected component after duplicate checks, attack label lineage, prior-use history, and academic-use/derived-results terms. Use the official dataset contact/download route; the download form requests personal and organization information and was not submitted. [Official page](https://www.unb.ca/cic/datasets/iot-diad-2024.html).
4. **Operational data:** ask an authorized SOC/incident-response custodian with a real research relationship for pseudonymous incident, capture, session and device keys; original inference-time flow features; an adjudication rubric and independent two-reviewer outcomes; matched same-context non-evasion controls; prior-use matching; export/retention permission; and sealed final-cohort support. Existing LANL contact `cyberdata@lanl.gov` is verified for questions about its released dataset, but its public record does not show that it can supply the required evasion outcomes. [LANL contact](https://csr.lanl.gov/data/2017/).

## D. Scientific and engineering disposition

- Dataset-native intrusion classification: **not passed**; no new qualified cohort or model.
- Prospective prediction-review screening: **not passed**; still requires a frozen compatible model, independently labeled prediction-review outcomes and eligible held-out capture groups.
- Operational evasion detection: **not passed**; independently adjudicated operational outcomes and same-context controls are unavailable.
- Application impact: **none**. Existing CIC-IDS2017 app, qualified SHAP and LIME, datasets, models, results, acceptance thresholds and preprocessing policies were not changed by this evidence screening.
- No downloads, model fits, partitions, new metrics, or external messages were made. No Phase 10E work started.

### Recommended next action

Seek approval to send the prepared metadata-only requests, starting with CIC IoT-DIAD 2024's flow-to-device/session crosswalk and a legitimate SOC custodian's existing adjudicated records. Acquire only the smallest precomputed, rights-cleared flow sample after a response demonstrates stable group linkage and plausible post-exclusion class support. If either dependency fails, retain Phase 10D as scientifically blocked and report the exact evidence gap. Do not lower the seven-group requirement or merge unrelated datasets.
