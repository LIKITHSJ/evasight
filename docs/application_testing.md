# Application testing

Run these checks from the repository root after installing the application
dependencies. Browser tests use the running localhost application and
Microsoft Edge.

```powershell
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
