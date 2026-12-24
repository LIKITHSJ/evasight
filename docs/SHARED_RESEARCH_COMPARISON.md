# Shared research comparison after PR #56

## Purpose and attribution

This compares Sharath's completed and ongoing Evasight work with Likhith's merged PR #56. Both collaborators remain active. A merged PR is not scientific endorsement; outcomes and evidence scopes remain distinct.

## Side-by-side contributions

| Area | Sharath's work | Likhith's PR #56 work | Relationship and current assessment |
| --- | --- | --- | --- |
| Phase 4 paired SHAP pilot | Corrected constrained padding/delay pilot and reconstructed paired SHAP evidence on 24 selected CIC-IDS2017 MLP observations. | Larger separate benchmark analysis across UNSW-NB15, CIC-IDS2017 and CSE-CIC-IDS2018; adds one-flow instability and score/jitter comparisons. | Complementary estimands. Phase 4 compares paired attribution movement with score crossing; PR #56 asks whether one-flow instability adds to a ranker. Neither establishes causality or operational detection. |
| Phase 5 statistics | Descriptive sensitivity analysis at epsilon 1.0: 13 unchanged, seven changed but detected, four crossed. Crossed/detected MAAD medians 0.01920661/0.00298657; difference 0.01622004; Cliff's delta 1.0. Category/day/score-margin confounding is severe. | Adds row-wise and group-aware AUC comparisons, score matching, missed-attack controls and raw-feature baselines. | PR #56 improves comparator design and exposes near-copy leakage. It does not remove Phase 5 confounding or reproduce its exact estimand. |
| Phase 6 prospective validation | Defined independent-group, locked-cohort, calibrated score-only and combined-model requirements; no eligible independent archived pairs recovered. | Retrospective benchmark test partitions and generated feature-space perturbations; validation selects target FPR. | Related method question, but PR #56 is not sealed prospective evaluation and does not meet independence gates. |
| Phase 10B SHAP | Qualified SHAP PermutationExplainer 0.51.0 for registered original CIC-IDS2017 records; raw positive-class probability, fixed 32-record background, 12/12 checks and replay/rank evidence. | Exact TreeSHAP for XGBoost and custom DeepLIFT-rescale/DeepSHAP-like MLP margin explanations on UNSW/CIC. | Different datasets, outputs and workflows. PR #56 does not replace or broaden the application binding. Toy tests and the reported 40-flow check are not Phase 10B acceptance evidence. |
| Phase 10C LIME | Qualified anchor-weighted empirical LIME for registered CIC-IDS2017 records; 12/12 checks, held-out fidelity, replay and resource gates. | Explicitly no LIME. | No overlap in capability; no LIME result or application qualification from PR #56. |
| Phase 10D | IoT-23 v1 audit: 30,423,390 flows, nine preliminary class-supported captures, zero verified independent device/session groups; frozen thresholds; no eligible partition. | Secondary benchmark analysis with “no clear gain” at validation-selected operating point; no IoT-23 or adjudicated operational cohort. | Relevant only to incremental-value question. Resolves none of the frozen eligibility, independence, sealed-cohort or operational-ground-truth requirements. |
| Manuscript | Maintains a qualified draft with explicit cohort, causal, attack-realism and operational limitations. `paper/manuscript.md` does not yet integrate PR #56. | Adds `paper/06_instability.md` draft, related work and STATUS text. | Useful for a bounded new section after artifact/provenance review. Distinguish it from Phase 4/5; state no LIME, prospective screening or operational adjudication. |
| Application | FastAPI/React app; 32 registered original CIC-IDS2017 records; qualified SHAP/LIME; localhost only. | Research scripts/loaders/tests and attack-runner support. | No application path changed. Does not qualify other live models or change localhost status. |

## PR #56 result summary

The question is whether instability on an arriving flow adds to score and score jitter. Draft results report:

- **UNSW XGBoost at threshold 0.5:** row-wise gains +0.027 to +0.049. After near-copy grouping, gains +0.008 to +0.029; two of three intervals include zero. Missed unmodified attacks also show gain against benign controls.
- **CIC-IDS2017 and CIC-IDS2018 XGBoost:** 93 and 197 evaded flows at epsilon 1.0; no useful gain against benign where score AUC is 0.999/1.000. Same-class/score matched support is 34 and eight pairs.
- **UNSW at validation-selected 1% FPR:** realized test FPR is 4.1–5.5%. Across three XGBoost and three MLP seeds, none of the instability gains over score+jitter clearly excludes zero. MLP comparator AUC is already 0.987–0.989 against benign.
- **Controls:** raw-feature models perform better in the same testbed; score jitter is similar to instability in several comparisons. These patterns point to traffic, class and score structure rather than a robust evasion-specific signal.

