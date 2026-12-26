# Phase 10 acceptance register

| Step | Disposition | Scope |
| --- | --- | --- |
| 10A | PASS. Final independent approval received. | Strict explanation qualification record validation and separate viewer, inference and shared readiness checks. |
| 10B SHAP numerical qualification | PASS. Final independent approval received. | Qualified fixed-reference PermutationExplainer raw-probability configuration. Twelve distinct checks, six replays and six defined rank comparisons passed. |
| 10C LIME numerical and localhost qualification | PASS. Final independent approval received. | Qualified anchor-weighted empirical-neighborhood LIME with 25% anchor fitting weight. |

## Step 10A closure evidence

- Local execution passed 41 application tests and four Edge integration tests.
  The negative regression runs reproduced the original and follow-up defects.
  Ruff and Git whitespace checks passed.
- The independent reviewer confirmed 17 payload hashes, applied the complete
  patch to Phase 9 commit e9870cc504cd96315cd2033a61ae31af8c6d6150, matched all
  six changed files and passed 31 independent synthetic checks. The user
  reported final independent approval.
- The closure check verified the review ZIP digest, all 17 payload hashes and
  byte-for-byte agreement between the six approved files and the working tree.
  The approved archive is EVASIGHT_Phase10A_Independent_Review.zip with SHA-256
  90158b8ec2b63cf98393f5e1b6b9e997ac55332c6e1ca365b7f88da557df0cca.
- Historical dataset, checkpoint, qualification registry and result paths
  were outside the approved change set. All nine bound execution inputs and
  seven registered viewer artifacts verified. The guarded run retained six
  replay and six rank comparisons per method. SHAP passed 7/12 quality checks
  and LIME passed 0/12. Both remain experimental and the original criteria
  continue to apply.

See the [Phase 9 acceptance register](phase9_acceptance.md) for the
prerequisite release evidence.



Phase 10B ran 46 application tests and four Edge tests with zero failures or
skips, plus three frontend unit tests. The 41 prior application cases were
retained. The historical attack workflow suites were outside this
application regression scope. The [SHAP qualification report](phase10b_shap_qualification.md)
records the candidate comparison, resource checks and scientific limitations.

## Step 10B closure

Final independent approval was reported after the reviewer verified all 34
payload hashes, the 19-file patch round-trip, frozen evidence bindings,
prior-use exclusions, full-training-partition background sampling, and
qualification arithmetic. All 16 independent qualification-gate and
release-verification checks passed. Separately, local execution passed
46 application tests, four Edge integration tests and three frontend unit
tests.

The qualified configuration is SHAP 0.51.0 PermutationExplainer with a
nominal budget of 16, a 32-row empirical training reference sampled from
the full eligible partition, and raw positive-class probability as the
target. Completeness passed 12/12, replay comparisons passed 6/6 and rank
comparisons were defined for 6/6. Median between-seed absolute-attribution
Spearman was 0.932757. The maximum absolute residual was approximately
1.2849e-12. Maximum replay error and numerical failures were both zero.

Approval covers numerical and localhost application qualification for the
fixed model, empirical reference and tested originals. Capture-held-out
generalization and operational detector validity remain unestablished.
Historical datasets, checkpoints, prior qualification records and results
were preserved at Phase 10B closure.

The archive EVASIGHT_Phase10B_Independent_Review.zip was verified at closure
with SHA-256 d2bb8dea75e7ebe52ea65bf5d1125bb59c60d656ba18b86a6cb57697a213fc7c.
The 19 reviewed working-tree files matched the archive byte for byte
before the two closure records were updated.

## Step 10C independent qualification

The first frozen expanded empirical-neighborhood LIME
candidate passed 10/12 distinct checks, with six defined rank comparisons,
six exact replays and zero incomplete or numerical failures. Both failed
checks exceeded the anchor-error threshold on the same original. The
guarded LIME capability stayed experimental after that run. See the
[Phase 10C evidence](phase10c_lime_results.md).

