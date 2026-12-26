# Shared research next steps after PR #56

Both SharathDT76 and LIKITHSJ remain active collaborators. PR #56 is merged, but its retrospective analysis does not close Phase 10D independent operational validation. The Phase 10D scientific acceptance criteria remain unchanged; Phase 10E–10J have not started. Temporary handover remains postponed.

## Shared contributions to preserve

- Sharath: conservative pilot and paired SHAP analysis; Phase 5 statistical analysis; Phase 6 prospective validation; Phase 7–9 application, original-record prediction parity, and security/release evidence; qualified Phase 10B permutation SHAP; qualified Phase 10C anchor-weighted empirical LIME; current Phase 10D data intake, group audits, native metadata checks, operational audit, results, and limitations.
- Likhith: PR #56 instability analysis and code; fixed-FPR analysis; grouped near-copy evaluation; missed-attack and raw-feature controls; CIC and UNSW MLP extensions; DeepSHAP comparison; related-work, STATUS, and manuscript contributions.

Keep provenance and authorship attached to the relevant commits and records. Do not turn PR #56's exploratory benchmark into an operational claim.

## Coordinated sequence

1. Likhith supplies the PR #56 recovery packet listed in `PR56_RESEARCH_ARTIFACT_RECOVERY_REGISTER.md`. Hash files before inspection and map each table to its exact run/model/split/threshold lineage.
2. Sharath and Likhith jointly review semantic overlap in `docs/STATUS.md`, `paper/06_instability.md`, and manuscript sections. Resolve the PR #56 raw-margin SHAP versus calibrated-score interpretation and explain the validation-target/test-FPR gap without weakening existing criteria.
3. Jointly resolve PR #17's outstanding dataset decision register feedback: approvals, current paths, Attempted-row/dedup policy, `total_tcp_flow_time`, CIC-IDS2018 source, and proposed scope. Keep unresolved entries labelled proposed.
4. Complete Phase 10D independent validation only when its preregistered independent-group, cohort, provenance, and application gates can be assessed from authorized evidence. Do not claim completion from retrospective PR #56 findings.
5. Review the published stacked Phase 5–9 PRs sequentially (#51, #52, #53, #54, #55) against their current bases and preserve each PR's existing history. The local candidate proves a clean textual merge with current main, but it is not approval to alter or publish those branches.
6. Start Phase 10E only after the Phase 10D disposition is scientifically supported and explicitly agreed. Until then, maintain the six-phase roadmap and existing qualified capabilities.

## Current decision boundary

This candidate is local, isolated, and reviewable. No remote branch, PR base, GitHub discussion, or existing published development branch was changed. Independent review and explicit approval remain required before any publication or integration outside the candidate.
