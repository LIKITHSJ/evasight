# Do Explanations of a Network Intrusion Detector Remain Stable Under Constrained Flow-Feature Evasion?

**Working research draft — exploratory evidence, pre-submission**

Project: Evasight
Phase 4R checkpoint: `2d6515e9d09822ddf0b4d5f9980c260a2cfa5b76`. The Phase 5 analysis
is complete. Independent review accepted the supplied analytical evidence as retrospective
and exploratory. This evidence review is distinct from the local regression run, original
SHAP computation, and source-data capture audit.

## 1. Abstract

This study examines whether explanations of flow-based intrusion detectors remain stable under
constrained flow-feature transformations. Previously reported historical experiments are
distinct from a corrected conservative sensitivity experiment on an improved CIC-IDS2017
multilayer perceptron (MLP). We retrospectively analyzed paired SHAP explanations for 24
initially detected malicious flows. At the largest budget, the median of the per-flow mean
absolute attribution differences
was 0.019207 among four flows that crossed the calibrated detection threshold and 0.002987
among seven changed flows that remained detected. The descriptive separation persisted across
matched explanation seeds and after omitting individual observations. Capture day, attack
category, and clean calibrated score margin differed between the groups, preventing attribution
of the separation specifically to evasion. The study has yet to evaluate incremental detection
value beyond scores or compare paired LIME explanations on the corrected cohort.

## 2. Keywords

Network intrusion detection, adversarial evasion, explainable machine learning, SHAP,
flow-feature transformations, dataset quality, calibration.

## 3. Introduction

Flow-based network intrusion detection systems (NIDS) classify traffic using summary
statistics computed by flow meters. Explanations are increasingly used to help analysts
inspect such predictions, but it is not established whether the explanations remain useful
when an attacker changes traffic while preserving the attack's function.

Evasight asks whether explanation changes under constrained aggregate flow-feature
transformations can add evidence beyond movement in a detector's score. Padding and delay
motivate the flow-feature transformations. The research uses stored flow summaries.

The completed contributions are:

1. Documented intrusion-detection and explanation pipelines with recorded splits,
   calibration, configuration, and reproducibility evidence where available.
2. Explicit execution modes for historical experiments and corrected conservative
   flow-feature sensitivity analysis.
3. Paired SHAP explanations with a fixed background and matched explanation seeds.
4. An observation-level exploratory analysis of explanation instability, including
   unchanged controls and within-pilot sensitivity checks.
5. A reproducible interim-record linkage audit that identified group differences in source
   capture day, attack category, and clean calibrated score margin.

The experiment ledger preserves the provenance of historical baselines, smoke tests,
completed MLP baselines, the corrected Phase 4 pilot, and its Phase 5 analysis.
Prospective validation and the paired LIME comparison remain future objectives.

## 4. Motivation and Problem Statement

An explanation may change because the model's decision changes, because the input moves
through a different region of the model, because an explainer is stochastic, or because the
perturbation creates an out-of-distribution flow. Those causes are not equivalent. A useful
evasion signal must therefore be evaluated against prediction-score changes and ordinary
non-adversarial variability, not merely by showing that an attribution vector changes after
an attack.

The problem is to determine whether explanation changes associated with constrained aggregate
flow-feature transformations distinguish evasion from appropriate comparison cases, and whether
they add information after the model score and score change are already known.

## 5. Research Objectives and Hypotheses

The primary research question is:

> Can instability in SHAP and LIME explanations under constrained flow-feature
> transformations provide additional evidence of adversarial evasion in NIDS beyond the
> detector's prediction score alone?

The hypotheses are to be tested, not presumed:

- **H1 — association:** explanation changes are associated with successful evasion after
  accounting for the raw score and its change.
- **H2 — incremental value:** adding explanation-derived measurements improves detection of
  evasion over a score-only comparator on held-out data.
- **H3 — method and model dependence:** any signal varies across SHAP and LIME, model
  families, datasets and attack categories.
- **H4 — evasion specificity:** explanation changes distinguish adversarially perturbed flows
  from clean versions of the same flows and from suitable score-matched controls.

Phase 5 addresses the descriptive association in the selected pilot. H1–H4 remain open
because the analysis did not control for score and capture differences or evaluate held-out
predictive performance.

## 6. Related Work

Problem-space adversarial machine learning changes a real object and lets its feature
representation follow; Pierazzi et al. formalize this setting and discuss side effects of
real-object transformations [1]. Evasight applies that framing to network flows, where
packet-level changes affect derived statistics. The cited work concerns Android malware and
does not validate Evasight's network actions.

SHAP provides a unified additive feature-attribution framework [2]. LIME explains an
individual prediction by fitting a locally interpretable surrogate [3]. Their outputs and
assumptions differ, so attribution magnitude, rankings and local rule weights must be
analysed separately.

The improved CIC data release authors document errors in CIC-IDS2017 and
CSE-CIC-IDS2018 and provide corrected data and supporting material [4]. The project also
uses the UNSW-NB15 dataset and its official train/test release [5]. Project-local quality
audits and split procedures are documented separately in `04_datasets.md`.

The literature review is incomplete. Earlier draft citations that lack verified bibliographic
records are excluded from the reference list; the open questions ledger identifies those
requiring verification. This manuscript makes no priority or novelty claim.

## 7. Threat Model and Problem Formulation

Let a flow be represented by \(x \in \mathcal{X}\), with binary label \(y\in\{0,1\}\) and
detector attack score \(s(x)\). The operating threshold used in the project is
\(\tau=0.5\). The historical transformation \(T_\theta\) models the effects of padding and delay choices
\(\theta\) on aggregate flow features under dataset-specific validity constraints.

