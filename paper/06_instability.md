# 6. Does explanation instability reveal evasion?

Draft. XGBoost on all three datasets, MLP on UNSW-NB15. LIME is not covered yet.

## Setup

We take every attack flow that a calibrated XGBoost detector caught (score at least 0.5) and that falls below 0.5 after the padding and delay attack at ε = 1.0. This gives 1,530, 1,285 and 1,646 evaded flows for three training seeds. We compare them with benign flows that pass the detector and with missed attacks, which are unmodified attack flows the detector does not catch.

A defender sees only the flow that arrives. We therefore measure instability on that flow alone: we add 5% multiplicative noise to its numeric features 20 times, compute exact TreeSHAP values each time, and record how far they move from the original values (relative L1 distance, rank correlation and top-10 overlap). The score's own movement under the same noise is recorded too, because it needs no explanation.

The planned measure was fixed before the runs: the gain in cross-fitted AUC, evaded against benign, from adding instability to the score and its jitter. The checks in the second table were added after we saw the first result.

Our conclusion rests on one measure: this gain with near-copies kept together and the threshold chosen at a false-positive rate of 1% on validation, for the six UNSW-NB15 models. The plan for that run was written after the results at a threshold of 0.5 and before the run itself, but we singled out this measure as the main one only afterwards. Everything else is a check or a description. We do not correct for multiple comparisons. A correction would only widen the intervals, which cannot turn a missing gain into a clear one, but it does mean that single positive intervals among the many checks should not be read as findings.

SHAP values, the jitter of the score and the matching all use the margin, the model output before calibration, while the threshold applies to the calibrated score. The calibrated score is a non-decreasing function of the margin, so a comparison that includes the margin already contains what the calibrated score can offer.

## Result of the planned test

| Seed | Score and jitter | With instability | Gain (95% interval) |
|---|---|---|---|
| 0 | 0.925 | 0.958 | +0.033 (0.029 to 0.038) |
| 1 | 0.927 | 0.955 | +0.027 (0.023 to 0.031) |
| 2 | 0.909 | 0.957 | +0.049 (0.044 to 0.054) |

Taken alone, this looks like a clear gain. The direction is the opposite of what we expected: at the same score, evaded flows have more stable explanations than benign flows (AUC of relative instability 0.33, 0.31 and 0.30, where 0.5 means no difference).

## Checks

The planned test has two weaknesses. It treats flows as independent, but the 1,530 evaded flows of seed 0 share only 243 distinct combinations of the features the attack does not touch, so near-copies can sit in both training and test folds and the intervals are too narrow. It also uses the absolute and the relative L1 distance together, and their ratio is the total size of the SHAP values, which is not instability. We repeated the test with whole groups of near-copies kept in one fold, a bootstrap over groups, and the absolute distance left out. We did not separate the effects of these changes.

Gain in AUC over the score and its jitter, with 95% intervals:

| Comparison | Added to the score | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|---|
| Evaded vs benign | instability | +0.011 (-0.012 to 0.032) | +0.008 (-0.014 to 0.028) | +0.029 (0.004 to 0.058) |
| Missed vs benign | instability | +0.012 (0.000 to 0.024) | +0.018 (0.004 to 0.033) | +0.028 (0.012 to 0.043) |
| Evaded vs missed | instability | +0.006 (-0.039 to 0.041) | +0.016 (-0.056 to 0.086) | +0.090 (0.007 to 0.168) |
| Evaded vs benign | size of the SHAP values | +0.034 (0.008 to 0.063) | +0.028 (0.010 to 0.050) | +0.050 (0.018 to 0.085) |
| Evaded vs benign | the 40 input features | +0.073 (0.024 to 0.131) | +0.068 (0.024 to 0.122) | +0.095 (0.036 to 0.161) |

