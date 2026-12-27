# Does Explanation Instability Reveal Evasion of a Network Intrusion Detector?

**Authors and order: to be agreed by both authors before submission.**

## Abstract

Explanations such as SHAP can be shown next to the alerts of a machine-learning intrusion detector. If an attacker changes a flow just enough to avoid an alert, the explanation of that flow might become unstable, and this could warn a defender. We test whether explanation instability says anything that the detector's score does not. We attack XGBoost and neural-network detectors on three public flow datasets by simulating packet padding and delay at the level of flow features. We then measure instability on the received flow alone, because a defender never sees the original. A first analysis, planned in advance, found a clear gain on UNSW-NB15: AUC rose by 0.027 to 0.049 for three XGBoost models. The gain did not survive closer checks. When near-identical flows were kept together and the threshold was set for a 1% false-positive rate on validation data, none of six UNSW-NB15 models showed a clear gain. The three neural networks left almost nothing to gain, and for XGBoost a gain of up to about 0.05 cannot be ruled out. Attacks that were never modified showed gains of a similar size at the default threshold, and a simple classifier on the input features did far better. A rerun on another computer led to the same conclusion. On these datasets, explanation instability is not a useful sign of evasion once the score is known. The study is retrospective, uses testbed traffic and does not replay modified packets.

**Keywords:** network intrusion detection, adversarial evasion, explainable machine learning, SHAP, explanation stability, evaluation pitfalls

## 1. Introduction

Flow-based intrusion detectors classify traffic from summary statistics such as packet counts, sizes and timings. An explanation can be shown with each alert, so that an analyst can see which features drove the decision. An attacker who pads packets or delays them can sometimes push a malicious flow below the alert threshold. It is tempting to hope that the explanation gives such a flow away. A flow that was pushed across a decision boundary may sit in a region where small changes alter the explanation a lot.

That hope is hard to test fairly. An explanation is computed from the model, so it moves when the score moves. A change in the explanation is only useful if it says something the score does not. A defender also sees only the flow that arrives, so a comparison with the original flow is not available in practice. Finally, public intrusion datasets contain many near-identical flows, which can make a weak signal look strong.

We ask one question: **once the detector's score is known, does the instability of the explanation help to recognise a flow that has been modified to evade detection?**

Our contributions are:

1. A test of explanation instability that uses only the received flow, with the score and the score's own sensitivity to noise as the baseline.
2. Results for eight detectors on three datasets, at the default threshold and, for UNSW-NB15, at a stricter one.
3. A worked example of a positive result that disappears under grouping, a stricter threshold and a control group of unmodified attacks.
4. A rerun of the full analysis on a second platform, and a small case study that shows why an earlier pilot looked promising.

The answer is largely negative. We report it with the checks that produced it, because the first analysis on its own would have supported the opposite conclusion.

## 2. Related work

**Adversarial examples in the problem space.** Pierazzi et al. [1] separate attacks that change a feature vector from attacks that change a real object and let the features follow. We borrow this view: padding and delay are the actions, and the flow statistics are their consequences. We simulate these consequences and do not replay packets.

**Explanation methods.** SHAP [2] assigns each feature a contribution to one prediction. For tree ensembles it can be computed exactly [12]. LIME [3] fits a simple local model around one prediction. The two outputs have different meanings and we do not compare their sizes.

**Explanations as a sign of evasion.** Fidel et al. [7] train a detector on SHAP values of a neural network to recognise adversarial images. Maseno et al. [8] measure how SHAP attributions drift between original and perturbed inputs of recurrent intrusion detectors, and report that drift is a useful, though imperfect, extra signal of an attack. We measure instability on the received flow alone, because the original is not available to a defender. Gopal and Chandanala [9] compare the drift of TreeSHAP under constrained and unconstrained attacks and find that it closely follows the change in the model output. Amisi Fataki and Kasengedia Motumbe [10] study the stability and manipulability of SHAP and LIME on the same three datasets, with an attacker who changes the explanation while the alert is still raised. Our attacker suppresses the alert.

