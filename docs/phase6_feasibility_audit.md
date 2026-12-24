# Phase 6A feasibility audit

## Repository and inventory

The clean Phase 5 checkout, fetched remote tracking reference and open PR #51 all resolved to 3eaf3c899b1343379d0e14dbecc3ea776c1ec594. Open PR #50 resolved to 2d6515e9d09822ddf0b4d5f9980c260a2cfa5b76. The local planning branch sharath-phase6-prospective-validation was created at the Phase 5 checkpoint.

The interim dataset contains 2,099,971 retained rows according to its loader audit. It occupies 330,041,192 bytes and its source/timestamp sidecar occupies 17,294,371 bytes. Five local CSV sources are present. Processed Parquet metadata and category-column reads gave the following counts. Attempted categories are removed by the split builder. BENIGN is the negative class in these partitions.

| Category | Train | Validation | Test | Source day |
| --- | ---: | ---: | ---: | --- |
| BENIGN | 993245 | 211136 | 213823 | All five |
| Botnet | 508 | 103 | 111 | Friday |
| DDoS | 65649 | 13323 | 14272 | Friday |
| DoS GoldenEye | 5221 | 1060 | 1136 | Wednesday |
| DoS Hulk | 109343 | 22186 | 23771 | Wednesday |
| DoS Slowhttptest | 1201 | 251 | 261 | Wednesday |
| DoS Slowloris | 2666 | 541 | 579 | Wednesday |
| FTP-Patator | 2741 | 557 | 596 | Tuesday |
| Heartbleed | 7 | 2 | 2 | Wednesday |
| Infiltration | 25 | 5 | 6 | Thursday |
| Infiltration - Portscan | 28414 | 5766 | 6177 | Thursday |
| Portscan | 59509 | 12075 | 12937 | Friday |
| SSH-Patator | 2043 | 415 | 445 | Tuesday |
| Web Attack - Brute Force | 50 | 10 | 11 | Thursday |
| Web Attack - SQL Injection | 8 | 2 | 2 | Thursday |
| Web Attack - XSS | 12 | 3 | 3 | Thursday |
| Total | 1270642 | 267435 | 274132 | |

Interim source counts from the loader audit are Monday 371,621, Tuesday 322,078, Wednesday 496,640, Thursday 362,075 and Friday 547,557. A read-only interim category/source cross-tab confirmed every malicious category occupies one day. Source day can support descriptive grouping after row linkage. It gives no within-category replication across days. The processed Parquets omit source and timestamp. The Phase 5 audit established exact unique interim matches for 24 test rows on 83 features plus labels and categories. The sidecar has source and timestamp without an independently verified within-source key. Per-row timestamps, sessions and independent capture units remain unverified.

## Dependence and candidate supply

The split builder removes feature-hash label conflicts and global float32 duplicates, then partitions per malicious category and benign source using chronological blocks and a bounded boundary purge. A read-only feature-only 64-bit Pandas fingerprint scan on the saved splits found zero test matches in train and validation and zero repeated fingerprints within test. Related flows, near duplicates and shared host or session membership can still cross partitions. Source day is shared by development and evaluation under this design.

The test partition has 60,309 malicious and 213,823 BENIGN rows before exclusions. Five malicious categories have at most 11 test rows each and cannot supply two groups of ten even before support and quality checks. The pilot archive has identifiers sufficient for its verified 24-row mapping. Excluding the full Phase 4 and Phase 5 union requires a checksum-bound ledger across all applicable archives and prior explainer development inputs. The archived pilot comparison supplies no eligible new observations by itself. Inventory includes historical and conservative pilot directories, the corrected paired SHAP archive, both Phase 5 revisions, and whole-test prediction caches. An independently selected eligible paired cohort and its support counts were not established. Whole-test scoring and historical case-level use must be disclosed. A new draw from test alone supports observation-level selection only, with capture and model training inherited.

## Implementation and environment

Inherited components include the CIC-IDS2017 Improved loader and split logic, MLP and preprocessor, calibration and threshold configuration, paired GradientExplainer runner, capture audit and Phase 5 analysis utilities, manifests and regression tests. Historical tabular LIME outputs and quality audit are available. The audit records median weighted surrogate R² about .337 and no explanations at .7 in its historical summary. This makes fidelity a feasibility gate. The runtime declaration includes NumPy, Pandas, PyArrow, scikit-learn, XGBoost, PyTorch, SHAP, LIME, SciPy, PyYAML and tqdm, with pytest and Ruff for development. The architecture proposal describes a read-only manifest-backed artifact dashboard and a separate possible future inference service. Existing artifact access is no evidence of an inference-time paired input.

The existing virtual environment ran with approved access to its base Python. Measured versions are Python 3.11.6, PyTorch 2.15.0+cpu (CUDA unavailable), SHAP 0.51.0, LIME 0.2.0.1, NumPy 2.4.6, Pandas 3.1.1, PyArrow 26.0.1, SciPy 1.17.1 and scikit-learn 1.9.1. The machine reports 24 logical processors, 33.4 GB physical RAM and 279 GB free on the working volume. No explanation timing or peak memory was measured. See the execution plan for conditional estimates.

## Feasibility decisions

Availability of benign and malicious original rows is established. Separate, approved archived counterparts, full pilot exclusion, trustworthy session linkage and margin support remain open. Separate effects for day and category are unidentifiable here. Confirmatory paired inference remains gated on eligible paired supply and credible dependence units. Operational incremental value requires independent labels and capture-held-out evaluation. The present artifacts do not support that claim or establish independent replication.
