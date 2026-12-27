# Project status and handoff

Phase 6 cohort qualification and guarded SHAP/LIME development diagnostics are documented in the
[decision register](phase6_research_decision_register.md). The verified archive supplied
zero eligible paired observations, and neither tested LIME setting met the development
quality gate. These are historical Phase 6 development diagnostics. They remain distinct
from the later Phase 10B permutation-SHAP and Phase 10C anchor-weighted empirical-LIME
qualifications for bounded localhost explanations; those qualifications do not establish
operational evasion-detection effectiveness. Any held-out evaluation is pending independent
review and explicit approval.
The [application readiness report](phase6_application_readiness.md) scopes Phase 7
to verified artifact viewing and gated offline classification integration.
The [Phase 7 local research viewer](phase7_completion_report.md) is implemented
and browser-tested. Classification and explainer execution remain gated.
Last updated: 2026-12-26 (Phases 10E to 10J, see the end of this file).
Update this file at the end of every work session.

## Project
Adversarially robust and explainable network intrusion detection (NIDS), co-authored by
Likhith and Sharath. Target: arXiv preprint + workshop/conference submission.
Project name: Evasight. Repo: LIKITHSJ/evasight.
RQ: do SHAP/LIME explanations of an IDS stay stable under constraint-respecting adversarial
perturbations, and can instability detect evasion attacks?
Datasets: CIC-IDS2017 (Improved release), CSE-CIC-IDS2018, UNSW-NB15 (never committed; see docs/checksums.txt).
Constraints: everything free; MacBook Air M2, 8 GB RAM (chunked reads, float32, Parquet).