For the implemented XGBoost attack, \(s\) is the isotonic-calibrated attack probability
returned by the attack runner. An evasion event is
\[
E(x,T_\theta)=\mathbb{1}\{y=1,\ s(x)\geq\tau,\ s(T_\theta(x))<\tau\}.
\]
The historical threat model assumes score-query access. The implemented search uses scores
without reading model parameters or gradients. The threat model limits the attacker to its own
forward or source packets at test time. The assumed
availability of score queries must be justified for any deployment interpretation.

The corrected Phase 4 sensitivity run applied the explicitly gated
`conservative_sensitivity` search mode to the CIC-IDS2017 MLP with isotonic-calibrated
evasion scores. It permits documented padding-related changes (including the stated
`flow_bytes_s` policy), applies the documented derived-feature policy, preserves temporal features and Category B/C
features under that policy, and checks 13 applicable CIC-IDS2017 validity rules and
aggregate physical constraints. No primary attack operator has been approved. These checks
leave packet-level feasibility unverified.

For an explanation method \(g\), let \(g(x)\) denote that method's explanation of the
prediction. The study considers the relation between \(E\), score change
\(\Delta_s=|s(T_\theta(x))-s(x)|\), and method-specific explanation change
\(\Delta_g=d_g(g(T_\theta(x)),g(x))\). Section 13 defines the Phase 5 measurements. See `03_threat_model.md`.

## 8. Dataset Description and Preprocessing

The datasets are improved CIC-IDS2017, improved CSE-CIC-IDS2018 and UNSW-NB15. Current
processed partitions contain 1,270,642/267,435/274,132, 5,607,932/1,167,746/1,210,959
and 85,649/14,981/52,640 train/validation/test rows, respectively. The CIC baselines use 79 inputs. The UNSW-NB15 controllability schema has 42 features, and
the later historical three-seed XGBoost results use 40 model inputs. `label` is the binary target; attack-category and split
metadata are excluded from model inputs.

The CIC splits are class-wise time blocks with duplicate/conflicting-label handling and
purging near split boundaries. UNSW-NB15 retains the official test partition and derives
validation from official training data. Numerical scaling and categorical vocabularies for the
MLP are learned from training only. Full data-source counts and duplicate rates have
version-specific conflicts; Section 15 and `04_datasets.md` state which counts are verified
and which remain unresolved.

## 9. Feature Controllability and Validity Constraints

The project distinguishes free, derived and fixed features. The legacy CIC configuration has
77 features (15/29/33); the improved CIC-IDS2017 configuration has 83 (15/30/38), shared
by the improved CSE-CIC-IDS2018 schema; UNSW-NB15 has 42 (3/6/33). These counts come
from the tracked configuration tables and classify the implemented transformations, not all
possible attacker capabilities.

The project reports `init_win_bytes_forward = -1` for 43.1% of benign and 0% of attack
flows in a CIC-IDS2017 audit, and reports a single-feature AUC of 0.937 and approximately
40% of CSE-CIC-IDS2018 model gain associated with the corresponding forward initial-window
feature. These observations suggest a capture/host-stack shortcut, not a causal attack
signal. The current padding/delay transformations leave the initial window unchanged. An
ablation and cross-capture validation are required before interpreting its predictive value.

Validity constraints include packet-size/MTU limits, flow-meter timeouts, preservation of
fixed fields, recomputation of derived fields and empirically calibrated invariants. A small
number of clean flows violate some rules; the reports and exclusions are dataset-specific.
See `docs/audit/validity_notes.md` and `05_attack.md`.

## 10. Machine Learning Detection Models

The established baseline is XGBoost [6], trained on the leak-aware partitions and calibrated
with isotonic regression using validation probabilities. A one-logit MLP baseline uses
standardized numerical inputs, optional training-only categorical embeddings with dimension
\(\operatorname{clip}(\operatorname{round}(\sqrt{K}),2,50)\) for training cardinality \(K\),
hidden widths 128/64/32, ReLU, dropout 0.2, Adam and unweighted binary cross-entropy with
logits. It uses CPU mini-batches and validation BCE for early stopping. For the MLP,
validation is used both for
early stopping and, after epoch selection, isotonic calibration, matching the documented
baseline protocol. This reuse is a limitation and must be disclosed.

The full CIC-IDS2017 and CSE-CIC-IDS2018 MLP baselines completed full-partition training and
test evaluation, supported by supplied execution records and matching local checkpoint
metadata. Both use 79 numerical inputs and the 128/64/32 hidden architecture, Adam,
BCEWithLogitsLoss, learning rate 0.001, batch size 4,096, maximum 50 epochs, patience 5,
seed 42, four CPU threads, shuffle buffer 65,536 and dropout 0.2. The CIC-IDS2017 model
selected epoch 13; the CIC-IDS2018 model selected epoch 34. These are detection baselines,
not robustness experiments. Source commit identification, dataset-hash association and
archival of full execution logs remain outstanding for stronger independent
reproducibility. The full UNSW-NB15 MLP baseline remains pending.

## 11. Explainability Methods

The project uses SHAP and LIME. A full CIC-IDS2017 MLP explanation experiment used a
472-observation stratified cohort, GradientExplainer with 100 integration samples and a
128-row training background, and LimeTabularExplainer with 1,000 perturbation samples per
observation. Initial SHAP completeness residuals were mean absolute 0.1635896415, median
0.1278022294 and maximum 0.8280836342. Initial LIME fidelity was mean R² 0.3515510161,
median 0.3369333618 and minimum 0.1846466883; 4.87% of explanations reached R² at least
0.5 and none reached 0.7. These values are quality diagnostics, not stability results.

