# Post-PR #56 integration plan

**Status:** comparison only; no branch integrated, rebased, pushed or retargeted.
**Current main:** `ef6501f5f92e0160ecdeec669b16a687f9960433`.
**Local Phase 10:** `f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5`.

## Protected state

The active worktree remains on `sharath-phase10-completion` at `f2dce3f...`, with the existing Phase 10D changes uncommitted: nine modified tracked files and untracked Phase 10D tests, docs, audit data and scripts. No reset, stash, overwrite or integration was done.

Before fetching, a preservation ZIP was created in the user temp directory with 53 modified/untracked files and a SHA-256 manifest recording branch and HEAD. The active application implementation was not changed. A detached worktree `.review_worktrees/pr56-main` was created at `origin/main` (`ef6501f...`), inspected, then removed after copying reviewed source and diff evidence. It lacked ignored/local model and dataset bundles and PR #56 result outputs.

## GitHub and branch stack

PR #50 merged to main as merge commit `bf0a280...`; PR #56 merged as `ef6501...`. PRs #51â€“#55 are open, stacked, and each currently requests review from `LIKITHSJ`. PR #17 is an additional open dataset-decision PR against main with `CHANGES_REQUESTED`. PR #56 has no submitted reviews/comments and zero check runs/status contexts. Exact PR metadata and description are in [the independent review](LIKITH_PR56_INDEPENDENT_REVIEW.md) and the evidence archive.

| PR | GitHub base â†’ head | Base SHA â†’ head SHA | State |
| --- | --- | --- | --- |
| #50 | `main` â†’ `sharath-full-mlp-explainability` | `66e7aae...` â†’ `2d6515e...` | Merged as `bf0a280...` |
| #51 | `sharath-full-mlp-explainability` â†’ `sharath-phase5-statistical-analysis` | `2d6515e...` â†’ `3eaf3c8...` | Open |
| #52 | `sharath-phase5-statistical-analysis` â†’ `sharath-phase6-prospective-validation` | `3eaf3c8...` â†’ `38a4805...` | Open |
| #53 | `sharath-phase6-prospective-validation` â†’ `sharath-phase7-application-development` | `38a4805...` â†’ `5c0c179...` | Open |
| #54 | `sharath-phase7-application-development` â†’ `sharath-phase8-final-application-release` | `5c0c179...` â†’ `f65d560...` | Open |
| #55 | `sharath-phase8-final-application-release` â†’ `sharath-phase9-production-qualification` | `f65d560...` â†’ `e9870cc...` | Open |
| Phase 10 local/remote | Phase 9 â†’ `sharath-phase10-completion` | head `f2dce3f...`; three approved 10Aâ€“C commits after Phase 9 | Existing dirty worktree; no PR made here |
| #56 | `main` â†’ `likhith/feat-instability-test` | `bf0a280...` â†’ `dea853c...` | Merged as `ef6501...` |

Current main is 11 commits ahead and Phase 10 is 22 commits ahead by graph count; merge base is PR #50 head `2d6515e...`. This reflects PR #56 on main and Sharath's later phase chain.

## Duplicate and conflict assessment

- PR #50 head `2d6515e...` is an ancestor of current main through merge commit `bf0a280...`. PR #51's existing base is already represented in main; its diff remains Phase 5 only. Do not reapply PR #50.
- PR #56 is already in main; do not cherry-pick its nine commits or merge them again.
- PR #56 touched 11 paths in `configs`, `docs`, `paper`, `scripts`, `src` and `tests`. It did not touch Phase 10 FastAPI/React implementation or qualified explainer modules.
- Non-mutating `git merge-tree --write-tree origin/main <branch>` simulations returned success with no conflict markers for remote Phase 5, 6, 7, 8, 9 and 10 heads. This is only a Git content-merge check. Several `STATUS.md`/paper files overlap and still require semantic review.
- PR #51's base can remain the merged Phase 4 head: it is in main and does not duplicate Phase 4 in PR #51. The current stack bases are valid; no urgent base retarget is necessary.
- PR #56 research code is separate from the application runtime. Continue checking bindings and paths during each later integration; don't infer live-model qualification from a separate research loader.

## Recommended staged integration sequence

