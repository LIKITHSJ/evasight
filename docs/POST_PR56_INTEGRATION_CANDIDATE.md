# PR #56 integrated candidate review

Review checkpoint: 2026-12-24 (Asia/Kolkata)
Candidate path: `C:\Users\Sharath\AppData\Local\Temp\evasight-pr56-integration-candidate`
Candidate branch: `integration/pr56-candidate` (local only)
Active workspace branch was not modified by candidate integration.

## Source and ancestry

- Remote `main`: `ef6501f5f92e0160ecdeec669b16a687f9960433` (PR #56 merge; PR #50 merge is ancestor `bf0a280e24a632973e0c069b052a8c0fe16ff7f6`).
- Published Phase 10 head: `f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5`.
- Local merge commit: `c8ccd58de5c66c9a44b55583e7f047f50495ced8`, parents in order `ef6501f5f92e0160ecdeec669b16a687f9960433` and `f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5`.
- Local Phase 10D snapshot: `f2a08d031cd6a3ce85c48d1e9be3fadc605d345d`, parent `c8ccd58de5c66c9a44b55583e7f047f50495ced8`.
- The Phase 5, 6, 7, 8, 9 and 10 refs form the published ancestry chain. PR #51 through #55 heads are ancestors of the Phase 10 head. The candidate therefore preserves that branch history, current `main`, merged PR #56, and all backed-up uncommitted Phase 10D files.
- PR #50 and #56 remain represented through the main ancestry. No published branch was changed; candidate commits exist only in this clone.

## Conflict and contribution assessment

The three-way merge of current main with the Phase 10 branch completed without path conflicts. Git auto-merged the overlapping `docs/STATUS.md` edits. README and paper files also combine the main/PR #56 and Phase 5–10 histories without textual conflict. These files still need collaborator review for scientific wording and provenance before publication; clean text merging does not decide scientific meaning.

Preserved work includes Sharath's conservative pilot and paired SHAP research, Phase 5 statistical analysis, Phase 6 prospective validation, Phase 7–9 application and qualification history, qualified Phase 10B permutation SHAP and Phase 10C empirical LIME, current Phase 10D investigations and limitations. Likhith's PR #56 retrospective instability analysis, fixed-FPR results, missed-attack and raw-feature controls, DeepSHAP comparison and manuscript additions remain in main. PR #56 does not satisfy Phase 10D independent operational validation. Existing thresholds and acceptance criteria were not changed.

A behavior-preserving PR #56 test cleanup changed `zip(sizes, sizes[1:])` to `itertools.pairwise(sizes)` in `tests/test_load.py`; its three tests and scoped Ruff check pass. This syntax is supported by Python 3.10.

## Candidate validation

- `application/tests`: 87 passed, four deprecation warnings.
- Safe merged-main/PR subset: 55 passed, two SHAP/NumPy warnings; includes all nine PR-added tests. Existing processed data was read from the untouched active workspace during `test_split`.
- Frontend unit tests: 3 passed.
- ESLint: passed.
- TypeScript check and production build: passed.
- Edge browser suite: 4 passed against the candidate service on localhost port 8767. LIME: 3.516 s / 1,368,301,568 peak bytes; SHAP: 7.687 s / 1,402,028,032 peak bytes.
- Candidate startup and readiness: `/api/health`, `/api/readiness`, `/api/readiness/inference` all returned 200; inference state qualified.
- Candidate evidence registry: all seven artifacts verified. Qualified Phase 10B permutation SHAP and Phase 10C anchor-weighted empirical LIME bindings passed. Prediction-only parity passed for all 32 registered original positions.
- Ruff over the 49 Python files changed relative to main: passed. A broader repository Ruff scan surfaced five unrelated pre-existing findings in `scripts/check_ready.py`, `src/evasight/attacks/validity.py`, `src/evasight/data/loader_cic2017_improved.py`, `src/evasight/models/gbdt.py`, and `tests/test_loader_cic2017_improved.py`; no changes were made to those files.
- Python 3.10 grammar parsed for all 49 changed Python files. Dependency metadata still rejects Python 3.10 because `annotated-doc==0.0.7` requires >=3.11. Pins resolve on Python 3.11 metadata, but a 3.11 runtime is not installed. Runtime was Python 3.13.5; `pip check` is clean.
- `git diff --check` passed.

Historical perturbation, UNSW perturbation, attack-generation and search-gate test modules were excluded. No attack or search workflow was run. PR description's 160 passed / 4 skipped was not reproduced as a whole.

## Remote PR state

At inspection, main remains `ef6501f5f92e0160ecdeec669b16a687f9960433`. PR #50 is merged at `bf0a280e24a632973e0c069b052a8c0fe16ff7f6`; PR #56 is merged at `ef6501f5f92e0160ecdeec669b16a687f9960433`. PRs #51–#55 remain open and stacked: #51 Phase 4→5, #52 Phase 5→6, #53 Phase 6→7, #54 Phase 7→8, #55 Phase 8→9. Their exact heads/bases are recorded in `branch_ancestry.txt` within the review archive. No new active PR from Likhith was present; PR #56 is his latest contribution in the inspected PR list.

PR #17 remains open with `CHANGES_REQUESTED`, no outstanding review request, head `e8652dd583fdca62eb9f1114eb47c308c7918735`, base main. Likhith's review raises unresolved dataset policy and provenance points. It is outside the PR #51–55 ancestry; resolve it jointly before promoting any affected dataset decision or manuscript claim.

## Scientific limits and next action

PR #56 reports null or inconclusive fixed-FPR instability gains, with test FPR 4.1–5.5% after a validation-selected 1% target. Near-copy grouping changes the apparent result; missed attacks and raw-feature controls indicate traffic/class signal; models share one test set. The paper's secondary classifier uses a test-derived cohort, not sealed external evaluation. SHAP explains raw margins/logits while the operating threshold uses calibrated probability. Exact result outputs and per-seed historical bundles remain missing, so table-level independent recalculation is unavailable.

Recommended next step: Likhith supplies a checksum-verifiable PR #56 evidence packet; Sharath and Likhith jointly resolve PR #17's dataset policy and review overlap in STATUS/manuscript; then complete review and merge the existing #51–#55 stack sequentially under normal approvals. Keep Phase 10D acceptance unresolved and Phase 10E unstarted. Temporary handover remains postponed.

## Preservation and review state

The complete active working-tree backup at `C:\Users\Sharath\OneDrive\Desktop\EVASIGHT_Pre_PR56_Integration_Backup.zip` contains 56 SHA-256-verified modified/untracked files (backup SHA-256 `7bd3a38153404d3813f5723bb8eecbfa36cbed087a7d04362251feceda585a07`, 168,218 bytes). All 56 paths are represented in the local candidate snapshot commits; the active branch and working tree were not altered. Credentials, virtual environments, datasets, and model binaries were excluded from the backup.

The stale `pr56-validation` worktree registration was left unchanged after Git's prune dry run identified a missing worktree gitdir and supported cleanup previously failed with Windows `Invalid argument`. The isolated clone was used as authorized. No remote ref or PR was changed.

## Independent-review STATUS correction

The follow-up reviewer found that the Phase 10D STATUS snapshot omitted Likhith's merged PR #56 section and left the old 42-feature UNSW result unqualified. The candidate now restores the section title `Explanation stability test at scale (2026-12-24)`, PR #56 provenance, grouped-near-copy and fixed-FPR findings, and the retrospective-evaluation limitations. The UNSW row now records the updated 40-feature, three-seed result (AUC 0.9647; benign FPR 21.4–23.4%; evasion 3.11% / 8.21%, with 7.06–9.10% at eps 1.0). The older 42-feature values are labelled historical and superseded. Phase 6's development-only explanation-quality limitations are explicitly distinguished from Phase 10B/10C bounded localhost qualifications. Neither PR #56 nor those explanation qualifications are described as operational evasion-detection validation.

A preservation inventory compares SHA-256 hashes for every path in the original 56-file backup. It classifies 53 as byte-identical, two prior review-report files as intentional trailing-whitespace normalization, and `docs/STATUS.md` as the intentional semantic reconciliation. The comparison of the eleven PR #56 changed files against merged main shows no other lost PR contribution: only `docs/STATUS.md` is reconciled, while the `tests/test_load.py` change is the approved behavior-preserving `pairwise` fix. No application source, model binding, qualification record, scientific output or dependency manifest changed from the prior candidate.

The two independently reviewed archives remain intact: backup SHA-256 `7bd3a38153404d3813f5723bb8eecbfa36cbed087a7d04362251feceda585a07`; prior candidate review SHA-256 `9ec4a8ff908fba96be46403223a43d47bb3e56dbd60889496965222c0a8aa7ce`.