A controlled 59-observation SHAP audit found mean completeness residuals decreasing from
0.18977797 at 100 samples to 0.02286324 at 5,000 samples. Feature rankings remained highly
stable, while individual attribution magnitudes and residuals retained measurable variation.
Corrected nested 128/256/512-row background results were feature-rank stable but had
attribution relative-L1 differences of 8.24%, 7.66% and 8.84% across the three comparisons.
The 512-row background is provisional.

An exploratory MLP smoke test used GradientExplainer with
a 100-row training background and 128 samples, and LIME Tabular with 1,000 samples per
observation. Six smoke-test observations (three benign and three attack) received both
explanation types using the separate MLP smoke checkpoint, not the completed full MLP
checkpoint. The SHAP array had shape \((6,79)\). These settings and outputs are descriptive
only; they do not establish global importance, robustness or stability.

SHAP attribution values and LIME local-surrogate weights are method-specific. Global
aggregation across a sample is not interpreted as causal feature importance.

## 12. Adversarial Perturbation Methodology

The historical implementation transforms aggregate flow features using rules motivated by
payload padding and inter-packet delay. The grid carries forward the best valid result from
smaller budgets. Some derived features use approximations or preserve residuals, and some
flows remain unchanged when a valid candidate cannot be constructed.

The default `blocked` mode rejects execution through the attack runner. The `historical`
mode preserves the legacy experiment path. The explicitly selected `conservative_sensitivity`
mode uses a narrower padding-related policy for the corrected CIC-IDS2017 pilot. See
[the transformation methodology](05_attack.md) for the scope and constraints.

## 13. Explanation Stability Metrics

Let \(c_j\) and \(a_j\) be the signed clean and transformed SHAP attributions for feature
\(j\), each averaged across the ten matched explanation seeds. The primary metric is the mean
absolute attribution difference (MAAD), measured in raw-probability attribution units:

\[
\mathrm{MAAD}=\frac{1}{79}\sum_{j=1}^{79}|a_j-c_j|.
\]

Absolute L1 distance is the sum in the numerator and equals \(79\,\mathrm{MAAD}\), so it
provides no independent corroboration. Relative L1 divides that sum by
\(\max(\sum_j |c_j|,10^{-12})\). Absolute-attribution Spearman correlates the ranks of
\((|c_j|)\) and \((|a_j|)\) with average ranks for ties. Constant vectors yield an undefined
correlation. Top-20 Jaccard is the intersection size divided by the union size of the two
sets of 20 largest absolute attributions in the archived feature order and implementation.
No denominator floors, undefined Spearman values, or top-20 cutoff ties occurred in the
saved cohort.

Median difference is the threshold-crossing group median minus the changed-but-detected
group median. Cliff's delta is the number of cross-group pairs with a larger value for
the crossing flow minus the number with a smaller value, divided by all cross-group pairs.
Ties contribute zero to the numerator. Higher Spearman and Jaccard indicate greater similarity.

## 14. Experimental Setup

The established evaluation partitions are untouched by training and calibration except for
the explicitly shared validation use described above. The test set is evaluated only after
model/epoch selection. Report ROC-AUC, PR-AUC, Brier score, 15-bin fixed-width ECE, interpolated TPR at 1% FPR,
benign false-positive rate at threshold 0.5 and category-specific recall where the category
has enough test samples to support a descriptive estimate.

The completed full CIC-IDS2017 MLP run used 1,270,642 training, 267,435 validation and
274,132 test rows. Validation was used for early stopping and, after selecting the best
epoch, isotonic calibration, consistent with the existing baseline protocol. The test
partition was evaluated only after selection and calibration.

The completed full CSE-CIC-IDS2018 MLP run used 5,607,932 training, 1,167,746 validation
and 1,210,959 test rows (7,986,637 total). The complete training partition was used;
validation supported early stopping and post-selection isotonic calibration; test data was
reserved for final evaluation. The full run stopped at epoch 39 after selecting epoch 34.

An exact reproducibility rerun repeated the same partitions, code path, seed and training
configuration. It produced identical epoch-by-epoch BCE histories and identical checkpoint
and preprocessor SHA-256 hashes. This is evidence of deterministic repeatability in the
tested setup, not a third independent trial or cross-platform reproducibility; only seed 42
was tested.

The current local Windows interpreter and the separately reported compatibility environment
differ. The MLP preprocessors were serialized with scikit-learn 1.9.1; loading them with
the inspected system interpreter's scikit-learn 1.4.2 emitted version warnings. A local
SHAP MAPLE-import workaround was also reported. Full execution details and limitations are
in `reproducibility.md`.

### Phase 5 retrospective paired analysis

The source was the improved CIC-IDS2017 test partition of 274,132 flows and the 79-input
MLP. The selected pilot contained 24 initially detected malicious flows, two from each
of 12 categories. The four cumulative budgets were 0.10, 0.25, 0.50, and 1.00.
GradientExplainer used a fixed background of 512 observations and 100,000 integration
samples per run, with matched seeds 42–51. SHAP decomposed raw MLP probability.
A threshold crossing required an isotonic-calibrated score below 0.5 after transformation.

The observational unit is the flow. The budgets repeat conditions on the same flows, and
the matched seeds repeat the explanation calculation. The retrospective primary comparison
at epsilon 1.00 used four crossing and seven changed-but-detected observations. The
13 unchanged observations were consistency controls. The budget and MAAD were selected
after the pilot outcomes were known. The analysis used no significance tests, p-values,
or population confidence intervals.

## 15. Experimental Results

