# Evasight collaborator handover

Likhith, Sharath is temporarily pausing development while you continue
for a few days. Both of you remain active collaborators and share the
remaining work; this document records a short-term working checkpoint,
not a transfer of ownership or exclusive responsibility. Start with the
[Phase 10D decision and acceptance matrix](PHASE10D_FINAL_DISPOSITION.md),
then review the [remaining roadmap](PHASE10_REMAINING_ROADMAP.md) and
the independent-review package. Phase 10D's open scientific gates retain
their original evidence requirements. Do not start Phase 10E without
Sharath's explicit authorization.

## Purpose and implementation history

Evasight studies intrusion classification on original network flows,
retrospective stability of explanations on paired observations, and
whether explanations can help prioritize prediction review. A benchmark
label disagreement, paired attribution change, and independently
confirmed evasion are distinct outcomes.

| Milestone | Sharath's work and its status |
| --- | --- |
| Early ML research and full MLP | Built preprocessing and split audits for the benchmark datasets, baseline and full-model training, prediction consistency checks, explanation analyses and research records. Historical results have dataset- and lineage-specific limitations. |
| Phase 4 | Reconciled conservative paired research, corrected historical evidence and documented how few eligible pairs survived. |
| Phase 5 | Added descriptive, sensitivity-aware paired analysis and manuscript evidence. Small selected groups limit inference. |
| Phase 6 | Established the prospective protocol and prior-use controls. Zero eligible independent archived pairs were recovered. Original-flow explanation work proceeded as a separate question. |
| Phase 7 | Built the React/TypeScript research dashboard, FastAPI backend, and read-only catalog with evidence and capability status. |
| Phase 8 | Bound the CIC-IDS2017 full MLP, preprocessor and reference artifacts. Qualified numerical inference parity on 32 registered originals and added guarded jobs with initially experimental explainers. |
| Phase 9 | Added resource and readiness qualification, historical recovery inventory, and replay checks. Production auth and deployment remained open. |
| Phase 10A, approved `0788398` | Added strict input validation and separated availability, qualification and readiness. |
| Phase 10B, approved `837cd96` | Qualified fixed-reference Permutation SHAP on raw positive-class probability for the registered CIC-IDS2017 full MLP. |
| Phase 10C, approved `f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5` | Qualified anchor-weighted empirical LIME after the initial 10/12 candidate failed two anchor checks. The accepted 25% anchor-weight fit with free intercept passed 12/12 in each of development, untouched validation and fresh qualification. Six exact replays, median rank correlation 0.94928, maximum anchor error 0.025565 and median held-out weighted R² 0.856742. The weight reduced median effective fitting sample size from 2,146 to 15.93. Anchor accuracy is in-sample and held-out fidelity is local to the defined neighborhood. |
| Phase 10D, investigation complete; disposition pending review and approval | Sharath audited historical disagreements; designed prospective review and native benchmark protocols; implemented strict intake, resumable bounded public-flow acquisition, disk-backed aggregation and group assessment. The proposed scope-limited closure preserves all open scientific gates. |

Use the [status chronology](STATUS.md), [Phase 9 handoff](phase9_handoff.md),
[acceptance register](phase10_acceptance.md), [experiment log](../paper/experiment_log.md)
and Git history to trace implementation and approvals. The original
Phase 10C results and prior independent reviews preserve failed
candidates and numerical evidence.

## Branches and review order

Sharath's current branch is `sharath-phase10-completion`. Its Phase 10D
changes are uncommitted. Likhith should preserve that shared checkpoint
and use a separate continuation branch (recommended:
`likhith-phase10-continuation`) based on the verified current shared
head. Do not publish, rebase, or overwrite Sharath's uncommitted work.
Before branching, agree on the exact base commit and record it in the
shared progress log. Keep each person's changes on their own branch and
integrate by reviewed commits or a clean cherry-pick/merge after both
collaborators inspect the diff. Do not force-push.

The open stack verified on GitHub is below, ordered from base toward
the handover. The Phase 10 branch is three approved commits ahead of its
local Phase 9 tracking base, plus the uncommitted Phase 10D work.