These values are transcribed from merged draft `paper/06_instability.md`, not regenerated. It acknowledges shared test sets, post hoc comparisons, possible matched-interval undercoverage and that feature-model results are not field estimates.

## Four claims that must stay separate

| Claim | Evidence now | Unresolved requirement |
| --- | --- | --- |
| Historical paired explanation analysis | Sharath's 24-observation paired CIC-IDS2017 SHAP analysis; descriptive separation and explicit category/day/margin confounding. | Independent replication with larger properly grouped cohort; no causal claim. PR #56 has a different estimand. |
| Incremental value beyond model score | PR #56 is a useful retrospective attempt; after grouping results are mostly null/inconclusive and vary by model/dataset. | Machine-readable outputs, exact model/split hashes, calibrated-score alignment, independent capture/device test and one frozen primary analysis. |
| Prospective prediction-review screening | Phase 10D protocol and exposed historical-cache diagnostic; not prospective. | Independent dev/validation/eval groups, sealed evaluation, frozen comparator/threshold, adequate power, incremental recall, coverage and latency. |
| Independently adjudicated operational evasion detection | No qualifying adjudicated events and comparable controls confirmed in audited sources. | Permission, blinded independent outcomes, same-context controls, stable incident/capture links and power. |

PR #56 labels generated benchmark perturbations by threshold crossing. That is not a custodian-adjudicated concealment outcome. It does not create operational ground truth or make benchmark intrusion labels equivalent to evasion labels.

## Synthesis

**Complementary work:** Phase 4/5 describes paired attribution movement and score outcomes in a small cohort. Likhith adds inference-time instability, score-jitter controls, group-aware checks and a multi-dataset/model comparison.

**Improvements:** explicit score-only comparator; score jitter; near-copy leakage sensitivity; missed attacks and raw inputs as controls; model dependence; reporting of observed test FPR drift. The UNSW controllability update distinguishes host-settable TTL/window features from the narrower padding/delay attack.

**Still valid:** Phase 4/5 remains a narrow descriptive result for its 24-flow cohort, with its limitations. Phase 10B/C remain qualified for their registered CIC-IDS2017 workflow. Phase 10D's IoT-23 feasibility and zero verified independent groups are unchanged.

**Needs qualification:** replace broad “instability detects evasion” language with retrospective discrimination of score-crossing feature-space perturbations in public benchmark splits. State FPR drift and shared test-set limitations. Explain that SHAP uses raw margin while operating thresholds use calibrated probabilities. Do not describe the validation 1% target as a realized test operating point.

**Missing evidence:** per-run `summary.json`, output checksums, exact three-seed models, test hashes, calibration metadata, capture/session IDs, complete group counts, DeepSHAP outputs and independent cohort validation. PR #56 has no submitted review/comments or CI run.

## Manuscript and roadmap

Keep `paper/06_instability.md` separate as a bounded “retrospective test of incremental instability” section until checksummed outputs and exact provenance are available. Include grouped null/inconclusive results and near-copy sensitivity beside row-wise positives. Keep it apart from Phase 4/5 and from qualified application capability claims. Related-work references [8] and [9] need full-text/source verification because the file itself says only abstracts/project pages were checked.

PR #56 can inform future protocol design: group by verified capture/device/session; prespecify one primary paired estimate and multiplicity policy; match and compare on the exact calibrated score shown to an operator; reserve sealed evaluation. It does not close Phase 10D or start Phase 10E. The six planned subphases 10E–10J retain scope and dependencies.

## Attribution and recommended next task

Attribute the paired pilot, conservative Phase 4/5 analysis, prospective protocols, 10A safeguards, 10B SHAP, 10C LIME and 10D IoT-23 audit to Sharath as documented. Attribute PR #56 code, UNSW/CIC results draft, post hoc controls, DeepSHAP loader and related-work additions to Likhith. Agree author order together; do not infer it from commit ownership.

**Recommended next task:** before integration or manuscript promotion, request a checksum-verifiable packet for existing PR #56 results (model references, run configs, split hashes, summaries and table-generation path) and reconcile raw-margin versus calibrated-score terminology. Then jointly freeze a minimal independent-group prospective protocol or explicitly keep Phase 10D open. Do not repeat expensive experiments until evidence provenance is inventoried.