The historical project status reports calibrated XGBoost AUCs of 0.9988, 1.0000 and 0.9661
for CIC-IDS2017, CSE-CIC-IDS2018 and UNSW-NB15. A separately supplied historical report
gives calibrated AUCs of 0.99937 and 0.96395 for CIC-IDS2017 and UNSW-NB15, respectively;
the CSE-CIC-IDS2018 calibrated AUC was not supplied. Local model files confirm the best
iterations (283, 306 and 475) but do not resolve this metric discrepancy. These XGBoost
values remain version-unreconciled historical reports.

The project status reports 93 CIC-IDS2017, 197 CSE-CIC-IDS2018 and 1,002 UNSW-NB15
evasions at \(\epsilon=1.0\), among 60,083, 524,539 and 18,335 initially detected attacks,
respectively. These status-record results have not been independently rerun in this
documentation update.

The MLP smoke checkpoint reports raw/calibrated ROC-AUC of 0.9703/0.9755,
Brier score 0.0891/0.0374 and ECE 0.2340/0.0204 on its stratified 5,000-row sample test.
The completed full CIC-IDS2017 MLP baseline selected epoch 13 (best validation BCE
0.08116819488130779) and stopped at epoch 18. Table I reports its test metrics.

**Table I. Full CIC-IDS2017 MLP test metrics.**

| Metric | Raw | Isotonic calibrated |
|---|---:|---:|
| ROC-AUC | 0.9995144622 | 0.9994083069 |
| PR-AUC | 0.9988095222 | 0.9982143313 |
| Brier score | 0.0028689960 | 0.0031982549 |
| ECE | 0.0024555096 | 0.0077651668 |
| TPR@1% FPR | 0.9944286922 | 0.9943791927 |
| Benign FPR@0.5 | 0.0005705654 | 0.0003834948 |

These are completed-baseline results supported by the user-supplied execution output and
matching local checkpoint metadata, not an independently reproduced result. The full
configuration, partition sizes, raw and calibrated metrics, and remaining provenance gaps
are detailed in `experimental_results.md`.

For CIC-IDS2017, isotonic calibration produced trade-offs rather than a universal
improvement. It reduced benign FPR at 0.5 from 0.0005705654 to 0.0003834948, with nearly
unchanged TPR at 1% FPR, but increased Brier score from 0.0028689960 to 0.0031982549 and
ECE from 0.0024555096 to 0.0077651668. ROC-AUC and PR-AUC also decreased slightly.

The completed full CSE-CIC-IDS2018 Improved MLP baseline selected epoch 34 (best validation
BCE 0.0017749854158630768) and stopped at epoch 39. Its raw and isotonic-calibrated test
results appear in Table II.

**Table II. Full CSE-CIC-IDS2018 Improved MLP test metrics.**

| Metric | Raw | Isotonic calibrated |
|---|---:|---:|
| ROC-AUC | 0.9998328333 | 0.9996433201 |
| PR-AUC | 0.9998393043 | 0.9996211737 |
| Brier score | 0.0007066405 | 0.0005755883 |
| ECE | 0.0011599217 | 0.0003442207 |
| TPR@1% FPR | 0.9993081023 | 0.9993067597 |
| Benign FPR@0.5 | 0.0000611964 (0.00612%) | 0.0001325922 (0.01326%) |

Calibration improved Brier score by approximately 18.5% and ECE by 70.3%, but slightly
reduced ROC-AUC and PR-AUC, left TPR@1% FPR nearly unchanged, and increased benign FPR
at threshold 0.5. Calibration therefore did not improve every metric.

The actual CIC-IDS2018 test partition contains 686,315 benign rows and 524,644 attack
rows (about 43.32% attacks). At threshold 0.5, DoS Slowloris had 341 derived raw misses
among 1,274 examples, and Infiltration - NMAP Portscan had 427 among 7,732; together they
account for about 90% of the 852 derived raw attack misses. Isotonic calibration reduced
the estimated attack misses to 685, but estimated benign false positives increased from
about 42 to 91 among 686,315 benign examples. These counts are derived from checkpoint
recalls and observed category supports; prediction arrays and confusion matrices were not
available to verify them directly.

Infiltration - Dropbox Download had zero recall on all 13 test examples, an observed
detection failure on a very small sample rather than proof of general inability to detect
that class. Web Attack - SQL recall was 4/6 before and after calibration, also highly
uncertain. Category support and raw/calibrated recall and derived-miss details are in
`experimental_results.md`.

The fixed 0.5 threshold represents only one operating point, and calibration's trade-off
between missed attacks and benign false positives depends on operational costs. Overall
ROC-AUC measures ranking over thresholds; it does not alone establish detection effectiveness
at a selected threshold or under the test set's class prevalence. Rare-category uncertainty
and class-specific false negatives therefore remain important despite the near-perfect
aggregate AUC.

The deterministic CIC-IDS2018 rerun also matched the original run's full epoch-by-epoch
training and validation BCE histories, selected epoch 34 and stopped after epoch 39. Its
checkpoint and preprocessor are byte-identical to the original artifacts. This confirms
repeatability under the tested seed/setup, not an independent benchmark or validation of
explanation-instability detection. Hashes and the remaining cross-platform, source-revision,
dataset-checksum and environment-fingerprint limitations are recorded in
`reproducibility.md`.

The exceptionally high CIC-IDS2018 ROC-AUC and PR-AUC measure benchmark discrimination,
not adversarial robustness. `fwd_init_win_bytes` is included among the MLP's selected
features and was previously identified as a potentially strong capture/host-stack shortcut.
Feature ablation, leakage and partition-independence checks, and cross-capture validation
are needed to determine how much these results depend on dataset artifacts.

The six-observation SHAP/LIME test used the MLP smoke checkpoint, not the completed full
MLP checkpoint, and does not measure stability. No current result establishes explanation
instability as an evasion signal. The full MLP baseline's execution log has not been
archived, and source commits and dataset hash associations for the full MLP runs remain
unknown. Separately, the XGBoost metrics are version-unreconciled and the CIC-2018 data
audit has unresolved version conflicts.

