# Application testing

Run these checks from the repository root after installing the application
dependencies. Browser tests use the running localhost application and
Microsoft Edge.

`start_evasight.ps1` sets `PYTHONPATH` to `src` itself, because prediction
workers import the `evasight` package. Set it by hand, as below, when running
tests or starting Uvicorn directly. The launcher uses `EVASIGHT_PYTHON` if
set, then `.venv` in this workspace, then `.venv` in a neighbouring
`evasight-ml-research` folder. Run it with `-CheckOnly` to test the setup
without starting the application.

```powershell
$env:PYTHONPATH = "$PWD\src"
.\.venv\Scripts\ruff.exe check --no-cache application
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider application/tests tests
npm.cmd --prefix application/web run build
npm.cmd --prefix application/web run lint
npm.cmd --prefix application/web test
npm.cmd --prefix application/web run test:browser
```

| Check | Recorded result |
| --- | --- |
| Backend and research suite | 175 passed, including four API tests and all 171 existing research tests. |
| API fixtures | Catalog/schema, missing and tampered artifacts, read-only methods, bounded pagination and filtering, nulls, unknown or traversal-like requests, host and CSV handling passed. |
| Ruff and TypeScript | Passed. |
| Frontend lint and unit tests | ESLint passed and three unit tests passed. |
| Browser integration | Three Playwright tests passed on local Edge. All nine pages rendered without console errors in the normal-render test. |
| Interactions | Dataset selection, API-to-UI AUROC agreement, saved prediction pagination, LIME representation, archived condition and CSV download passed. |
| Mobile and empty state | Navigation opened and worked at a 390-pixel viewport. A simulated missing artifact produced a visible message. |

Normal-render screenshots and a mobile dataset screenshot are in the Phase 7
review package. The API test client emitted one dependency deprecation warning
about its httpx transport. No test failed. Classifier parity and live explanation
tests are outside this release because no execution surface is exposed.

## Phase 8 validation

| Check | Result |
| --- | --- |
| Evidence preflight | All seven registered artifacts verified. CIC-IDS2017 prediction capability reported qualified. |
| Backend, API and selected ML regression suites | 45 passed with one Starlette test-client transport deprecation warning. |
| Frontend | TypeScript and esbuild-wasm build passed. ESLint passed. Three unit tests passed. |
| Edge integration | Four passed against the real localhost backend at port 8766. |
| Browser coverage | Nine research pages and the execution workspace rendered. Prediction matched the archived API score. LIME displayed its failed-quality warning. SHAP, cancellation, JSON export, CSV export and mobile navigation worked. |
| Guard coverage | Real Windows worker deadline and pre-cancellation verified in backend tests. API concurrency, timeout mapping, malformed requests and experimental failure exports covered by fixtures. |

The Python run covered application/tests and the existing MLP, split, loader
and improved CIC-IDS2017 loader tests. Other research suites are outside this
Phase 8 validation run. Browser screenshots are in the independent review ZIP.

## Release closure audit

| Check | Result |
| --- | --- |
| Python collection | 180 collected in 3.22 s, five more than the Phase 7 baseline of 175 passing tests. |
| Python execution | 73 passed, zero failed and zero skipped among executed tests. The main run took 12.30 s and emitted one Starlette httpx transport deprecation warning. Two search fail-closed checks took 1.61 s. |
| Exclusions | 107 collected cases were not executed. The main run excluded historical perturbation, UNSW perturbation and evasion-search suites. The separate search run exercised only the two tests that verify nonzero searches are blocked. No tests or assertions changed. |
| Frontend | TypeScript and the production esbuild-wasm build passed through the PowerShell launcher. ESLint passed and all three unit tests passed. |
| Edge | Four passed in 16.3 s at the default localhost port 8765. Coverage included all ten pages, prediction, both experimental methods, warnings, cancellation, JSON and CSV downloads, missing evidence and mobile navigation. |
| Windows launch | PowerShell and CMD both reached healthy local-research mode on 8765. The harness stopped the process tree and verified port release after CMD. Interactive Ctrl+C shutdown was not independently verified. |
| Parity rerun | Both raw and calibrated scores matched exactly on all 32 originals. Max and median absolute difference were 0.0 and threshold agreement was 32/32 for both. |

## Phase 10C final closure validation

