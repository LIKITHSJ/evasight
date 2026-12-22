# Phase 10 acceptance register

| Step | Disposition | Scope |
| --- | --- | --- |
| 10A | PASS. Final independent approval received. | Strict explanation qualification record validation and separate viewer, inference and shared readiness checks. |
| 10B SHAP numerical qualification | PASS. Final independent approval received. | Qualified fixed-reference PermutationExplainer raw-probability configuration. Twelve distinct checks, six replays and six defined rank comparisons passed. |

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
were preserved. Step 10C has not started.

The archive EVASIGHT_Phase10B_Independent_Review.zip was verified at closure
with SHA-256 d2bb8dea75e7ebe52ea65bf5d1125bb59c60d656ba18b86a6cb57697a213fc7c.
The 19 reviewed working-tree files matched the archive byte for byte
before the two closure records were updated.