## Action needed after pulling (2026-11-22)
The package was renamed from `ridsx` to `evasight` (PR #13). In your venv run:
`git pull && python -m pip install -e ".[dev]"` then `python -m pytest -q` (14 tests should pass).
Imports are now `from evasight...`. egg-info is no longer tracked; delete any local `src/ridsx.egg-info`.

## Ownership
| Area | Owner | Folders |
|---|---|---|
| Threat model, feature controllability, data audit and cleaning, attacks, validity checker | Likhith | docs/threat_model.md, src/evasight/data, src/evasight/attacks |
| Splits, models, SHAP/LIME, stability metrics, evasion detector, statistics | Sharath | src/evasight/models, src/evasight/explain, src/evasight/eval |
| Configs, paper, cross-review | Both | configs/, paper/ |

Note for Sharath: to avoid blocking the attack work, Likhith wrote a first version of
`src/evasight/data/split.py` (leak-aware split) and `src/evasight/models/gbdt.py` (calibrated
XGBoost baseline). Both are in your area. Please review them, then change or replace them as you see fit.

## Working agreement
- Branch per task (feat/...), pull request, the other author reviews by reading the code.
- Seeds in YAML configs; no hard-coded paths; no data or model files in git.
- Install: python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install -e ".[dev]"
- Always use `python -m pip`, not bare `pip`.

## Done
- [x] Repo, scaffold, environment (torch with MPS, xgboost, shap, sklearn verified)
- [x] Threat model v0.1 (docs/threat_model.md) and diagram (docs/figures/)
- [x] All three datasets downloaded, SHA-256 checksums in docs/checksums.txt
- [x] Loaders to Parquet: CIC-IDS2017 Improved, UNSW-NB15, CSE-CIC-IDS2018 (streaming)
- [x] Data validator and raw-CSV trace (docs/audit/)
- [x] Feature controllability table and validity rules
- [x] Perturbation engine (pad data packets, add delay on the forward direction) with derived-feature recompute and invariant tests
- [x] Grid-search evasion attack; dev results in docs/audit/attack_dev_results.md (dev model only, not paper results)
- [x] Leak-aware split (drops Attempted, dedup, per-class time blocks, rank-capped purge) with integrity tests
- [x] Calibrated XGBoost baseline on the leak-aware split
- [x] Package renamed to evasight; egg-info untracked
- [x] Delay capped by CICFlowMeter timeouts (120 s flow, 5 s activity), measured on the Improved data (PR #15)
- [x] Model excludes split metadata (source, attempted_category) via NON_FEATURE (PR #16)
- [x] total_tcp_flow_time excluded per feature_validation.md section 10; baseline retrained as v2, 79 features (PR #18). v1 artifacts kept in artifacts/v1_with_ttft
- [x] Reproducible attack runner: python -u scripts/run_attack.py (PR #19)
- [x] Completed full CIC-IDS2017 MLP baseline (2026-11-28); execution output was
  user-supplied and matches local checkpoint metadata. Source commit, dataset hash
  association and archived full execution log remain needed for stronger independent
  reproducibility. This is a detection baseline, not a robustness experiment.
- [x] Completed full CSE-CIC-IDS2018 Improved MLP baseline (2026-11-28); full training
  and test partitions were used. Best epoch 34, stopped at epoch 39. The local checkpoint
  matches the supplied results. Source commit, dataset-hash association and archived
  execution log remain needed for stronger independent reproducibility.
- [x] Completed CIC-IDS2017 full-test prediction consistency and full-model SHAP/LIME
  explanation audit. The checkpoint and preprocessor hashes are recorded in
  `paper/reproducibility.md`.
- [x] Completed controlled SHAP integration-sample convergence and corrected 128/256/512
  training-background sensitivity audits. `_corrected` artifacts are authoritative.
- [x] Completed 24-observation CIC-IDS2017 MLP calibrated-score adversarial pilot at
  epsilon 0.1, 0.25, 0.5 and 1.0. Results and validity checks are in
  `paper/experimental_results.md`.
- [x] Phase 4 corrected attack gates, revalidated the original cohort, ran the
  conservative-sensitivity v2 pilot, and independently audited the reconstructed paired-
  SHAP artifacts. See `paper/experiment_log.md` and `paper/reproducibility.md`.

## Dev findings so far (dev XGBoost, not paper results)
- Web attacks evade despite high model confidence (H1 refuted on dev model).
- Almost all evasions that need pad and delay combined are DDoS; evasion runs mainly via fwd_iat_min and average_packet_size.
- SHAP instability did not separate evaded from non-evaded flows (AUC about 0.52). Inconclusive, because the dev model was overconfident.

## Explanation stability test at scale (2026-12-24)
`scripts/run_stability.py` asks whether SHAP instability reveals evasion once the model score is known.
It reads the output of `run_attack.py`, uses exact TreeSHAP on the XGBoost models and needs no clean
reference flow. UNSW-NB15 is the main test because it is the only dataset with enough evasions. Primary
measure, fixed before any real run: the gain in cross-fitted AUC over the score and its own jitter,
evaded against benign flows at eps 1.0. UNSW-NB15 result (3 seeds): the planned gain is +0.03 to +0.05,
but with near-copies kept in one fold it falls to +0.01 to +0.03, unmodified missed attacks show the same
gain, and a classifier on the input features does far better. Written up in `paper/06_instability.md`; checks
in `scripts/check_gain.py`. CIC datasets (93 and 197 evasions): no gain against benign flows, because the
score alone already separates them (AUC 0.999 and 1.000). At the same score, evaded flows differ from
missed attacks there, but in 2017 the difference disappears once the attack class is matched (34 pairs);
2018 has too few matched pairs (8) to tell. UNSW-NB15 with the threshold at 1% validation FPR, XGBoost and
MLP, 3 seeds each: no clear gain from instability in any of the six models. LIME was not evaluated by PR #56.

Provenance: this retrospective contribution was authored by Likhith in PR #56 (head
`dea853c84cac7c8c57400172609772b2cda9e4c7`, merged as `ef6501f5f92e0160ecdeec669b16a687f9960433`).
The analysis and limitations are in `paper/06_instability.md`; implementation and checks are in
`scripts/run_stability.py`, `scripts/check_gain.py`, `src/evasight/eval/stability.py`, and
`src/evasight/models/load.py`. At the validation-selected 1% false-positive target, measured test
FPR was 4.1% to 5.5%; grouped near-copies, missed-attack controls, and raw-feature comparisons qualify
interpretation. This retrospective study does not validate prospective or operational evasion detection.

PR #57 (merge `10db62352b18cb1244b588966c22347f5c034153`) corrected one
rounded recall value and added per-model result JSON, `check_gain.txt`
outputs, an environment inventory and a SHA-256 manifest under
`results/instability/`. These make the reported aggregates inspectable.
They do not include all referenced model and attacked-flow bundles or
per-flow outputs needed to recompute every interval; checksums therefore
remain provenance references where their payloads are unavailable. The
results remain retrospective, testbed-bound and non-operational.

## Datasets ready for ML (2026-11-23)
All three: leak-aware split (conflicting-label vectors dropped, feature dedup, no vector in two partitions), calibrated XGBoost baseline, constraint-respecting attack. Files are shared as bundles, not in git; verify with shasum -a 256 -c on the checksum file.

| Dataset | Split | Baseline (calibrated) | Evasion eps 0.1 / 1.0 | Bundle / checksums |
|---|---|---|---|---|
| CIC-IDS2017 Improved | per-class time blocks 70/15/15 | 79 feats, AUC 0.9988, benign FPR 0.002% | 39 / 93 of 60,083 (0.06% / 0.15%) | cic2017 v2 bundle, docs/checksums_cic2017_v2.txt; v3 attack in the 2018+UNSW bundle |
| CSE-CIC-IDS2018 Improved | per-class time blocks 70/15/15 | 79 feats, AUC 1.0000, benign FPR 0.0077% | 23 / 197 of 524,539 (0.00% / 0.04%) | new bundle to come |
| UNSW-NB15 | official train/test; val = hashed 15% of train | 40 feats (no stcpb/dtcpb), mean of 3 seeds: AUC 0.9647, benign FPR 21.4 to 23.4% | 3.11% / 8.21% (range at 1.0: 7.06 to 9.10%) | updated 40-feature baseline; see provenance below |

Commands: split `python -m evasight.data.split [cic2018|unsw]`, train `python -m evasight.models.gbdt [cic2018|unsw]`, attack `python -u scripts/run_attack.py --data <test.parquet> --tag <xgb_tag> --out <dir>`.

Notes for the ML side:
- Historical/superseded UNSW-NB15 42-feature baseline (2026-11-23): AUC 0.9661, benign FPR 25.4%, and 2.08% / 5.46% evasion at eps 0.1 / 1.0. The updated 40-feature baseline excludes `stcpb` and `dtcpb`; do not combine the older metrics with the updated three-seed result. The updated 40-feature figures and their analysis are recorded in `paper/06_instability.md` and PR #56, merged as `ef6501f5f92e0160ecdeec669b16a687f9960433` (PR head `dea853c84cac7c8c57400172609772b2cda9e4c7`).
- 2026-11-23: padding now updates fwd_packet_length_std, packet_length_variance and packet_length_std exactly (PR #43). v4 kept stale std values, and 16 of its 55 eps 0.1 evasions depended on them. 2017 results move to artifacts/v5 (39 / 93).
- Attack results to use: artifacts/v5 (2017), artifacts/cic2018_improved, artifacts/unsw_v2. Budgets are cumulative: an attacker with eps may use any perturbation found at a smaller eps, so evasion never falls as eps grows. In 2017, flows with forward bulk activity are not perturbed (v2 overstated slow DoS evasion).
- 2018 now uses the improved release (Liu et al. 2022; zip SHA-256 in data/raw/CSECICIDS2018_improved.sha256). Timestamps are UTC (4 h ahead of the published schedule). 306,237 attempted dropped, 0 conflicting, 1,400,893 duplicates. fwd_init_win_bytes carries 40% of the model gain (single-feature AUC 0.937): the model partly fingerprints the attacker OS. SHAP should show the same. Dropbox Download recall 0 of 13. The original-release results (artifacts/cic2018_v2) are superseded. Validated 2026-11-24: check_ready PASS; validity rules (calibrated on 2017) break for at most 0.034% of clean 2018 attack flows and 0.55% of benign flows (min_seg_size_valid), so they carry over.
- UNSW: the official test set differs from train, so benign FPR at 0.5 is 25%; threshold and calibration need care. proto/service/state are integer codes (data/processed/unsw_nb15/category_codes.json). Official split sizes after the loader's dedup: train 107,740, test 55,005 (the decision register's 106,800/55,945 swaps the 940 cross-split duplicates).
- Tiny classes (2017 web attacks, 2018 web attacks and two Infiltration classes, UNSW Worms) are too small to report per class.

## Next
- Likhith: continue attack analysis across all three datasets.
- Plan prospective, capture-aware validation with a larger independent cohort and benign
  controls. Compare score-only, explanation-only, and combined approaches. The corrected-cohort
  paired LIME comparison remains pending. Only four of 24 pilot flows crossed at epsilon 1.00.
- Both: investigate delay-only evasion and packet-level validation; extend explanation
  stability to CIC-IDS2018 and UNSW-NB15.
- Sharath: review split.py and gbdt.py; identify the source commit and dataset hashes for
  both completed CIC MLP runs and archive their full execution logs; train/validate the
  UNSW MLP baseline; run SHAP/LIME on both full-dataset MLP checkpoints; continue LIME and
  the incremental test (does instability add information beyond the raw model score).
- Both: agree authorship order in docs/authorship.md.
- Phase 4: complete.
- Phase 5: retrospective exploratory analysis complete. Prospective validation is pending.

## Proposed data contract (Sharath to review via PR)
data/processed/<dataset>/{train,val,test}.parquet with float32 feature columns plus
`label` (0 benign, 1 attack) and `attack_cat` (string). Splits are made by the split code;
the loader only produces cleaned full tables at data/interim/<dataset>.parquet.

## Research-paper documentation update (2026-11-28)
- Working manuscript and evidence ledgers are in `paper/manuscript.md`,
  `paper/experiment_log.md`, `paper/experimental_results.md`,
  `paper/reproducibility.md` and `paper/open_questions.md`.
- The existing XGBoost status-table scores differ from separately supplied historical
  calibration metrics; see the ledger rather than merging these as one result.
- The full CIC-IDS2017 MLP run completed with best epoch 13, stopped at epoch 18, and
  verified partition sizes of 1,270,642/267,435/274,132. Its user-supplied execution output
  matches the local `artifacts/mlp_full_models/` checkpoint metadata. The checkpoint remains
  ignored/uncommitted; source commit identification, dataset hash association and archiving
  the full execution log are outstanding for stronger independent reproducibility.
- The full CSE-CIC-IDS2018 Improved MLP run completed with best epoch 34, stopped at epoch
  39, and partition sizes of 5,607,932/1,167,746/1,210,959. The local
  `artifacts/mlp_cic2018_models/` checkpoint matches the supplied results. Raw/calibrated
  AUC, Brier, ECE, TPR and benign FPR are recorded in the experiment ledger; calibration
  improves Brier/ECE but slightly reduces AUCs and increases benign FPR at 0.5. Test
  supports are recorded from the actual Parquet: Dropbox Download 13 (0 recall), DoS
  Slowloris 1,274, Web Attack - SQL 6 (4/6 raw and calibrated). The audit and dataset
  identity conflicts remain unresolved; source commit, dataset hashes and archived run log
  are also outstanding.
- The six-observation SHAP/LIME experiment used the separate MLP smoke checkpoint, not the
  completed full MLP checkpoints. SHAP/LIME on the full CIC-IDS2017 and CIC-IDS2018 models,
  adversarial explanation-stability studies, and the UNSW-NB15 MLP remain pending.
- The CSE-CIC-IDS2018 audit JSON, older manuscript totals and current processed split sizes
  conflict. Sampling and duplicate totals remain provisional pending version reconciliation.

## Decision log
- 2026-11-08: white-box evasion is the primary threat model; poisoning is out of scope. (Refined 2026-11-23: the attack only reads the model's score, so the attacker needs query access, not white-box access.)
- 2026-11-08: project named Evasight; repo renamed to LIKITHSJ/evasight.
- 2026-11-10 and 2026-11-17: Likhith merged PRs #9, #10 and #12 without review to keep the attack work moving. Post-merge review by Sharath is still welcome.
- 2026-11-17: CIC-IDS2017 Improved release adopted (the original release has all-zero bulk features).
- 2026-11-22: package renamed ridsx to evasight (PR #13).
- 2026-11-22: baseline v2 drops total_tcp_flow_time. Raw AUC 1.000, calibrated AUC 0.9988; calibration slightly lowers every metric, worth a look.
- 2026-11-23: all three datasets split and baselined; 2018 and UNSW bundle shared.
- 2026-11-23: attack budgets are cumulative (an attacker with eps may use any change found at a smaller eps); UNSW-NB15 attack added.
- 2026-11-23: CSE-CIC-IDS2018 switches to the improved release of Liu et al. (CNS 2022); results on the original release are superseded once the new run is done.
- 2026-11-23: Option C dropped: no experiments on the original CIC-IDS2017 release; we use the improved releases only.
- Open: dataset decision register (PR #17), changes requested. Attempted rows and dedup policy to agree.
- Open: authorship order (to be agreed in writing in docs/authorship.md).

## Branching convention (agreed 2026-11-08)
- Short-lived branches off main, named <owner>/<type>-<task>, e.g. likhith/feat-loaders, sharath/feat-split.
- One small PR per task; the other author reviews; merge within a few days; delete the branch after merge.
- No long-lived personal dev branches (they drift and create large, unreviewable merges).

## Phase 5 exploratory analysis

The retrospective paired-SHAP analysis is complete. The current local suite passed 171
regression tests with zero failures or skips. Independent review accepted the supplied
analytical evidence for retrospective interpretation. Local repository regression, the
original SHAP run, and the source-data capture audit are separate evidence records.
Phase 5 collaborator review is separate from Phase 4R PR #50.
See the [analysis protocol](phase5_exploratory_protocol_v1.md) and
[results ledger](../paper/experimental_results.md#12-phase-5-exploratory-statistical-analysis).

## Phase 8

The local release candidate adds parity-qualified classification for the 32
registered CIC-IDS2017 original records. Both explainers were experimental at Phase 8 closure.
Independent operational stability detection remains unvalidated.
See the [Phase 8 decision register](phase8_completion_report.md).

The Phase 8 closure audit confirmed local acceptance and exact parity on the
32 registered originals. Full historical regression and archive integrity
remain open. PR #54 is merged; Phase 5–9 contributions are present on the
latest main through PR #55. The manuscript remains a working draft.

## Merged Phase 5–9 contributions

Latest main contains PRs #51–55: retrospective Phase 5 statistical analysis,
Phase 6 prospective-validation protocol, Phase 7 local viewer, Phase 8
application release, and Phase 9 bounded production qualification. Their
merge status does not expand their stated scientific scope. The Phase 9
acceptance register records 128-row exact prediction parity and local
software checks, while independent detector validity, complete historical
regression, and production deployment remain limited or blocked.
See the [Phase 9 acceptance register](phase9_acceptance.md).

## Phase 10A closure

Step 10A received final independent approval. Local verification passed
41 application tests and four Edge tests. The independent reviewer passed
31 synthetic checks and verified all 17 review payload hashes and all six
changed files against the Phase 9 patch. Both explainers were experimental
at Phase 10A closure.
See the [Phase 10 acceptance register](phase10_acceptance.md).

## Phase 10B SHAP

Permutation SHAP passed the frozen numerical qualification gate on six fresh
originals and the Windows localhost integration tests. The historical
expected-gradients records remain as originally reported. Phase 10B received final independent approval. See the [qualification report](phase10b_shap_qualification.md).

Phase 10B closure records 46 local application tests, four local Edge
integration tests, three local frontend unit tests, and 16 independent
qualification-gate and release-verification checks. The qualified
32-row PermutationExplainer configuration explains raw positive-class
probability with a nominal budget of 16. Its approval covers the fixed
model, empirical reference and tested originals in the localhost
application.
See the [Phase 10 acceptance register](phase10_acceptance.md).


## Phase 10C closure

Final independent approval covers anchor-weighted empirical-neighborhood
LIME with a 25% anchor fitting weight. The configuration passed 12/12
development, 12/12 untouched validation and 12/12 fresh qualification
checks. The earlier LIME configurations retain their recorded failures.
Permutation SHAP and the selected LIME variant are qualified for the
guarded localhost application. Capture-held-out validation and
operational detector effectiveness remain open. Phase 10D awaits
explicit authorization. [Acceptance register](phase10_acceptance.md).


## Phase 10D operational validation

Phase 10D remains open at cohort eligibility. The fixed historical diagnostic compared three score-only review rankings. Independent evasion evaluation and integration await an adjudicated capture-held-out cohort. [Audit and acquisition requirements](phase10d_operational_validation_report.md).


## Phase 10D adaptive follow-up

Adaptive Phase 10D remediation added a prospective prediction-review protocol and a custodian intake; Phase 10D remains open. [Follow-up report](phase10d_followup_results.md).


## Phase 10D dataset-native alternative

Phase 10D tested a dataset-native route at metadata level. IoT-23 v2 remains an intake lead pending linked group, label, permission and control evidence. [Dataset-native report](phase10d_native_model_results.md).


## Phase 10D executed dataset eligibility

The licensed IoT-23 v1 flow audit found four mixed captures meeting the minimum support among the bounded acquisition, short of the seven-group feasibility requirement. Phase 10D remains open and the application release remains unchanged. [Executed results](phase10d_executed_benchmark_results.md).

The subsequent 15-capture expansion yielded nine class-supported
captures and seven candidate collection contexts. Hash-verified publisher
READMEs give captures 34 and 60 the same origin-device ID RPi02 (written RPi-02 in capture 60), strongly
supporting a shared-device link and conservatively reducing the upper bound
to six. Zero groups meet full independent device/session verification, so
partitioning and fitting remain blocked.
[Expanded results](phase10d_expanded_benchmark_results.md).

The localhost capability remains the registered CIC-IDS2017 full MLP
with qualified SHAP and LIME. Phase 10D adds offline intake and
feasibility evidence. Scope-limited development closure is proposed
pending independent review and Sharath's approval.
[Acceptance matrix](PHASE10D_FINAL_DISPOSITION.md).

## Phase 10D evidence search update — 24 December 2026

The evidence search found no newly eligible benchmark or operational evasion cohort. Fully verified independent evaluation groups remain 0; the IoT-23 candidate upper bound remains six against the unchanged seven-group requirement. CTU-13 reuses host identities across scenarios; CTU-IDSEVAL-6 has only six captures; CICIoT2023 and TON_IoT do not publicly establish the required row-to-group keys. CIC IoT-DIAD 2024 is a promising metadata lead because it publishes device-labeled packet data and a separate flow table, but its flow-to-device/session crosswalk and per-group class support are not established; no registered download was attempted. Public DARPA E5 labels a lab engagement, LANL publishes linked host/network telemetry without the required adjudicated concealment endpoint, and other incident/IDS labels do not satisfy the operational evasion definition. No datasets were acquired and no model outcomes were opened. Details and verified source links: [Phase 10D evidence resolution](phase10d_evidence_resolution_2026-12-24.md).


## Phase 10F

Engineering checkpoint complete. Historical replay and independent acceptance remain open. See [recovery evidence](PHASE10F.md).

## Phases 10E to 10J — 26 December 2026

Prepared by Sharath for Likhith's review. Accepted by Sharath means accepted with the limits in each record,
not independently reviewed.

| Phase | Outcome | State |
|---|---|---|
| [10E models](PHASE10E.md) | 4 of 8 study models passed the frozen prediction gates. Three XGBoost models, one per dataset, are in the application with SHAP. LIME stays locked for them | Accepted by Sharath |
| [10F recovery](PHASE10F.md) | All original files recovered. The instability study was rerun with the same conclusion | Accepted by Sharath with two limits |
| 10G tests | Prediction startup, restart and missing-document errors fixed, regression tests added | Accepted by Sharath |
| [10H security](PHASE10H.md) | Local use only. Other computers are refused. No logins, so no shared or public service | Accepted by Sharath |
| [10I installation](PHASE10I.md) | `run_evasight.py` installs, starts, checks and shares on Windows and Apple Silicon Macs. Tried by Likhith on an M2 Mac on 27 December 2026: 21 files verified, 9 of 9 self-checks passed | Accepted by Sharath |
| [10J paper](PHASE10J.md) | Complete paper draft in `paper/evasight_paper.md`, checked against the evidence by `scripts/build_paper.py` | Waiting for both authors |

Phase 10D is closed as **search finished, goal not met** (27 December 2026). No public data met the requirements.
Nothing here shows that evasion is detected in operation. See the [closing decision](PHASE10D_FINAL_DISPOSITION.md#closing-decision-27-december-2026).
Earlier entries in this file that call Phase 10D open are kept as they were written.

**Next, Likhith:** review the paper, above all sections 5 and 6, and Phases 10E, 10H and 10I.
**Next, both:** agree author names and order, check the citations and dataset licences, and choose a code licence.