This is for a future authorized integration window, not an action to perform now.

1. Keep the dirty Phase 10 branch untouched and retain the verified preservation backup. Review these reports/archive independently.
2. Review PR #51 against its current Phase 4 base and confirm the diff is only Phase 5. Discuss overlap in `STATUS.md` and paper text with Likhith.
3. Integrate the stack in order: #51, then #52, #53, #54 and #55, each against its current parent. After each preceding PR is merged, inspect the next GitHub diff and evidence before proceeding. Do not retarget all PRs together.
4. Reconcile current main/PR #56 content during Phase 5/6 documentation review. The Git merge simulation is clean, but edits should preserve both histories and research meanings. Do not reapply PR #56 code or reset to main.
5. After Phase 9 is integrated/reviewed, compare Phase 10's base and head against the updated Phase 9. Preserve Phase 10Aâ€“C commits and qualified bindings. If the published Phase 10 branch needs a new parent, use a reviewed merge or a new continuation branch; do not rebase/force-push published history.
6. Run phase-specific tests in an isolated integrated checkout, inspect bindings and manifests, and obtain explicit authorization for any push, PR-base change or PR creation. No merge is automatic.

An alternative is to merge current main into the earliest open Phase 5 head. That would add PR #56 ancestry to that published branch and needs review/authorization. Since current bases are valid and merge simulations are clean, do not take that route without approval.

## Validation and limits

- The old `.venv` was broken because its configured Python 3.11.6 executable is missing. `py -0p` finds no registered interpreter; the existing Anaconda Python 3.13.5 is the usable interpreter found. The old venv was preserved at `%TEMP%\EVASIGHT_Broken_venv_20261224`; the verified replacement was promoted to the documented `.venv` path. Its recorded package pins, including SHAP `0.51.0` and LIME `0.2.0.1`, pass `pip check` and import checks. No Python lock exists; the archived environment inventory was used. PR code parses as Python 3.10, but exact dependency metadata rejects Python 3.10 because `annotated-doc==0.0.7` requires `>=3.11`. The pin set resolves for 3.11, but no 3.10/3.11 runtime test was possible.
- Active app validation: 87 Python tests passed, three frontend tests passed, lint and build passed, and all four Edge tests passed. Phase 8 preflight and evidence-bound Phase 10B/C SHAP/LIME bindings passed. LIME/SHAP guarded wall times were 3.747/7.951 seconds and peak working sets 1,374,584,832/1,395,621,888 bytes in the final clean Edge run on localhost port 8766. An earlier retry on port 8765 hit a stale listener and was discarded.
- Merged-main safe test subset: 55 passed, zero skipped. The `test_split` cases used already available processed data from the active workspace. It includes all nine PR-added tests. Historical perturbation/UNSW perturbation/search-gate files were not executed. The PR's reported 160 passed/four skipped was not independently reproduced. Ruff finds `RUF007` in `tests/test_load.py`; PR whitespace check passes.
- No exact PR result outputs exist. No `summary.json`/`instability.parquet` is present. Current local model paths do not satisfy the new loader's per-seed contracts; only one XGBoost bundle and an MLP bundle under a different directory name are present. Do not infer reproduction from the Markdown tables.
- PR #56 selects its threshold on validation benign scores, but reports 4.1â€“5.5% test FPR. The second-stage classifier uses cross-validation within a test-derived cohort, which is not a sealed external evaluation. SHAP contributions and the `margin`/`margin_sd` features are raw-margin values while the operating score is calibrated probability; interpretation remains unresolved.
- Main-to-Phase 5â€“10 merge simulations returned no textual conflicts, but STATUS/paper overlaps need semantic review. PR #56 does not touch qualified application implementation. No integration, base update, commit or push occurred.

## Recommended next task

Before integration or manuscript promotion, ask Likhith for a compact, checksum-verifiable PR #56 evidence packet: exact model/preprocessor/calibrator references, split hashes, run configs, all summary JSON and table-generation code. Jointly resolve raw-margin versus calibrated-score terminology. Retain exploratory claims until then. After review, integrate the existing PR stack sequentially under explicit authorization; Phase 10D remains scientifically open and Phase 10E unstarted.