**Dataset quality.** Liu et al. [4] document errors in CIC-IDS2017 and CSE-CIC-IDS2018 and provide improved versions, which we use. Sarhan et al. [11] report that a single time-to-live feature nearly matches the full feature set on UNSW-NB15. Such shortcuts limit what any result on these datasets says about real networks.

**Public data with deliberate evasion.** Two public datasets contain attacks that were modified on purpose. ASNM [13] has real exploits run in a virtual laboratory network, with tunnelling or altered packet behaviour (87 and 478 obfuscated attack connections in two sets). They target a small number of vulnerable services, are described by the authors' own connection features, and are labelled by the obfuscation applied, not by whether each connection evaded a detector. DReLAB [14] has botnet flows that were confirmed to evade the authors' detectors, and includes the original flows. The changes were made to flow features, as in our own attack, and not to packets. Neither gives us confirmed evasion in real traffic from several independent devices or sessions, so we did not use them for validation.

## 3. Threat model

The attacker sends malicious traffic at test time and wants it to be labelled benign. The attacker can query the detector's score but does not read its parameters or gradients. The training data is not poisoned.

The attacker controls only their own packets and has two actions. **Padding** adds bytes to packets that carry data. **Delay** increases every gap between the attacker's packets. A budget ε limits both in proportion to the flow itself: padding adds at most ε times the mean payload, and delay adds at most ε times the mean gap. We use ε = 0.1, 0.25, 0.5 and 1.0, and report ε = 1.0. The attacker cannot add or remove packets, change flags, ports or protocol, or alter the victim's traffic.

An **evasion** is an attack flow that the detector caught before the change and does not catch after it. Attacks that the detector already missed are not evasions. We use them as a control group.

Having access to scores is a strong assumption in favour of the attacker. We do not consider an attacker who knows about an instability-based defence and adapts to it.

## 4. Data and detectors

**Table 1. Data partitions and detectors at a threshold of 0.5, on the test partition.**

<!-- table:detectors -->
| Dataset | Detector | Train / validation / test rows | Features | AUC | FPR | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CIC-IDS2017 | XGBoost | 1,270,642 / 267,435 / 274,132 | 79 | 0.9988 | 0.002% | 99.63% |
| CSE-CIC-IDS2018 | XGBoost | 5,607,932 / 1,167,746 / 1,210,959 | 79 | 1.0000 | 0.008% | 99.98% |
| UNSW-NB15 | XGBoost, seed 0 | 85,649 / 14,981 / 52,640 | 40 | 0.9646 | 21.4% | 95.0% |
| UNSW-NB15 | XGBoost, seed 1 | 85,649 / 14,981 / 52,640 | 40 | 0.9652 | 23.4% | 95.9% |
| UNSW-NB15 | XGBoost, seed 2 | 85,649 / 14,981 / 52,640 | 40 | 0.9642 | 22.1% | 95.3% |
| UNSW-NB15 | MLP, seed 0 | 85,649 / 14,981 / 52,640 | 40 | 0.9526 | 29.5% | 96.5% |
| UNSW-NB15 | MLP, seed 1 | 85,649 / 14,981 / 52,640 | 40 | 0.9503 | 31.4% | 96.8% |
| UNSW-NB15 | MLP, seed 2 | 85,649 / 14,981 / 52,640 | 40 | 0.9537 | 28.4% | 95.9% |

<!-- /table -->

*False-positive rate and recall use calibrated scores. FPR: share of benign flows flagged.*

We use the improved releases of CIC-IDS2017 and CSE-CIC-IDS2018 [4] and the official UNSW-NB15 training and test sets [5]. The two CIC datasets are divided into training, validation and test blocks by time within each class. UNSW-NB15 keeps its official test set, and validation rows come from its training set. Feature vectors with conflicting labels are removed, and no identical vector appears in two partitions.