Three things follow. First, the gain shrinks to about 0.01 to 0.03 and its interval includes zero for two of the three seeds. Second, attacks that were never modified show a gain of the same size, so most of what remains is a sign of attack traffic, not of evasion. Only seed 2 separates evaded from missed attacks. Third, a classifier trained on the input features does much better without any explanation. At a false-positive rate of 1% it finds 78 to 81% of the evaded flows. The score alone finds 6 to 11%, and adding instability gives 8 to 10%.

Drift against the clean flow is no better. It follows the change in the model's margin (Spearman correlation 0.90 to 0.92), as the additivity of SHAP values suggests, and at an equal change of margin evaded flows do not drift more than flows that stay detected (AUC 0.48 for all seeds).

## CIC datasets

CIC-IDS2017 and CSE-CIC-IDS2018 have only 93 and 197 evaded flows at ε = 1.0, with one model each, so they can support the UNSW-NB15 result but not replace it.

Instability adds nothing against benign flows (gain +0.001 and 0.000), because the score alone already separates evaded from benign flows (AUC 0.999 and 1.000). With near-copies kept together the gain is 0.000 for both. At the same score, evaded flows have less stable explanations than benign flows (AUC of relative instability 0.89 with 21 pairs and 0.86 with 192 pairs). This is the opposite direction to UNSW-NB15, and the jitter of the score shows it equally well (0.87 and 0.88).

Compared with missed attacks at the same score, evaded flows first looked much more stable (0.28 and 0.29). The two groups contain different attacks: in CSE-CIC-IDS2018, 176 of the 197 evaded flows are NMAP port scans, against 5 of the 105 missed attacks. When we also match the attack class, the difference in CIC-IDS2017 disappears (0.49, interval 0.38 to 0.61, 34 pairs). In that comparison the rank measure is higher for evaded flows (0.63, 0.54 to 0.73), but so is the jitter of the score (0.65, 0.55 to 0.75), and the scores themselves are not perfectly matched (0.43). The 34 pairs come from only 12 and 10 groups of near-copies. CSE-CIC-IDS2018 leaves 8 matched pairs, too few to test.

## MLP on UNSW-NB15

We trained the MLP with three seeds (calibrated test AUC 0.953, 0.950 and 0.954; training reached the limit of 50 epochs) and attacked it in the same way. SHAP values come from DeepSHAP with 64 training rows as reference. It involves no sampling, so its own noise cannot appear as instability. On 40 flows its ranking agrees with sampled Shapley values (median correlation 0.94 to 0.96, median relative difference 16 to 19%).

The attack rarely succeeds: 50, 106 and 59 flows evade at ε = 1.0 (0.27, 0.58 and 0.32% of detected attacks), against 7 to 9% for XGBoost. These flows fall into only 9, 43 and 21 groups of near-copies, so the test is weak.

| | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| Gain from instability, evaded vs benign, groups kept together | +0.025 (-0.013 to 0.053) | +0.025 (0.005 to 0.053) | 0.000 (-0.017 to 0.019) |
| Gain from instability, evaded vs missed, groups kept together | +0.073 (0.009 to 0.186) | +0.119 (0.049 to 0.169) | -0.001 (-0.034 to 0.041) |
| Relative instability, evaded vs benign, same score | 0.77 | 0.76 | 0.68 |
| Relative instability, evaded vs missed, same class and score | 0.65 (0.55 to 0.75) | 0.62 (0.55 to 0.69) | 0.62 (0.51 to 0.71) |

Here evaded flows are less stable than benign flows, the opposite of XGBoost on the same data. They also look slightly less stable than missed attacks of the same class and score in all three seeds. This is the one place where instability appears to separate evasion from ordinary missed attacks, in two of three seeds. The evidence is thin. The intervals in the last row treat pairs as independent and are too narrow given the number of groups, the matched scores differ slightly (0.54 to 0.55), and the gain for seed 0 fell to +0.025 (-0.078 to 0.058) when all missed attacks were used instead of a sample. We regard the MLP result at this threshold as inconclusive, and it does not hold at the threshold below, where 12 to 21 times as many flows evade.

## A realistic threshold

