# 2. Related work

## Problem-space adversarial machine learning

Feature-space attacks can propose vectors that do not correspond to realizable objects.
Pierazzi et al. formalize problem-space attacks, where an attacker changes a real object and
the feature representation follows, including side effects of the change [1]. Evasight applies
that framing to flow records: packet padding and timing changes are the actions, while flow
statistics are derived consequences. The cited work concerns Android malware; it motivates
the formulation but is not evidence that Evasight's network transformations are realistic.

## Dataset quality

The authors of the improved CIC releases document their review of CIC-IDS2017 and
CSE-CIC-IDS2018 and provide corrected data and supporting documentation [4]. The specific
cleaning, split and integrity counts used here are project-local results and are recorded in
`04_datasets.md` and `experimental_results.md`; they should not be attributed to the publication
unless the specific claim is supported there.

## Explanations

SHAP presents a unified framework for additive feature-attribution explanations [2]. LIME
approximates an individual prediction locally with an interpretable surrogate [3]. These outputs
are not interchangeable: this study treats SHAP attribution vectors and LIME local-rule weights
as method-specific explanations. The project's smoke test confirms that both can produce
explanations for selected MLP examples, but it does not measure explanation stability or
validate an instability-based evasion detector.

## Explanations as a sign of evasion

Fidel et al. train a detector on SHAP values from the inner layers of a neural network and
separate normal from adversarial images [7]. Maseno et al. bring the idea to intrusion detection:
they measure how SHAP attributions drift between the original and the perturbed input of LSTM and
GRU detectors and use drift and top-k overlap as a second detection signal [8]. A defender sees only
the flow that arrives, not its clean version, so we measure instability on the received flow alone.

Two recent studies are close to ours. Gopal and Chandanala compare the drift of TreeSHAP under
constrained and unconstrained attacks on UNSW-NB15 and CIC-IDS2017 [9]. They find that drift follows
the change in the model output, and they do not test drift as a detector. Amisi Fataki and
Kasengedia Motumbe study the stability, faithfulness and manipulability of SHAP and LIME on the same
three datasets we use [10]. Their attacker shifts the explanation while the alert is still raised;
ours suppresses the alert. Our question is what is left: whether instability tells a defender
anything that the score does not.

## Shortcuts in UNSW-NB15

Sarhan et al. report that a single TTL feature nearly matches the full feature set on UNSW-NB15,
suspect the testbed, and recommend removing sttl, dttl and ct_state_ttl [11]. Our own TTL result
confirms a known problem and is not presented as new.

References to add to `manuscript.md` (8 and 9 were checked from the abstract and the project page
only; read them in full before submission):

- [7] G. Fidel, R. Bitton, A. Shabtai, "When Explainability Meets Adversarial Learning: Detecting
  Adversarial Examples using SHAP Signatures", IJCNN 2020, arXiv:1909.03418.
- [8] E. M. Maseno, Y. Sun, Z. Wang, "Detecting adversarial evasion in deep learning intrusion
  detection systems using explainable AI", Int. J. Inf. Secur. 25:4, 2026, doi:10.1007/s10207-026-01299-x.
- [9] J. Gopal, S. Chandanala, "Do Explanations Survive Realistic Attacks?", 2026, unpublished,
  github.com/SnigChan21/realistic-attacks-shap-ids.
- [10] C. Amisi Fataki, P. Kasengedia Motumbe, "How Reliable Are SHAP and LIME Explanations for Network
  Intrusion Detection? Stability, Faithfulness and Manipulability", arXiv:2612.24426, 2026.
- [11] M. Sarhan, S. Layeghy, M. Portmann, "Feature Analysis for Machine Learning-based IoT Intrusion
  Detection", arXiv:2108.12732, 2022.

## Scope of the literature claim

The current literature review is incomplete. Earlier drafts contained author-year references to
Apruzzese, Engelen, Lanvin, Arp, Slack, Warnecke, Fidel and Zaro without a complete, verified
bibliography. Those citations and their associated claims are not carried forward as established
evidence. They must be identified and checked before submission. No novelty or "first study"
claim is made in this draft.

The verified references used above are listed in `manuscript.md`.