The main detector is XGBoost [6], with scores calibrated by isotonic regression on the validation partition. UNSW-NB15 is the main test bed because it is the only dataset with enough evasions, and we train three XGBoost models with different seeds on it. We also train a neural network (multilayer perceptron, MLP) on UNSW-NB15 with three seeds. For the MLP, the validation partition was used to select the best epoch and to calibrate. Early stopping never triggered: all three models ran for the full limit of 50 epochs, and the best epochs were 50, 49 and 50.

Very high scores on the CIC datasets should be read with care. For example, the initial TCP window size carries about 40% of the XGBoost gain on CSE-CIC-IDS2018, which suggests that the model partly recognises the attacker's machine. At a threshold of 0.5 the UNSW-NB15 detectors flag 21% to 31% of benign flows, which no operator would accept. This is why we repeat the analysis at a stricter threshold.

## 5. Method

### 5.1 Attack

For each attack flow we try five levels of padding and five of delay, 25 combinations in all, and keep the valid candidate with the lowest score. Results are cumulative over budgets. Features that depend on packet size or timing are recalculated from their definitions where these hold on real data, with documented approximations for the rest. A candidate is accepted only if it breaks no validity rule that the original flow satisfied. The rules cover totals and means, packet-size limits and flow-meter timeouts, and were calibrated on clean training traffic. If a flow cannot be kept consistent, it is left unchanged.

These checks work on aggregate features. They do not prove that a real packet sequence would produce the same flow record.

### 5.2 Instability of the received flow

For each received flow we add 5% multiplicative noise to its numeric features 20 times and explain each noisy copy. For XGBoost we use exact TreeSHAP values. For the MLP we use DeepSHAP [2] with 64 training rows as reference, which involves no sampling. Both explain the model output before calibration, which we call the margin.

We summarise how far the copies move from the original explanation in three ways: relative L1 distance, rank correlation of absolute values, and overlap of the ten largest features. We also record how much the margin itself moves under the same noise. We call this the jitter of the score. It needs no explanation, so it belongs in the baseline.

### 5.3 Test

We train a small gradient-boosted classifier to separate evaded flows from benign flows that pass the detector, using five-fold cross-fitting. We compare two sets of inputs: the margin and its jitter, and the same two plus instability. The difference in AUC is the **gain from instability**. If it is close to zero, instability says nothing useful beyond the score.

This measure was fixed before the first run. After seeing the first result we added four checks:

1. **Near-copies kept together.** Many flows agree on every feature that the attack does not touch. We place each such group in one fold and resample whole groups when computing intervals.
2. **Instability only.** The first version used both absolute and relative L1 distance. Together they reveal the total size of the SHAP values, which is not instability. The grouped analysis leaves the absolute distance out and tests size separately.
3. **Control group.** We repeat the comparison with missed attacks that were never modified. A signal of evasion should be absent there.
4. **Other information.** We compare with a classifier that sees the input features.

**Main measure.** Our conclusion rests on the gain in the grouped analysis with the threshold set for a 1% false-positive rate on validation data, for the six UNSW-NB15 models. The plan for this run was written after the results at 0.5 and before the run. We chose it as the main measure only afterwards. All other comparisons are checks or descriptions, and we do not correct for multiple comparisons.

Intervals are 95% bootstrap intervals over 300 resamples of the grouped flows. The classifiers are not retrained in each resample, so the intervals do not include that source of variation.

## 6. Results

### 6.1 The first analysis shows a gain

At a threshold of 0.5, adding instability raised the AUC for all three UNSW-NB15 XGBoost models (Table 2). None of the intervals includes zero.

**Table 2. First analysis: evaded against benign flows, UNSW-NB15, threshold 0.5, flows treated as independent.**