### Step 10C anchor-weighted follow-up

Phase 10C received final independent approval. The qualified method is
anchor-weighted empirical-neighborhood LIME with 25% anchor fitting weight
and a free intercept. Local experiments passed 12/12 development, 12/12
untouched validation and 12/12 fresh qualification checks. The fresh
cohort had median held-out weighted R? 0.8567417496366396, maximum anchor
error 0.025564505801692117 and median attribution-rank correlation
0.9492818889970789. All six same-seed replays were exact, all six rank
comparisons were defined and there were zero numerical failures.

Independent review verified 53 payload checksums and the 31-file patch
round-trip, checked arithmetic for 126 recorded LIME calls, passed 24
qualification and integrity checks, and confirmed byte-for-byte
preservation of the 12 original Phase 10C artifacts. Those review checks
are separate from local experiment execution. The approved archive is
`EVASIGHT_Phase10C_Followup_Independent_Review.zip` with SHA-256
`a4b8a2971221f73826fd699eb7dc2aa08fd6a7bda70fa4153e1ae21b783cf40c`.

The guarded application displays raw positive-class explanations and
checks each result's fidelity and anchor error. Phase 10B Permutation
SHAP and Phase 10A safeguards remain in effect. Capture-held-out
validation and operational detector effectiveness remain open.
[Follow-up evidence](phase10c_followup_v1_results.md).


## Phase 10D operational validation

Phase 10D is open. The primary cohort eligibility gate is unmet. No primary outcomes were opened and no operational detector was promoted. The measured secondary diagnostic is historical classification-failure screening. [Evidence](phase10d_operational_validation_report.md).

The expanded IoT-23 v1 audit yields seven candidate collection contexts
after exact-event and gateway grouping, reduced to six because the publisher
READMEs indicate the same device for captures 34 and 60. Zero independent groups
are verified against the seven-group requirement.

No partitions or model evaluations were performed. The 30-million-flow
audit was not repeated. [Provenance assessment](audit/phase10d_iot23_provenance_assessment_v1.json),
[group eligibility v3](audit/phase10d_expanded_group_eligibility_v3.json).

TON_IoT remains a public lead for a separate dataset-native intrusion
classification study, not an eligible replacement cohort. Public aggregate
support does not establish the required per-group class support or
independent capture/session IDs. Its labels do not identify independently
adjudicated evasion. No TON_IoT tables were acquired or inspected.
[Dataset comparison](phase10d_public_dataset_alternatives_assessment.md).
[Expanded benchmark results](phase10d_expanded_benchmark_results.md).

The proposed scope-limited development closure is pending independent
review and Sharath's explicit approval. The acceptance matrix keeps the
native and operational evidence gates open.
[Final disposition](PHASE10D_FINAL_DISPOSITION.md).



## Phase 10D evidence search update — 24 December 2026

The evidence search found no newly eligible benchmark or operational evasion cohort. Fully verified independent evaluation groups remain 0; the IoT-23 candidate upper bound remains six against the unchanged seven-group requirement. CTU-13 reuses host identities across scenarios; CTU-IDSEVAL-6 has only six captures; CICIoT2023 and TON_IoT do not publicly establish the required row-to-group keys. CIC IoT-DIAD 2024 is a promising metadata lead because it publishes device-labeled packet data and a separate flow table, but its flow-to-device/session crosswalk and per-group class support are not established; no registered download was attempted. Public DARPA E5 labels a lab engagement, LANL publishes linked host/network telemetry without the required adjudicated concealment endpoint, and other incident/IDS labels do not satisfy the operational evasion definition. No datasets were acquired and no model outcomes were opened. Details and verified source links: [Phase 10D evidence resolution](phase10d_evidence_resolution_2026-12-24.md).


## Phase 10F

Engineering checkpoint complete. Historical replay and independent acceptance remain open. See [recovery evidence](PHASE10F.md).