| PR | Head | Base |
| --- | --- | --- |
| [#50](https://github.com/LIKITHSJ/evasight/pull/50) | `sharath-full-mlp-explainability` | `main` |
| [#51](https://github.com/LIKITHSJ/evasight/pull/51) | `sharath-phase5-statistical-analysis` | `sharath-full-mlp-explainability` |
| [#52](https://github.com/LIKITHSJ/evasight/pull/52) | `sharath-phase6-prospective-validation` | `sharath-phase5-statistical-analysis` |
| [#53](https://github.com/LIKITHSJ/evasight/pull/53) | `sharath-phase7-application-development` | `sharath-phase6-prospective-validation` |
| [#54](https://github.com/LIKITHSJ/evasight/pull/54) | `sharath-phase8-final-application-release` | `sharath-phase7-application-development` |
| [#55](https://github.com/LIKITHSJ/evasight/pull/55) | `sharath-phase9-production-qualification` | `sharath-phase8-final-application-release` |
| Proposed | `sharath-phase10-completion` | `sharath-phase9-production-qualification` |

[#17](https://github.com/LIKITHSJ/evasight/pull/17) is a separate
dataset-decision PR against `main`. Use `git branch -a` and
`git log --graph --oneline --all` to inspect older research and
collaborator branches without modifying the stack.

## Measured Phase 10D results

The exposed CIC-IDS2017 cache had 878 disagreements among 274,132
benchmark observations. At a 1% review budget, raw margin found 515,
calibrated margin 232 and fixed random 12. These are historical
classification outcomes. The first IoT-23 v1 audit screened 1,211,383
flows and found four class-supported captures. Independent review
verified its 44 payloads, 34-file patch, arithmetic and synthetic v2
rejections. The enlarged audit covered 30,423,390 flows in 15 tables
(8,785,649 benign, 21,637,741 malicious, zero unknown or ambiguous),
in 1,124.78 seconds with 266,051,584 bytes peak working set and a
1,473,830,912-byte final index. Nine captures met preliminary class
support. Seven candidate contexts remain, or six under the conditional
host linkage. Zero independent groups are verified. Native training,
calibration, independent prediction review and operational detector
qualification remain gated. The expanded work is pending independent
review. [Decision and acceptance matrix](PHASE10D_FINAL_DISPOSITION.md).

## Run the application on a separate workstation

Clone the repository and check out the approved ref appropriate to
your review. The proposed Phase 10D changes are available in the review
archive until explicitly published. For offline patch review, use a clean
disposable checkout at the approved Phase 10C commit and run
`git apply --check complete.patch` before applying the patch.

From the repository root on Windows, use Python 3.11, Node.js/npm and
Microsoft Edge. A fresh clone needs its own virtual environment.

```powershell
py -3.11 -m venv .venv
./.venv/Scripts/python.exe -m pip install -e ".[dev]"
./.venv/Scripts/python.exe -m pip install -r application/requirements.txt
npm.cmd --prefix application/web ci
./start_evasight.cmd
```

Open `http://127.0.0.1:8765`. The launcher builds the frontend,
runs `application.phase8_preflight` and starts FastAPI on loopback.
On environments where the Windows launcher is unavailable, install
the same Python and Node dependencies and use the corresponding
virtualenv Python executable for preflight and
`python -m uvicorn application.server:app --host 127.0.0.1 --port 8765 --limit-concurrency 16`
after `npm --prefix application/web run build`. Windows is the
qualified environment.

`application/server.py` serves the API and frontend.
`application/catalog.json` and `application/evidence.py` bind
historical evidence. `application/phase8_model.py` binds the active
MLP and ordered data. `phase8_api.py`, `phase8_guard.py` and
`phase8_worker.py` enforce registered inputs, one cancellable job,
two cores, 30 seconds and 2 GiB. Phase 10B/10C release modules bind
the qualified explainers and retain per-result checks. The React UI
shows raw and calibrated probabilities, attributed features,
capability and outcome status, and JSON export. IoT-23 has no runtime
integration. Public access requires the Phase 10H and 10I gates.

## Obtain local data and artifacts

- Start with the repository-relative paths and SHA-256 values in
  [the inference bindings](../application/phase8_model.py) and
  [viewer catalog](../application/catalog.json). The registered bundle
  needs CIC-IDS2017 train/validation/test Parquet, the MLP checkpoint,
  fitted preprocessor, safe NPZ predictions, prior-use ledger and prior
  evidence. The seven viewer artifacts have separate checksum bindings.
  An authorized transfer of the exact files is the direct recovery
  route. Validate before loading serialized artifacts. If a rebuild
  differs, keep it separate and requalify it under change control.
- Obtain source data from the [CIC-IDS2017 publisher](https://www.unb.ca/cic/datasets/ids-2017.html),
  [CSE-CIC-IDS2018 registry](https://registry.opendata.aws/cse-cic-ids2018/)
  and [UNSW-NB15 publisher](https://research.unsw.edu.au/projects/unsw-nb15-dataset)
  subject to their terms. Use the project preprocessing and
  [reproducibility records](../paper/reproducibility.md). Availability
  of a source dataset does not recover a precise prior model, split or
  explanation artifact. See the [historical recovery inventory](audit/phase9_recovery_request.csv).
- IoT-23 v1.0.0 is the [CC BY 4.0 public release](https://zenodo.org/records/4743746).
  Recover exactly the 15 precomputed flow tables and READMEs using
  [initial receipts](audit/phase10d_executed_iot23_v1.json) and
  [expansion receipts](audit/phase10d_expanded_acquisition.json), which
  list per-file source URLs, sizes and SHA-256. If an authorized copy of
  the durable backup is available, verify its manifest and set the
  local root yourself. Its three SQLite indexes are optional for
  reviewing the completed grouping. Keep the saved aggregate results.
  No raw packets, executables, Python environment or node_modules are
  needed to transfer the Phase 10D evidence. The review archive does
  not transfer the ignored local datasets or bound binary artifacts.

## Verification and open risks

### Temporary collaboration and resumption

For Likhith's few-day continuation, update a shared progress record in
the repository with date, collaborator, branch and base commit, files or
phase touched, commands and results, unresolved decisions, and next
smallest action. Commit only work that is ready for review; coordinate
the intended base and PR stack with Sharath before publication. Keep
scientific evidence and acceptance criteria unchanged, and do not
represent 10D scientific acceptance as passed.

When Sharath resumes, first fetch and inspect both branches, compare
their ancestry and worktrees, read the progress record and latest
evidence, and verify the current PR stack. Reconcile Likhith's reviewed
commits into the shared continuation point without overwriting either
collaborator's work. Then agree together on the next authorized scope.
The six planned subphases 10E–10J and the deferred Phase 10D scientific
requirements remain shared responsibilities.

```powershell
./.venv/Scripts/python.exe -m pytest application/tests -q
./.venv/Scripts/python.exe -m ruff check application
./.venv/Scripts/python.exe -m scripts.validate_phase10d_intake_v2 MANIFEST EVIDENCE_DIRECTORY
./.venv/Scripts/python.exe -m scripts.assess_phase10d_expanded_groups docs/audit/phase10d_expanded_flow_audit.json docs/audit/phase10d_expanded_group_context.json
npm.cmd --prefix application/web run test
npm.cmd --prefix application/web run lint
npm.cmd --prefix application/web exec -- tsc --noEmit --project application/web/tsconfig.json
npm.cmd --prefix application/web run build
npm.cmd --prefix application/web run test:browser
git diff --check
```

Run Edge with the loopback service active. Use the dedicated Phase 10D
regressions for intake and grouping and the existing release gates for
SHAP/LIME integrity. The broader historical workflow regression,
additional models, production auth and public deployment qualify
separately. Track missing artifacts, device and session provenance,
feature/label dependence, holdout reuse and unknown independent power.
Start an operational study only if existing authorized adjudications,
matched controls and the prescribed independent freeze can be secured.