<!-- table:first -->
| Model | Evaded flows | AUC, margin and jitter | AUC, with instability | Gain (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| XGBoost, seed 0 | 1,530 | 0.925 | 0.958 | +0.033 (+0.029 to +0.038) |
| XGBoost, seed 1 | 1,285 | 0.927 | 0.955 | +0.027 (+0.023 to +0.031) |
| XGBoost, seed 2 | 1,646 | 0.909 | 0.957 | +0.049 (+0.044 to +0.054) |

<!-- /table -->

The direction was unexpected. At the same margin, evaded XGBoost flows had *more stable* explanations than benign flows. The AUC of relative instability was 0.33, 0.31 and 0.30, where 0.5 means no difference.

### 6.2 The gain shrinks when near-copies are kept together

The 1,530 evaded flows of seed 0 fall into only 243 groups of near-copies. With whole groups in one fold and the absolute distance left out, the gain for XGBoost fell to 0.011, 0.008 and 0.029, and two of the three intervals include zero (Table 3). We changed both things at once and did not separate their effects.

**Table 3. Gain in AUC over the margin and its jitter, UNSW-NB15 XGBoost, threshold 0.5, near-copies grouped.**

<!-- table:grouped -->
| Comparison | Added input | Seed 0 | Seed 1 | Seed 2 |
| --- | ---: | ---: | ---: | ---: |
| Evaded vs benign | instability | +0.011 (-0.012 to +0.032) | +0.008 (-0.014 to +0.028) | +0.029 (+0.004 to +0.058) |
| Missed vs benign (control) | instability | +0.012 (0.000 to +0.024) | +0.018 (+0.004 to +0.033) | +0.028 (+0.012 to +0.043) |
| Evaded vs missed | instability | +0.006 (-0.039 to +0.041) | +0.016 (-0.056 to +0.086) | +0.090 (+0.007 to +0.168) |
| Evaded vs benign | size of SHAP values | +0.034 (+0.008 to +0.063) | +0.028 (+0.010 to +0.050) | +0.050 (+0.018 to +0.085) |
| Evaded vs benign | input features | +0.073 (+0.024 to +0.131) | +0.068 (+0.024 to +0.122) | +0.095 (+0.036 to +0.161) |

<!-- /table -->

Attacks that were never modified show gains of a similar size against benign flows. Most of what remains is therefore a sign of attack traffic in general, not of evasion. A classifier that also sees the input features gains far more.

### 6.3 At a stricter threshold there is no clear gain

Setting the threshold for a 1% false-positive rate on validation data gives 4.1% to 5.5% on the test set, because the official test set differs from the training set. It also gives many more evasions to study: 890 to 3,514 per model.

**Table 4. Main measure: threshold set for a 1% validation false-positive rate, UNSW-NB15, near-copies grouped. The control column compares unmodified missed attacks with benign flows.**

<!-- table:main -->
| Model | Evaded (share of detected) | Groups of evaded flows | AUC, margin and jitter | Gain, evaded vs benign | Gain, evaded vs missed | Gain, control |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| XGBoost, seed 0 | 3,256 (21.0%) | 578 | 0.908 | +0.013 (-0.024 to +0.053) | +0.039 (-0.101 to +0.136) | +0.007 (-0.002 to +0.014) |
| XGBoost, seed 1 | 2,940 (19.1%) | 616 | 0.909 | -0.001 (-0.040 to +0.031) | +0.037 (-0.090 to +0.112) | +0.005 (0.000 to +0.010) |
| XGBoost, seed 2 | 3,514 (23.0%) | 646 | 0.897 | +0.014 (-0.034 to +0.057) | +0.054 (-0.088 to +0.164) | +0.006 (-0.002 to +0.015) |
| MLP, seed 0 | 1,073 (7.7%) | 353 | 0.989 | 0.000 (-0.001 to 0.000) | -0.001 (-0.004 to +0.002) | +0.003 (-0.001 to +0.007) |
| MLP, seed 1 | 1,237 (9.1%) | 358 | 0.987 | 0.000 (-0.001 to +0.002) | 0.000 (-0.004 to +0.003) | +0.006 (+0.001 to +0.010) |
| MLP, seed 2 | 890 (6.4%) | 290 | 0.988 | 0.000 (-0.001 to +0.001) | -0.001 (-0.004 to +0.001) | -0.002 (-0.013 to +0.007) |

<!-- /table -->

![Gain from instability before and after grouping](figures/fig1_gain.png)

**Figure 1. Gain in AUC from explanation instability, evaded against benign flows, UNSW-NB15, at the 1% validation threshold. Lines are 95% intervals. Treating near-copies as independent, together with the absolute distance, would again have suggested a clear gain for XGBoost.**

No model shows a clear gain (Table 4, Figure 1). The two model types say different things. For the MLP, the margin and its jitter already separate evaded from benign flows almost perfectly (AUC 0.987 to 0.989), so little could be added. For XGBoost there is room to improve (AUC 0.90 to 0.91), but the intervals are wide. A gain of up to about 0.05 cannot be ruled out.

At a false-positive rate of 1%, a classifier that also sees the input features finds 62% to 71% of the flows that evade XGBoost, against 8% to 13% for the margin and its jitter. It was trained on the same attack and testbed, so this is not an estimate of field performance. It shows that useful information exists in the flow and that instability does not capture it.

### 6.4 Other comparisons

**Evaded against missed attacks.** At the 1% threshold, no model shows a clear gain from instability here either. At 0.5, three of the six UNSW-NB15 models had intervals above zero: one XGBoost model and two MLPs. The two MLP results rest on 9 and 43 groups of evaded flows and disappear at the stricter threshold, where 12 to 21 times as many flows evade the MLPs.

**Size of the SHAP values.** The total size of the SHAP values, which is not instability, does add to the score for the XGBoost models. At the 1% threshold the gain against benign flows is +0.027 to +0.049 and against missed attacks +0.076 to +0.143, all with intervals above zero. Neither holds consistently for the MLPs. We looked at size only as a check, attack classes were not matched (most missed attacks are of one class, Fuzzers), and the input features do better. We therefore report it as an observation for future work, not as a finding about evasion.

**CIC datasets.** With one XGBoost model each, only 93 and 197 flows evade. The margin and its jitter already separate them from benign flows (grouped AUC above 0.999), and instability adds nothing measurable. The direction of the effect is also not consistent: at the same margin, evaded CIC flows have *less* stable explanations than benign flows, the opposite of XGBoost on UNSW-NB15.

**Drift from the original flow.** Suppose a defender did have the original flow. In all eight detectors, the drift of the explanation follows the change in the margin (Spearman correlation 0.88 to 0.92 at a threshold of 0.5). For XGBoost on UNSW-NB15, evaded flows drift no more than detected flows at the same change in margin (AUC 0.48 for all three seeds).

### 6.5 Repeating the analysis

We reran the unchanged analysis scripts on a different platform (Windows x86-64 instead of macOS on ARM), using the original models, partitions and attacked flows, each verified by SHA-256. For the main measure, four of six gains match to four decimals. The other two move from +0.013 to +0.016 and from +0.014 to +0.013, after one or two flows fell on the other side of the threshold. All conclusions stay the same.

The rerun exposed a weakness. Isotonic calibration gives many flows the same score, and last-digit rounding decides on which side of the 1% threshold such ties fall. In a later check with ties kept together, evasion rates for the MLPs changed from 7.7%, 9.1% and 6.4% to 6.3%, 7.6% and 6.1%. No model showed a positive gain with an interval above zero. Evasion rates at this threshold should therefore not be read as precise.

## 7. Case study: why the pilot looked promising

An earlier pilot had suggested that explanations change most for flows that evade. It used 24 detected attack flows from CIC-IDS2017, two from each of 12 categories, an MLP detector, SHAP values averaged over ten seeds, and a narrower attack that uses padding only. At ε = 1.0, four flows evaded, seven changed but stayed detected, and 13 could not be changed.

The explanation moved more for every one of the four evading flows than for any of the seven others. The median mean absolute change was 0.0192 against 0.0030 (Figure 2). This held for all ten seeds and when any single flow was left out.

![Explanation change against starting margin in the pilot](figures/fig2_pilot.png)

**Figure 2. Pilot on CIC-IDS2017. Explanation change against how far above the threshold each flow started. Among the flows that changed, those that evaded had started closest to the threshold. Some points coincide.**

The groups were not comparable, however. All four evading flows were web attacks from a single capture day, and each started 0.16 above the threshold. The seven others came from different categories and days and started 0.37 to 0.49 above it. SHAP values sum to the model output, so a larger change in output forces a larger change in the explanation. The pilot can be explained without any special property of evasion, and the larger study supports that reading.

## 8. Were the explanations themselves sound?

A negative result could also come from faulty explanations. We checked the three XGBoost detectors that we later used in a local demonstration tool, one per dataset, on 232 test flows each, with limits fixed beforehand.

- **Correctness.** SHAP values sum to the model output within 1.4e-5, and agree with a separate calculation within 4.2e-6.
- **Repeatability.** Repeated runs were identical.
- **Relevance.** Replacing the ten highest-ranked features moved the output more than replacing ten random ones for 99.1% (CIC-IDS2017), 100% (CSE-CIC-IDS2018) and 90.9% (UNSW-NB15) of flows. The limit was 90%, so UNSW-NB15 passed only narrowly.

We did not test LIME instability as a sign of evasion. In separate work on the CIC-IDS2017 MLP, a version of LIME fitted on real training flows, with extra weight on the explained flow, passed all 12 fidelity checks on six test flows (median held-out weighted R² 0.857). An earlier version had passed 10 of 12.

These checks show that the calculations are right. They do not show that the detectors' decisions are right.

## 9. Discussion

**Why instability adds little.** SHAP values sum to the margin, so much of their movement is movement of the margin. The jitter of the margin measures that directly and more cheaply. What remains depends on the model and dataset, and even its direction changes between them.

**How this fits with earlier work.** Maseno et al. [8] report that explanation drift helps to detect attacks, while we find no clear gain from instability. The two studies ask different questions. They compare an input with its original, use gradient-based attacks on recurrent networks and study another dataset. We use only the received flow and ask what is left once the score is known. We have not tested their setting, so our result does not contradict theirs. Our finding that drift follows the change in the margin agrees with Gopal and Chandanala [9].

**What nearly misled us.** Three ordinary choices made a weak signal look clear: treating near-identical flows as independent, using a feature that carried the size of the explanation as well as its instability, and comparing evaded flows only with benign ones. Each is easy to make on public intrusion datasets. We suggest that studies proposing explanation-based detection report the score and its jitter as a baseline, keep near-copies together, and include unmodified missed attacks as a control.

**What this means in practice.** Explanations can still help an analyst to understand an alert. Our results give no support for using their instability as an evasion alarm.

## 10. Limitations

- **Retrospective.** All test partitions had been used in earlier work. The main measure was singled out after the results were known.
- **Testbed data.** The datasets contain known shortcuts, and all seeds share one test set. The results are not an estimate of performance on real networks.
- **Simulated attack.** Changes were applied to flow features. No modified packets were sent, and no attacker adapted to an instability-based defence.
- **Limited power for XGBoost.** Small gains of up to about 0.05 cannot be excluded.
- **MLP training.** All three MLPs reached the 50-epoch limit, and their best epoch was the last or the one before it, so they may not be fully trained. Longer training could change their scores and the results that depend on them.
- **Limited scope.** One noise level, one attack family and SHAP only. The CIC results rest on one XGBoost model per dataset.
- **Sensitive threshold.** Tied calibrated scores make the 1% threshold depend on rounding (Section 6.5).
- **No operational validation.** We looked for independent data with confirmed evasion and several separate devices or sessions, and found none that met our requirements. The closest public datasets were ASNM [13] and DReLAB [14]. The search is finished, but the question remains open.

## 11. Conclusion

We asked whether unstable explanations reveal flows that were modified to evade a network intrusion detector. A first analysis said yes. After keeping near-identical flows together, setting a stricter threshold and adding a control group, none of six models showed a clear gain over the score, and simple input features carried far more information. On these datasets, explanation instability is not a useful sign of evasion once the score is known. A stronger test would need new traffic with confirmed evasion, replayed packets and an analysis plan fixed in advance.

## Data, code and reproducibility

The datasets are available from their publishers. The repository contains the code, analysis plans, aggregate results, rerun outputs and SHA-256 checksums of the models, partitions and attacked flows. The tables and figures in this paper are generated from those results by `scripts/build_paper.py`, which also checks the main numbers in the text. The models, flow files and pilot observations are not in the repository and are subject to the dataset licences.

## References

[1] F. Pierazzi, F. Pendlebury, J. Cortellazzi and L. Cavallaro, "Intriguing Properties of Adversarial ML Attacks in the Problem Space," *IEEE Symposium on Security and Privacy*, pp. 1332–1349, 2020. doi:10.1109/SP40000.2020.00073

[2] S. M. Lundberg and S.-I. Lee, "A Unified Approach to Interpreting Model Predictions," *Advances in Neural Information Processing Systems 30*, 2017. arXiv:1705.07874

[3] M. T. Ribeiro, S. Singh and C. Guestrin, "'Why Should I Trust You?' Explaining the Predictions of Any Classifier," *ACM SIGKDD*, pp. 1135–1144, 2016. doi:10.1145/2939672.2939778

[4] L. Liu, G. Engelen, T. Lynar, D. Essam and W. Joosen, "Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018," *IEEE Conference on Communications and Network Security*, pp. 254–262, 2022. doi:10.1109/CNS56114.2022.9947235

[5] N. Moustafa and J. Slay, "UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set)," *Military Communications and Information Systems Conference (MilCIS)*, pp. 1–6, 2015. doi:10.1109/MilCIS.2015.7348942

[6] T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System," *ACM SIGKDD*, pp. 785–794, 2016. doi:10.1145/2939672.2939785

[7] G. Fidel, R. Bitton and A. Shabtai, "When Explainability Meets Adversarial Learning: Detecting Adversarial Examples using SHAP Signatures," *International Joint Conference on Neural Networks (IJCNN)*, pp. 1–8, 2020. doi:10.1109/IJCNN48605.2020.9207637

[8] E. M. Maseno, Y. Sun and Z. Wang, "Detecting adversarial evasion in deep learning intrusion detection systems using explainable AI," *International Journal of Information Security*, vol. 25, no. 4, article 125, 2026. doi:10.1007/s10207-026-01299-x

[9] J. Gopal and S. Chandanala, "SHAP Stability of Intrusion Detectors Under Constraint-Satisfying Versus Unconstrained Feature-Space Adversarial Perturbations," manuscript under review, 2026. Code and results, release v2.0: https://github.com/SnigChan21/realistic-attacks-shap-ids

[10] C. Amisi Fataki and P. Kasengedia Motumbe, "How Reliable Are SHAP and LIME Explanations for Network Intrusion Detection? Stability, Faithfulness and Manipulability," arXiv:2612.24426, 2026.

[11] M. Sarhan, S. Layeghy and M. Portmann, "Feature Analysis for Machine Learning-based IoT Intrusion Detection," arXiv:2108.12732, 2021.

[12] S. M. Lundberg et al., "From local explanations to global understanding with explainable AI for trees," *Nature Machine Intelligence*, 2, pp. 56–67, 2020. doi:10.1038/s42256-019-0138-9

[13] I. Homoliak, K. Malinka and P. Hanacek, "ASNM Datasets: A Collection of Network Attacks for Testing of Adversarial Classifiers and Intrusion Detectors," *IEEE Access*, vol. 8, pp. 112427–112453, 2020. doi:10.1109/ACCESS.2020.3001768

[14] A. Venturi, G. Apruzzese, M. Andreolini, M. Colajanni and M. Marchetti, "DReLAB - Deep REinforcement Learning Adversarial Botnet: A benchmark dataset for adversarial attacks against botnet Intrusion Detection Systems," *Data in Brief*, vol. 34, article 106631, 2021. doi:10.1016/j.dib.2020.106631