The corrected 24-observation CIC-IDS2017 MLP sensitivity pilot observed 0, 0, 2 and 4
threshold crossings at epsilon 0.10, 0.25, 0.50 and 1.00. The mean calibrated scores were
0.853712, 0.853712, 0.842922, 0.804585 and 0.724782 for clean and the four respective
budgets. All 24 clean observations were correctly detected; the perturbed flows passed
validity and physical checks, and recomputed scores exactly matched search scores. These
cohort counts are not population evasion estimates. The sensitivity run does not establish
that explanation instability detects evasion.

A separate paired-SHAP computation was reconstructed and documented for the same cohort,
using raw MLP probability as the explained output and calibrated probability for evasion
scoring. It used ten matched explanation seeds and 100,000 integration samples per run. Mean
absolute ensemble completeness residuals ranged from 0.001931 to 0.002361 across the five
conditions. These are completeness diagnostics; no evaded-versus-non-evaded hypothesis test
or predictive utility evaluation has yet been completed. The run is not claimed to exactly
reproduce the unavailable historical SHAP generator.

The project status file also reports a development experiment in which SHAP instability
alone did not separate evaded flows from benign examples (AUC about 0.52); the analysis was
inconclusive because the development model was overconfident and the comparison groups
were not fully controlled. A later CIC-IDS2017 development analysis reports that instability
tracked attack-likeness rather than evasion specificity. Neither result establishes the
research hypothesis.

### Phase 5 exploratory statistical analysis

Table III describes group membership across budgets. Table IV and Fig. 1 summarize the
retrospective comparison at epsilon 1.00. Independent review accepted the supplied numerical
contrasts and their exploratory interpretation.

**Table III. Phase 5 pilot counts by budget.**

| Epsilon | Unchanged | Changed but detected | Crossed |
|---|---:|---:|---:|
| 0.10 | 24 | 0 | 0 |
| 0.25 | 22 | 2 | 0 |
| 0.50 | 21 | 1 | 2 |
| 1.00 | 13 | 7 | 4 |

**Table IV. Phase 5 descriptive comparisons at epsilon 1.00. Differences and Cliff's delta use crossed minus changed but detected.**

| Metric | Crossed median | Changed, detected median | Median difference | Cliff's delta |
|---|---:|---:|---:|---:|
| MAAD | 0.019207 | 0.002987 | +0.016220 | +1.000 |
| Absolute L1 | 1.517322 | 0.235939 | +1.281383 | +1.000 |
| Relative L1 | 0.497472 | 0.215613 | +0.281860 | +0.643 |
| Absolute-attribution Spearman | 0.894439 | 0.967821 | -0.073383 | -1.000 |
| Top-20 Jaccard | 0.818182 | 0.739130 | +0.079051 | +0.536 |

Each of the four threshold-crossing observations had higher MAAD than each of the seven
changed-but-detected observations, yielding 28 ordered comparisons and no ties. Those
comparisons involve 11 observational units. The observed ranges were 0.002469–0.011459 for changed-but-detected flows and
0.014599–0.022893 for crossing flows. The crossing-group median was approximately 6.43
times as large within this cohort.

![Individual MAAD by group at epsilon 1.00](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1/02_primary_maad.png)

**Fig. 1.** Individual MAAD at epsilon 1.00 in raw-probability attribution units. The
13 unchanged flows are controls. The primary contrast uses seven changed-but-detected
flows and four crossing flows.

All ten matched-seed contrasts retained Cliff's delta of +1.000. Median differences ranged
from +0.016125 to +0.016368. All eleven leave-one-observation-out contrasts also retained
delta +1.000. Omitting crossing observations individually gave median differences of
+0.012595 to +0.019845. Omitting changed-but-detected observations gave +0.016150 to
+0.016403. Unchanged-flow MAAD was zero at every budget. At epsilon 0.10 the
whole condition reused the clean explanations. These observed diagnostic ranges describe
sensitivity to the chosen seed or omitted flow within the pilot.

## 16. Ablation Studies

Pending: remove or control for the initial-window shortcut; compare stale/inconsistent
features with and without them; compare XGBoost and MLP; vary calibration; evaluate
score-only versus score-plus-explanation detectors; and test explainer randomness and
background/sample-size sensitivity. No ablation result is claimed here.

## 17. Discussion

### Capture, category, and clean score margin

The provenance audit matched all 24 pilot flows to unique interim records using exact
agreement on 83 processed features, label, and category. Capture day comes from the interim
record's source field. The interim and sidecar source sequences agree, but no independent
within-source row key verifies exact timestamp correspondence. The analysis uses capture day. The four crossing flows came from Thursday Web captures, with two Web Attack -
Brute Force and two Web Attack - XSS observations. The seven changed-but-detected flows
came from Tuesday SSH-Patator, Wednesday DoS Hulk and DoS GoldenEye, and Friday Botnet
captures. Capture day and category had no overlap between the comparison groups. The clean
calibrated margin above 0.5 was 0.162806 for every crossing flow and 0.369185–0.486256 for
the changed-but-detected flows (Fig. 2). These differences prevent attributing the MAAD
separation specifically to evasion.

[Fig. 2 vector PDF — clean calibrated margin and MAAD](../artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v2/06_margin_context.pdf)

**Fig. 2.** Clean isotonic-calibrated probability minus 0.5 versus MAAD at epsilon 1.00.
The groups comprise 13 unchanged, seven changed-but-detected, and four crossing flows.
Multiplicity labels mark exactly coincident observations at their original coordinates.
Nearby points may visually overlap.