At a threshold of 0.5 both detectors flag 21 to 31% of benign flows, which no operator would accept. We therefore repeated the analysis with the threshold set to a false-positive rate of 1% on the validation split. We wrote down this plan before the run. The attacked flows are the same, because the attack minimises the score and does not depend on the threshold. On the test split the false-positive rate is higher than intended, 4.1 to 5.5%, because the official test set differs from the training set.

| Model | Recall | Detected attacks that evade | Gain from instability, evaded vs benign | Gain from instability, evaded vs missed |
|---|---|---|---|---|
| XGBoost, seed 0 | 81.7% | 3,256 (21.0%) | +0.013 (-0.024 to 0.053) | +0.039 (-0.101 to 0.136) |
| XGBoost, seed 1 | 81.2% | 2,940 (19.1%) | -0.001 (-0.040 to 0.031) | +0.037 (-0.090 to 0.112) |
| XGBoost, seed 2 | 80.6% | 3,514 (23.0%) | +0.014 (-0.034 to 0.057) | +0.054 (-0.088 to 0.164) |
| MLP, seed 0 | 73.6% | 1,073 (7.7%) | 0.000 (-0.001 to 0.000) | -0.001 (-0.004 to 0.002) |
| MLP, seed 1 | 71.3% | 1,237 (9.1%) | 0.000 (-0.001 to 0.002) | 0.000 (-0.004 to 0.003) |
| MLP, seed 2 | 73.3% | 890 (6.4%) | 0.000 (-0.001 to 0.001) | -0.001 (-0.004 to 0.001) |

Groups of near-copies are kept together, as in the checks above. No model shows a clear gain in either comparison. The two model types tell us different things. For the MLP the intervals are tight, but the score and its jitter already separate evaded from benign flows (AUC 0.987 to 0.989), so little could be added. For XGBoost there is room (AUC 0.90 to 0.91), but the intervals are wide and a gain of up to about 0.05 cannot be ruled out.

The planned test without groups would again have reported a clear gain for XGBoost (+0.038, +0.030 and +0.039, all intervals above zero). This shows how much the conclusion depends on treating near-copies as independent.

At the same class and score, evaded XGBoost flows are slightly more stable than missed attacks (AUC of relative instability 0.45, 0.45 and 0.42) and evaded MLP flows are slightly less stable or no different (0.55, 0.60 and 0.52). The effects are small and point in opposite directions. The scores of the MLP pairs are not perfectly matched (0.51 to 0.54). We do not use the simpler score matching for the MLP here, because it left clear differences in score (0.68 to 0.74).

A classifier on the 40 input features again does best. At a false-positive rate of 1% it finds 62 to 71% of the flows that evade XGBoost (8 to 13% with the score and its jitter) and 81 to 83% of those that evade the MLP (60 to 73%).

The MLP remains harder to evade than XGBoost, but the gap depends on the threshold: 0.3 to 0.6% against 7 to 9% at a threshold of 0.5, and 6 to 9% against 19 to 23% here. The MLP also detects fewer attacks at this operating point.

## Limits

The second classifiers, including the one on input features, are trained on flows from the same attack and the same testbed, whose features carry known shortcuts, so their results are not an estimate of field performance. At a threshold of 0.5 there are about 210 to 270 distinct groups of evaded XGBoost flows per seed, and about 70% of these flows are Fuzzers. At the 1% threshold there are 290 to 650 groups per model. All seeds share one test set, so they are not independent samples of traffic. The noise level was not varied.

A few comparisons use a random sample of missed attacks, and the noise added to a flow depends on its position in the sample. Repeating them moved the gains against missed attacks by up to 0.012 for XGBoost and up to 0.05 for the MLP at a threshold of 0.5, and the class-matched AUCs of the 34 CIC-IDS2017 pairs by up to 0.08. The gains against benign flows on UNSW-NB15 did not move.

Result files, checksums of the models, splits and attacked flows, and the software versions are in `results/instability/`.