| Check | Result | Exit code |
| --- | --- | --- |
| Application regression | 53 passed, zero failures and skips. One Starlette HTTPX deprecation warning and three SHAP/Matplotlib pending-deprecation warnings. | 0 |
| Frontend unit tests | 3 passed, zero failures and skips. | 0 |
| Microsoft Edge integration | 4 passed in 19.1 s, zero failures and skips. Node reported that FORCE_COLOR overrides NO_COLOR. | 0 |
| Ruff, ESLint, standalone TypeScript and production build | Passed. Ruff covered the Phase 10C application and test files. | 0 each |
| Git whitespace check | Passed. Git reported checkout line-ending conversions and inaccessible user-level ignore configuration in the sandbox. | 0 |

Edge exercised the qualified SHAP and anchor-weighted empirical LIME
paths, including raw probability parity, per-result quality display,
JSON download, cancellation and job resource limits. LIME took 3.00 s
and used 1,355,202,560 bytes peak working set. SHAP took 8.08 s and
used 1,407,578,112 bytes. Local checks verified nine bound execution
inputs, seven viewer artifacts, and both release evidence bindings.
Historical attack-workflow and full project regression suites were
outside this application closure run. The independent review counts
are recorded separately in the [acceptance register](phase10_acceptance.md).

## Phase 10G regression, 2026-12-26

Baseline at `658d326`, then a full rerun with the fixes. Independent review is pending.

| Check | Before fixes | After fixes |
| --- | --- | --- |
| Python tests | 267 passed | 272 passed, including five launcher tests |
| Frontend unit tests, ESLint, TypeScript and build | Passed | Passed |
| Ruff on `application` | Passed | Passed |
| Edge tests, application started without `PYTHONPATH` set by hand | 3 passed, 1 failed | 6 passed, including two Overview tests |

The failure was a real defect. Prediction, SHAP and LIME workers could not import
`evasight`, because neither the launcher nor the environment provided `src`.

Ruff reports five style findings outside `application` (four import orders, one
list comprehension). They were left unchanged. Model artifacts, the qualified SHAP and
LIME methods and all acceptance thresholds were not modified.

### Phase 10G coverage matrix

Rerun after the coverage review: 322 Python tests, 3 frontend unit tests and
12 Edge tests passed with none skipped. Ruff on `application`, ESLint,
TypeScript and the production build passed. The Edge run used the application
started by `start_evasight.ps1`.

| Area | Covered by |
| --- | --- |
| Real prediction through the API, and archived parity on all 32 originals | `test_phase10g.py`, Edge |
| Feature order, missing columns, nonfinite values, positions out of range | `test_phase10g.py` |
| Damaged, missing or mismatched model files | `test_phase10g.py` |
| Missing evidence and wrong package versions, per method | `test_phase10g.py`, Edge |
| Malformed requests, cross-origin requests, size limits | `test_phase8.py`, `test_phase10g.py` |
| Timeout, cancellation, memory limit, busy worker, retry, job expiry | `test_phase8.py`, `test_phase10g.py`, Edge |
| SHAP and LIME quality gates and bound release evidence | `test_phase10b_shap.py`, `test_phase10c_*.py`, `test_qualification_gate.py`, Edge |
| Altered, oversized or missing evidence files | `test_api.py`, `test_phase10g.py`, Edge |
| JSON and CSV exports, formula-like cells, nonfinite table values | `test_api.py`, `test_phase10g.py`, Edge |
| Launcher checks, startup, shutdown, occupied port | `test_launcher.py`, `test_phase10g.py` |
| Datasets, splits, models and historical research workflows | `tests/` |

The review found two more defects, both fixed. A missing report document returned
HTTP 500 and now returns 404. If the service restarted during a job, the page stayed
on "Computing" with its buttons disabled. It now shows the error and allows a retry.

Not covered here: models other than the CIC-IDS2017 MLP (Phase 10E), security testing
and authentication (10H), deployment and operating systems other than Windows (10I),
browsers other than Edge, and Ctrl+C typed in the launcher window (the server's own
shutdown is tested). Acceptance requires independent reproduction and author approval.

### Phase 10G acceptance

Sharath D T repeated the Python and Edge suites on 2026-12-26 at `2549087`: 322 and
12 passed, matching the recorded run. Sharath D T then accepted Phase 10G. The repeat used
the same computer and Python environment, so it does not show portability to
another machine. That remains with Phase 10I. Phase 10D stays scientifically open.