### Raw score movement and attribution differences

For a seed-averaged attribution vector \(\phi\), let
\(r=p_{\mathrm{raw}}-b-\sum_j\phi_j\) be the completeness residual, with \(b\) the
common raw-probability background expectation. Define each \(\Delta\) as transformed
minus clean. Then
\[
\sum_j(\phi_{\mathrm{transformed},j}-\phi_{\mathrm{clean},j})
=\Delta p_{\mathrm{raw}}-\Delta r,
\]
so the triangle inequality gives
\[
79\,\mathrm{MAAD}\geq|\Delta p_{\mathrm{raw}}-\Delta r|
\geq\max(0,|\Delta p_{\mathrm{raw}}|-|\Delta r|).
\]
With a common SHAP background, the sum of signed attribution changes equals the raw
probability change minus the change in the completeness residual. Absolute attribution
differences can therefore reflect movement in the model score. Whether they add predictive
information beyond model scores remains unevaluated.

### Interpretation across metrics

The crossing group had greater absolute attribution differences and relative L1 changes,
and lower absolute-attribution Spearman similarity. Its top-20 Jaccard similarity was
higher. Attribution magnitude, rank order across all features, and membership in the
top-feature set measure different aspects of explanation stability.

Very high detection scores on CIC data require caution because labels may correlate with
capture day, host stack or other collection artefacts. A high attack score or attribution to a
feature is not proof of causal or generalizable detection. The observed `init_win_bytes`
association is especially important because the current padding/delay action does not change
it. Conversely, instability may reflect the model's decision boundary, perturbation
off-manifold effects or explainer randomness rather than evasion itself.

The CIC-IDS2018 MLP's near-perfect test discrimination is not evidence that the model is
robust to adversarial evasion. CIC-specific capture shortcuts, feature leakage, partition
independence and rare-category support require further checks. The current evidence supports
continuing the investigation, not treating explanations as an operational evasion detector.

## 18. Limitations and Threats to Validity

The analysis covers a selected pilot of 24 initially detected malicious flows across
12 categories, with four crossings at the largest budget. Equal allocation by category
does not represent category prevalence. Benign and initially missed flows were outside
the pilot. Capture day and category do not overlap across the primary outcome groups, and
clean calibrated score margins differ substantially. These factors restrict interpretation
even when the separation persists across matched seeds and leave-one-out calculations.

The primary metric and budget were selected retrospectively. Budgets and explanation seeds
repeat measurements on the same flows. The observed ranges describe the selected pilot,
and no independent predictive validation has been performed. A prospective, capture-aware
cohort with score-matched controls is needed to assess value beyond changes in model scores.

The experiments used aggregate flow summaries and selected derived-feature checks.
Packet-level validation and primary operator approval remain outstanding. The corrected
cohort's paired LIME comparison remains pending. The earlier full-model SHAP/LIME work
and separate six-flow smoke test provide explanation quality and functionality evidence.

The historical full MLP baselines have incomplete source, data-hash, and execution-log
provenance. Their validation partitions were used for early stopping and calibration. The
CIC-IDS2018 repeatability result applies to the tested configuration. Dataset version and
audit conflicts, rare-category support, capture shortcuts, and the local SHAP compatibility
modification remain documented limitations. See [the results ledger](experimental_results.md)
and [the reproducibility record](reproducibility.md).

## 19. Conclusion and Future Work

In the selected CIC-IDS2017 pilot, threshold-crossing observations exhibited larger
absolute SHAP attribution changes than changed observations that remained detected.
This descriptive separation persisted across matched explanation seeds and
leave-one-observation-out analyses. Capture provenance, category composition, and
initial calibrated score margins differed substantially between the groups, preventing
the separation from being attributed specifically to evasion.

Future work should select the metric and budget prospectively and evaluate a larger,
independently selected cohort with capture-aware splits, category and clean-score-margin
comparisons, and benign controls. Held-out evaluation should compare score-only,
explanation-only, and combined approaches and independently validate any detector. The
corrected-cohort LIME comparison, packet-level validation, cross-dataset analysis, and
stronger historical reproduction remain open. Both authors' approval is required before
submission.

Subsequent Phase 6 qualification identified 491 conservative prior-use
exclusions, including 24 historically checksum-bound positions. After these
exclusions, 273,641 test flows remained before further qualification. The
capture-linkage scan found 265,313 unique interim matches and 8,819 multiple
matches across the full test split before exclusions. Source day was verified for
the unique matches. Per-flow timestamps and sessions remained unverified. Each
malicious category occurred on a single source day. No approved, previously
unused archived pairs qualified for the independent prospective comparison.

The methodology was amended to study explanation quality on genuine original
flows. A guarded CPU diagnostic used six validation originals, two distinct
seeds and a same-seed replay with the frozen full CIC-IDS2017 MLP. For the
distinct seeds, median absolute SHAP completeness residual was 0.0161
probability units, with six of twelve runs exceeding 0.02. Median held-out
weighted LIME R² was 0.291 for continuous and 0.147 for discretized neighborhoods.
Median anchor errors were 0.054 and 0.396, respectively. Neither setting met the
joint criteria in any of twelve distinct runs per setting. Median between-seed
SHAP rank correlation was 0.866. The replay matched exactly for both methods.
The SHAP worker completed 18 calls in 4.43 seconds at 660 MiB peak working set.
The LIME worker completed 36 calls in 5.82 seconds at 668 MiB. These measurements concern small
development workloads. The validation rows came from the model-development
partition, the background was a small training reference, and the neighborhood
diagnostics do not establish why local fidelity was low.

