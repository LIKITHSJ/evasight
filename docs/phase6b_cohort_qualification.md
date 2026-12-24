# Phase 6B cohort qualification

The planning branch remains at Phase 5 checkpoint 3eaf3c899b1343379d0e14dbecc3ea776c1ec594. The fetched Phase 5 tracking reference resolves to that commit. PRs #50 and #51 were open with heads 2d6515e9d09822ddf0b4d5f9980c260a2cfa5b76 and 3eaf3c899b1343379d0e14dbecc3ea776c1ec594 respectively. The existing Phase 6A documentation is included in the review package.

## Prior use and eligible population

The [exclusion ledger](../artifacts/phase6b_qualification/prior_use_exclusion_ledger.json) uses zero-based physical processed-test positions. The test SHA-256 is 0b4aa46229244bd0e7e5f2b8658150b0ec5f66b65984d95f0027f43997b75c8f. Ledger SHA-256 is 1fdce04dba0dccbf5987b8cffc386dfda44149c406b12225605bf8f10b2759cd.

Eight identifier sources yield 491 unique conservative exclusions and 737 repeated source memberships after within-source deduplication. All 491 occur in more than one source. Twenty-four are checksum-verified against the Phase 5 paired archive and test snapshot. Phase 5 revisions reuse those observations. The source ledger includes historical and conservative paired archives, full-model SHAP and LIME, background sensitivity and its correction, controlled validation and convergence. The remaining sources report processed-test positions without independently verified historical dataset binding. Whole-test prediction caches represent score exposure. They do not establish which cases were individually examined. Informal case studies, undocumented development selection and near-duplicate or session-linked prior observations cannot be exhaustively excluded. There are no tracked notebooks.

Of 274,132 test positions, 273,641 remain after conservative exclusions, including 213,695 benign and 59,946 malicious positions. This is an upper bound before provenance and prior-use clearance. A fully qualified original-flow population has not been established.

## Capture provenance and support

The linkage procedure uses ordered float32 features, binary label and category. Fingerprints are candidate lookups with exact value comparisons for matches. Capture source comes from the interim file. Without a within-source key, the sidecar cannot independently verify exact timestamps or sessions. Every malicious category belongs to one source day, so capture-day effects and category effects cannot be isolated. Zero feature-fingerprint overlap in Phase 6A does not prove independent sessions or independent captures.

The full test scan found 265,313 positions with exactly one interim match and 8,819 with multiple exact matches. There were zero unmatched positions. Unique matches by day were Monday 48,835, Tuesday 42,773, Wednesday 66,955, Thursday 43,421 and Friday 63,329. These counts precede exclusion. Multi-match positions have unresolved row-level provenance under this audit. The interim and sidecar hashes match the Phase 5 audit constants.

Zero pairs passed the archive qualification gates. Every prespecified capture/category/margin cell therefore has zero **verified eligible** observations in either paired arm. The minimum is ten per arm in each retained cell and thirty per arm overall. Neither matched comparisons nor leave-source-out analysis are feasible for the paired cohort. No outcome-based sampling rules were changed, no confirmatory explanation outcomes were inspected, and no cohort manifest was issued.

## Adaptive dataset inventory

| Dataset | Train / validation / test | Test category support | Model and provenance qualification |
| --- | --- | --- | --- |
| CIC-IDS2017 Improved | 1,270,642 / 267,435 / 274,132 | 16 categories including benign | Matching full-model MLP and preprocessor. Day linkage is available for unique interim matches. Prior-use clearance and independent captures are unresolved. |
| CSE-CIC-IDS2018 Improved | 5,607,932 / 1,167,746 / 1,210,959 | 15 categories including benign. Four malicious categories have 6–31 test rows. | Two local MLP checkpoint/preprocessor families with 79 numeric inputs. The processed split has 83 features plus label/category. The local raw archive and interim source sidecar were not found, so the processed rows cannot currently be assigned verified capture groups. Checkpoint-to-split historical lineage needs reconciliation. |
| UNSW-NB15 | 85,649 / 14,981 / 52,640 | 10 categories including benign. Worms has 43 test rows and Backdoor 70. | Local raw official train/test files are present. The split implementation keeps the official test boundary, globally screens feature duplicates and derives validation from train. Session and independent capture membership are unverified. The MLP uses 39 continuous and three categorical inputs with embeddings. |

All three processed splits carry recorded binary labels and category fields. They support dataset-native evaluation after integrity and history checks. Ground truth is inherited from benchmark labeling, with no new independent adjudication. CIC-IDS2018 can be evaluated with its own model and background after schema and lineage checks. UNSW requires category-aware LIME and an explanation interface that handles embeddings explicitly. Separate evaluations could test whether numerical-quality patterns recur across these model/data settings. Differences would also reflect feature engineering, classifiers, labeling and sampling. No shared attribution coordinate system or external replication claim is established.

## Descriptive score-margin coverage

The saved safe prediction cache aligns in row count, labels and categories with the current test partition. Its SHA-256 is 205a4fd2d2a9f2a34298a212dd43d96c8b6fc44217f5a291cc2ebda130f1fdff. After the 491 exclusions, the calibrated score minus .50 has these counts before capture linkage and before cohort qualification.

| Original label | Below −.05 | [−.05, 0) | [0, .05) | [.05, .15) | At least .15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benign | 213601 | 12 | 10 | 0 | 72 |
| Malicious | 708 | 34 | 20 | 3 | 59181 |

Near-margin cells are sparse even before restricting by source and category. For example, the malicious [.05, .15) cell contains two Portscan rows and one Infiltration - Portscan row. These historical cache counts describe candidate supply only. The cache and corpus label/category alignment does not by itself establish unique observation identity. Do not use these counts as evidence of balanced capture-aware support or independence.
