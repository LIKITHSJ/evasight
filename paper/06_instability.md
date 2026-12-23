# 6. Does explanation instability reveal evasion?

Draft for XGBoost on all three datasets. The MLP and LIME are not covered yet.

## Setup

We take every attack flow that a calibrated XGBoost detector caught (score at least 0.5) and that falls below 0.5 after the padding and delay attack at ε = 1.0. This gives 1,530, 1,285 and 1,646 evaded flows for three training seeds. We compare them with benign flows that pass the detector and with missed attacks, which are unmodified attack flows the detector does not catch.

A defender sees only the flow that arrives. We therefore measure instability on that flow alone: we add 5% multiplicative noise to its numeric features 20 times, compute exact TreeSHAP values each time, and record how far they move from the original values (relative L1 distance, rank correlation and top-10 overlap). The score's own movement under the same noise is recorded too, because it needs no explanation.

The primary measure was fixed before the runs: the gain in cross-fitted AUC, evaded against benign, from adding instability to the score and its jitter. The checks in the second table were added after we saw the first result.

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
| Missed vs benign | instability | +0.012 (-0.002 to 0.027) | +0.017 (0.005 to 0.029) | +0.026 (0.010 to 0.042) |
| Evaded vs missed | instability | -0.006 (-0.053 to 0.024) | +0.019 (-0.043 to 0.088) | +0.089 (0.015 to 0.158) |
| Evaded vs benign | size of the SHAP values | +0.034 (0.008 to 0.063) | +0.028 (0.010 to 0.050) | +0.050 (0.018 to 0.085) |
| Evaded vs benign | the 40 input features | +0.073 (0.024 to 0.131) | +0.068 (0.024 to 0.122) | +0.095 (0.036 to 0.161) |

Three things follow. First, the gain shrinks to about 0.01 to 0.03 and its interval includes zero for two of the three seeds. Second, attacks that were never modified show a gain of the same size, so most of what remains is a sign of attack traffic, not of evasion. Only seed 2 separates evaded from missed attacks. Third, a classifier trained on the input features does much better without any explanation. At a false-positive rate of 1% it finds 78 to 81% of the evaded flows. The score alone finds 6 to 11%, and adding instability gives 8 to 10%.

Drift against the clean flow is no better. It follows the change in the model's margin (Spearman correlation 0.90 to 0.92), as the additivity of SHAP values suggests, and at an equal change of margin evaded flows do not drift more than flows that stay detected (AUC 0.48 for all seeds).

## CIC datasets

CIC-IDS2017 and CSE-CIC-IDS2018 have only 93 and 197 evaded flows at ε = 1.0, with one model each, so they can support the UNSW-NB15 result but not replace it.

Instability adds nothing against benign flows (gain +0.001 and 0.000), because the score alone already separates evaded from benign flows (AUC 0.999 and 1.000). At the same score, evaded flows have less stable explanations than benign flows (AUC of relative instability 0.89 with 21 pairs and 0.86 with 192 pairs). This is the opposite direction to UNSW-NB15, and the jitter of the score shows it equally well (0.87 and 0.88).

Compared with missed attacks at the same score, evaded flows first looked much more stable (0.28 and 0.29). The two groups contain different attacks: in CSE-CIC-IDS2018, 176 of the 197 evaded flows are NMAP port scans, against 5 of the 105 missed attacks. When we also match the attack class, the difference in CIC-IDS2017 disappears (0.52, interval 0.42 to 0.63, 34 pairs). In that comparison the rank measure is higher for evaded flows (0.64, 0.55 to 0.74), but so is the jitter of the score (0.72, 0.62 to 0.83), and the scores themselves are not perfectly matched (0.43). CSE-CIC-IDS2018 leaves 8 matched pairs, too few to test.

## Limits

The second classifiers, including the one on input features, are trained on flows from the same attack and the same testbed, whose features carry known shortcuts, so their results are not an estimate of field performance. There are about 210 to 270 distinct groups of evaded flows per seed. About 70% of evaded flows are Fuzzers. The noise level was not varied.