CIC-IDS2018 Improved and UNSW-NB15 have compatible local split schemas and
model-specific checkpoints. Capture lineage, prior use and dataset-specific
explanation interfaces limit their use for independent replication. Held-out
original-flow explanation quality, operational incremental value on independent
captures and independent paired evasion validation remain future research.

## 20. References

[1] F. Pierazzi, F. Pendlebury, J. Cortellazzi, and L. Cavallaro, “Intriguing Properties of
Adversarial ML Attacks in the Problem Space,” *2020 IEEE Symposium on Security and
Privacy*, pp. 1332–1349, 2020. DOI:
[10.1109/SP40000.2020.00073](https://doi.org/10.1109/SP40000.2020.00073).

[2] S. M. Lundberg and S.-I. Lee, “A Unified Approach to Interpreting Model Predictions,”
*Advances in Neural Information Processing Systems 30*, 2017. [Official proceedings
page](https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html).

[3] M. T. Ribeiro, S. Singh, and C. Guestrin, “Why Should I Trust You? Explaining the
Predictions of Any Classifier,” *Proceedings of the 22nd ACM SIGKDD International
Conference on Knowledge Discovery and Data Mining*, pp. 1135–1144, 2016. DOI:
[10.1145/2939672.2939778](https://doi.org/10.1145/2939672.2939778).

[4] L. Liu, G. Engelen, T. Lynar, D. Essam, and W. Joosen, “Error Prevalence in NIDS
datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018,” *2022 IEEE Conference
on Communications and Network Security (CNS)*, pp. 254–262, 2022. [Official project
page and supplementary material](https://intrusion-detection.distrinet-research.be/CNS2022/).

[5] N. Moustafa and J. Slay, “UNSW-NB15 dataset,” UNSW Canberra. [Official dataset page,
including recommended publications](https://research.unsw.edu.au/projects/unsw-nb15-dataset).

[6] T. Chen and C. Guestrin, “XGBoost: A Scalable Tree Boosting System,” *Proceedings of
the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*,
pp. 785–794, 2016. DOI:
[10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785).

## Phase 8 local research application

The working prototype combines a TypeScript client with a localhost FastAPI
service and bounded Windows execution workers. On 32 allowlisted CIC-IDS2017
original test positions, the frozen full MLP exactly reproduced both archived
raw and calibrated scores and all threshold decisions. This measured software
parity on selected records. CIC-IDS2018 and UNSW-NB15 require separately bound
preprocessing and score references before inference is enabled.

Expected-gradients SHAP with 4,096 draws met the 0.02 absolute completeness
criterion in seven of twelve distinct attempts. Continuous LIME met both
fidelity criteria in zero of twelve attempts. Median held-out weighted R-squared
was 0.1239 and median absolute anchor error was 0.0391. Same-seed replays matched
exactly. The shared qualification worker took 8.625 seconds and peaked at
1,241.5 MiB working set. Both methods are experimental in the application.
Historical score exposure, incomplete case-level provenance and the small
selected cohort limit generalization. Independent capture-held-out evaluation
of incremental stability evidence remains open.

The [Phase 8 protocol](../docs/phase8_execution_protocol.md) records input
binding, thresholds, selection and resource limits. This manuscript remains a
working research draft pending author approval and venue formatting.

## Phase 9 bounded qualification work

A second checksum-bound software parity replay on 128 disjoint original
CIC-IDS2017 test positions reproduced the raw and calibrated reference scores
exactly. This replay used known historical scores and does not estimate
population accuracy or establish capture independence.

In a separate four-original validation development screen, 16,384-draw SHAP
met the frozen completeness threshold on six of eight and seven of eight
attempts at background sizes of 128 and 256. Empirical local ridge surrogates
trained and tested on separate pools of original reference records passed
one of eight and two of eight attempts at their respective bandwidths. The
surrogates are separate candidate methods. The existing SHAP and LIME
interfaces retain experimental status. The screen took 15.203 s wall time and
peaked at 1,326,161,920 bytes. No independent detector result or shared
deployment qualification was obtained. The acceptance criteria, numerical
records and dependency handoff are documented in the
[Phase 9 acceptance register](../docs/phase9_acceptance.md).

## Phase 10B SHAP remediation

The original-flow full MLP's raw probability wrapper reproduced its saved
scores. A controlled development comparison separated reference draws and
path integration contributions to the expected-gradients residual. The
finite-sampling effects were substantially larger than the float32 versus
float64 predictive difference. DeepExplainer required an explicit sigmoid
module to pass its built-in additivity check, and its fixed-reference output
was deterministic.

A frozen SHAP permutation configuration used 32 training originals sampled
from the full eligible training partition. Six separate test originals
passed all twelve distinct completeness evaluations, all six same-seed
replay comparisons and all six rank comparisons. Median between-seed
absolute-attribution Spearman was 0.933 and maximum absolute completeness
residual was 1.28e-12. The qualified application explains raw probability.
The isotonic calibrated score is displayed separately. The result is
conditional on an empirical reference and is restricted to numerical
qualification. It does not establish causal attributions, capture
independence or operational detection performance. LIME remains experimental.

See the [protocol and candidate results](../docs/phase10b_shap_qualification.md).

### Phase 10C empirical LIME follow-up

A locality-weighted LIME linear surrogate fitted on original training
flows achieved median held-out weighted R² of 0.801 on six previously
unexamined test originals. It passed 10 of 12 distinct attempts. Both
failures concerned anchor accuracy on one original, despite held-out R²
above 0.89 in both attempts. Median between-seed attribution Spearman was
0.966, and all six replays were exact. This result leaves empirical LIME
unqualified under the frozen thresholds. See the
[Phase 10C results](../docs/phase10c_lime_results.md).

### Phase 10C anchor-weighted empirical LIME

The follow-up increased the anchor's fitted weight to 25% of the total
while leaving the intercept free and holding the independent evaluation
kernel fixed. The selected variant passed 12/12 development checks,
12/12 checks on untouched validation originals, and 12/12 checks on a
fresh test cohort. Median test held-out weighted R² was 0.857, median
anchor error was 0.00726, and median rank correlation was 0.949.
The anchor error is in-sample, while held-out fidelity describes
predictive agreement within the empirical neighborhood.
[Follow-up results](../docs/phase10c_followup_v1_results.md).


Final independent review approved the anchor-weighted empirical variant
for the fixed model and guarded localhost workflow. Increasing anchor
weight reduced median effective fitting sample size from 2,146 to 15.93
in the development comparison. Held-out effective sample size was
unchanged because evaluation retained the same weights. Capture-held-out
generalization and operational detector effectiveness remain open.
[Independent review record](../docs/phase10_acceptance.md).


## Phase 10D operational validation

In a separate descriptive diagnostic of 274,132 historical CIC-IDS2017 predictions, raw score margin recovered 515 of 878 benchmark disagreements at a 1% review budget, versus 232 for calibrated margin and 12 for fixed random ranking. The prior exposure and capture dependence limit inference. Independently adjudicated evasion labels were unavailable. [Protocol and results](../docs/phase10d_operational_validation_report.md).


## Phase 10D adaptive follow-up

The adaptive follow-up specifies a capture-held-out prediction-review study with independent intrusion labels and fixed review budgets. It adds a separate intake for independently confirmed evasion. Neither task has an eligible independent cohort. [Follow-up evidence](../docs/phase10d_followup_results.md).


## Phase 10D dataset-native alternative

A dataset-native feasibility audit found 28 published IoT-23 v2 capture files. The 20 malware-scenario files used one device family and the eight benign-scenario files represented three disjoint device families, one split into six files. These scenario metadata do not determine flow-level error rates. No model was fitted or evaluated. [Dataset-native evidence](../docs/phase10d_native_model_results.md).


## Phase 10D executed dataset eligibility

An executed IoT-23 v1 flow audit counted 1,211,383 records across ten complete published tables. Eight infected-device scenarios contained both labels, four met the prespecified support minimum, and seven independent groups were required. The native benchmark stopped before fitting. Published flow labels and evasion incident adjudication remain separate. [Executed benchmark evidence](../docs/phase10d_executed_benchmark_results.md).
## Phase 10D benchmark feasibility addendum

The licensed IoT-23 v1 expansion audited 30,423,390 original flows
across 15 selected publisher tables. Nine captures satisfied initial
class support. Collection context and a conditional host linkage
yielded upper bounds of seven and six groups respectively, with zero
verified independent groups. The data support an audit of class
support and provenance in the selected laboratory captures. Held-out
classification, calibration, explanation fidelity and prospective
review performance were not estimated. Independently adjudicated
evasion outcomes and comparable controls remain unavailable for
operational evaluation. [Phase 10D disposition](../docs/PHASE10D_FINAL_DISPOSITION.md).

## Phase 10D provenance and alternative-dataset update

A metadata-only review of the checksum-verified [IoT-23 v1 capture READMEs](https://www.stratosphereips.org/datasets-iot23)
found that scenarios 34 and 60 share publisher origin-device ID RPi02
(written RPi-02 in capture 60),
strongly supporting shared-device reuse although ID stability remains
unconfirmed by the custodian.
Scenarios 34/35 and 48/49 identify different origin devices, although each
pair has overlapping flow times on the same date and gateway and remains
grouped as a shared collection context pending session records. Four other
candidate READMEs do not identify a stable origin device. The prior audit's
seven-context upper bound therefore falls to six under a conservative
34/60 device link; no group meets the full independent device/session gate. The
30,423,390-flow audit was not repeated, and no partition or model was fit.

TON_IoT is a possible source for a separate dataset-native intrusion
classification study. Published descriptions of its network train/test
table report 461,043 flows, including 300,000 benign and 161,043 malicious
records ([dataset study](https://www.mdpi.com/1424-8220/22/15/5690)). The
available records do not establish the seven independent capture/session groups or their
per-class support required by the current protocol. Its labels are
testbed intrusion/event labels, not independent adjudications of deliberate
evasion. The exact release, duplicate structure, prior use and differing
reuse-rights statements also need resolution: [UNSW's page](https://research.unsw.edu.au/projects/toniot-datasets)
grants academic use with citation, while the [Research Data Australia
record](https://researchdata.edu.au/new-generations-internet-toniot-datasets/1957406)
lists GPL-3.0 rights. No TON_IoT flow table was
downloaded or evaluated. [Phase 10D feasibility and request draft](../docs/phase10d_public_dataset_alternatives_assessment.md).

## Phase 10D evidence search update — 24 December 2026

The evidence search found no newly eligible benchmark or operational evasion cohort. Fully verified independent evaluation groups remain 0; the IoT-23 candidate upper bound remains six against the unchanged seven-group requirement. CTU-13 reuses host identities across scenarios; CTU-IDSEVAL-6 has only six captures; CICIoT2023 and TON_IoT do not publicly establish the required row-to-group keys. CIC IoT-DIAD 2024 is a promising metadata lead because it publishes device-labeled packet data and a separate flow table, but its flow-to-device/session crosswalk and per-group class support are not established; no registered download was attempted. Public DARPA E5 labels a lab engagement, LANL publishes linked host/network telemetry without the required adjudicated concealment endpoint, and other incident/IDS labels do not satisfy the operational evasion definition. No datasets were acquired and no model outcomes were opened. Details and verified source links: [Phase 10D evidence resolution](../docs/phase10d_evidence_resolution_2026-12-24.md).
