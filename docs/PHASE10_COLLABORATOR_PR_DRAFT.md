# Phase 10 qualified localhost explainers and Phase 10D research handover

**To @LIKITHSJ**

This is the proposed shared Phase 10 completion PR. Sharath is
temporarily pausing development while Likhith continues for a few days;
Sharath will then resume. Both remain active collaborators, with shared
responsibility for all remaining development. This is not a permanent
handover or ownership transfer. The recommended base is
`sharath-phase9-production-qualification` and the head is
`sharath-phase10-completion`. The existing [Phase 9 PR #55](https://github.com/LIKITHSJ/evasight/pull/55)
targets the Phase 8 branch. Git ancestry places the current approved
Phase 10 head three commits beyond the Phase 9 tracking base. Using
that parent keeps the review focused on Phase 10.

## What this adds

- Phase 10A strict record checks and separate viewer, inference and
  shared readiness surfaces.
- Independently qualified fixed-reference Permutation SHAP and
  anchor-weighted empirical LIME for the registered CIC-IDS2017 full
  MLP. The localhost app presents scores, explanations, per-result
  status and export under the existing worker safeguards.
- Phase 10D prospective metadata intake, public-flow provenance,
  disk-backed audit, grouping assessment and a documented scientific
  stop at the eligibility gate.

## Research findings

The 15-table IoT-23 audit measured 30,423,390 flows. Nine captures
met preliminary class support, with seven candidate collection
contexts or six under the host-reuse assumption. Zero independent
groups were verified against seven required. The native benchmark,
calibration, explanations and review ranker were gated. No independently
adjudicated operational evasion cohort was found in the sources reviewed.
The separate exposed CIC-IDS2017 diagnostic found 515 raw-margin,
232 calibrated-margin and 12 random benchmark disagreements at 1%
review. [Phase 10D decision](PHASE10D_FINAL_DISPOSITION.md).

## Verification

Local checks verified the checkpoint, durable data backup and active
CIC-IDS2017 bindings. The application suite passed 87 tests and the
frontend and Edge suites passed three and four respectively. ESLint,
TypeScript, production build and scoped lint passed. The broader
application/scripts lint scan flagged an existing C419 in
`scripts/check_ready.py`. Historical workflow coverage and production
deployment remain open.

## Where to continue

Review the [portable collaborator checkpoint](EVASIGHT_COLLABORATOR_HANDOVER.md)
first. Likhith should work on a separate continuation branch based on
the verified shared head, recording the base commit and progress in the
shared repository record. Preserve the current Phase 10D checkpoint and
coordinate reviewed commits before synchronization. When Sharath
resumes, both collaborators should inspect the branches, evidence and
PR stack, reconcile changes without overwriting work, and agree on the
next scope. After Sharath explicitly authorizes Phase 10E, begin by inventorying
the remaining MLP and XGBoost model bundles against their source,
preprocessing and holdout lineage. The other roadmap items are 10F
historical artifact recovery, 10G comprehensive regression and
integration, 10H production security and authentication, 10I deployment
and installation, and 10J manuscript and production release.
[Detailed roadmap](PHASE10_REMAINING_ROADMAP.md).

## Reviewer checklist

- [ ] Verify the review archive manifest and apply the complete patch
  against the approved Phase 10C commit in a disposable checkout.
- [ ] Reconcile the flow totals, preliminary class support, exact-event
  overlap, gateway pairs and conditional host link.
- [ ] Verify all five intake defect classes and the legacy refusal.
- [ ] Verify qualified CIC-IDS2017 bindings and review the application
  and browser test records.
- [ ] Confirm that native and operational promotion gates stay open
  and that the proposed limited closure requires Sharath's approval.
- [ ] Verify the recovery instructions, roadmap dependencies and PR
  stack before publication.
