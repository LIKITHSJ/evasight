# Remaining Phase 10 roadmap

These six subphases, 10E–10J, are shared work for Sharath and Likhith.
Sharath is temporarily pausing development; Likhith will continue for a
few days, after which Sharath will resume. Both remain active
collaborators. Use a separate continuation branch for Likhith and keep
the shared progress record current. Start Phase 10E only after Sharath's
explicit authorization. Phase 10D's open scientific gates continue
under the [original protocols and disposition](PHASE10D_FINAL_DISPOSITION.md).

## 10E. Remaining MLP and XGBoost model qualification

- **Objective and status.** Qualify each remaining dataset/model pair as
  its own capability. Only the registered CIC-IDS2017 full MLP currently
  has the qualified Phase 10B/C explanation workflow. Other historical
  metrics and checkpoints do not confer runtime qualification.
- **Work and dependencies.** Inventory checkpoints, preprocessors,
  calibrators and feature contracts against source and holdout lineage.
  Recover missing originals with 10F where necessary. Freeze per-model
  contracts, eligibility, numerical checks and statistical evaluation
  before fitting or inspecting an untouched holdout. Preserve the
  incumbent runtime safeguards.
- **Files.** `src/evasight/models/`, `application/phase8_model.py`,
  `application/phase8_qualification.json`, `application/phase10b_release.py`,
  `application/phase10c_release.py` and [Phase 8 model qualification](phase8_model_qualification.md).
- **Acceptance and tests.** Verify schema, preprocessing, reference
  score and threshold parity, class order, calibration and fail-closed
  missing-artifact behavior per bundle. Report capture-held-out
  performance and uncertainty only with verified independent support.
  Run explainer-specific numerical, fidelity, replay, coverage and
  resource checks as separate gates. Include incumbent application
  and browser regression.
- **Deliverables and blockers.** Per-bundle manifests and qualification
  reports, capability states and independent review packet. Blockers
  include missing artifacts, ambiguous feature lineage and untouched
  cohort availability.
- **Completion checklist.** Bind and verify bundles → freeze evaluation
  → run parity and scientific tests → independently review → promote
  only the capabilities that passed.

## 10F. Historical research artifact recovery

- **Objective and status.** Restore traceability to the original
  historical analyses. Phase 9 requests 26 original artifacts and records
  gaps. Some outputs may remain irrecoverable.
- **Work and dependencies.** Obtain authorized copies from archive
  stewards or document an exact reproducible rebuild from eligible
  inputs. Map commit, dataset, environment, command and hash for each item.
- **Files.** [Recovery request](audit/phase9_recovery_request.csv),
  [Phase 8 historical inventory](audit/phase8_historical_artifacts.csv),
  `application/catalog.json` and `paper/reproducibility.md`.
- **Acceptance and tests.** Verify all recovered bytes and source
  lineage. Test catalog integrity and missing/mismatched fixtures.
  Keep rebuilt variants individually versioned and mark unsupported
  historical claims where originals cannot be recovered.
- **Deliverables and blockers.** Recovery register, hash manifest,
  reproducibility instructions and disposition for each item.
  Archive custody, redistribution terms and environment availability
  may prevent full recovery.
- **Completion checklist.** Request → verify → replay eligible items →
  document exceptions → review evidence and claims.

## 10G. Comprehensive regression and integration testing

- **Objective and status.** Cover the application, research workflows
  and artifact failure paths. Phase 10D tests scope the current app.
  Phase 9 recorded 84 passed and 96 unexecuted of 180 baseline cases.
- **Work and dependencies.** Map historical cases to safe, existing
  fixtures and approved offline verification. Bind data and environments
  with 10F. Exercise enabled and unavailable capability combinations,
  stale evidence, cancel/retry and resource-limit handling.
- **Files.** `tests/`, `application/tests/`, `application/web/browser/`,
  `application/web/tests/` and [application testing](application_testing.md).
- **Acceptance and tests.** Run Python, frontend unit, Edge, type and lint
  checks, production build, and end-to-end startup and shutdown. Record
  expected failures, coverage and reason for every excluded case.
  Require independent reproduction of the release-critical matrix.
- **Deliverables and blockers.** Test matrix, logs and reproducible
  fixtures. Missing historical data, unsupported environments and
  unavailable baseline workflows can block specific checks.
- **Completion checklist.** Inventory cases → recover fixtures →
  execute and triage → verify fixes → obtain regression sign-off.

## 10H. Production security and authentication

- **Objective and status.** Qualify a shared service with authenticated
  users and authorization boundaries. The current release is local,
  with guarded work and limited security headers.
- **Work and dependencies.** Define the deployment threat model and
  permissions with the deployment owner. Integrate established identity,
  enforce resource ownership, cookie/session and request protections,
  protect secrets, audit sensitive actions and review dependencies.
- **Files.** `application/server.py`, `application/phase8_api.py`,
  `application/phase8_guard.py` and [local security review](phase8_security_review.md).
- **Acceptance and tests.** Prove authentication and authorization for
  all stateful workflows, isolation of user-owned jobs/results, secure
  session termination, secret handling, quota behavior and deploy-time
  configuration review. Exercise denied requests, misuse-resistant logs
  and dependency review in a controlled environment.
- **Deliverables and blockers.** Threat model, access matrix, security
  test report and independent sign-off. Shared identity, hosting policy
  and security ownership are unresolved.
- **Completion checklist.** Assign ownership → design access controls
  → implement and verify → remediate findings → record approval.

## 10I. Public deployment and installation qualification

- **Objective and status.** Reproduce a clean installation and qualify
  staging/public operation. The Windows localhost launcher is the
  current verified route.
- **Work and dependencies.** Require relevant 10G and 10H approval.
  Select supported platforms and hosting, provision secrets and
  licensed artifacts, and define restart, migration, monitoring,
  capacity, backup, restore and rollback procedures.
- **Files.** `start_evasight.cmd`, `start_evasight.ps1`,
  `application/requirements.txt`, `application/web/package-lock.json`
  and [Phase 9 handoff](phase9_handoff.md).
- **Acceptance and tests.** Qualify clean installs without Sharath's
  caches, verify DNS/TLS and externally visible configuration in
  staging, demonstrate health checks, restart, recovery, rollback
  and load under declared budgets before public release.
- **Deliverables and blockers.** Installation guide, versioned
  deployment artifacts, staging test report and operations runbook.
  Hosting, credentials, licensing, observability and operator approval
  remain dependencies.
- **Completion checklist.** Build clean → verify staging → rehearse
  disaster recovery and rollback → independently approve release target.

## 10J. Final manuscript and production release

- **Objective and status.** Publish a reproducible manuscript and an
  approved release whose capability claims match the evidence. The
  manuscript is a working draft and Phase 10D scientific gates remain open.
- **Work and dependencies.** Reconcile 10E–10I outputs, historical
  qualifications and unresolved findings. Validate every claim against
  the correct cohort and outcome. Obtain author approval, finalize
  citations and figure provenance, and prepare release and rollback notes.
- **Files.** `paper/manuscript.md`, `paper/experimental_results.md`,
  `paper/experiment_log.md`, `paper/reproducibility.md`, `README.md`
  and `docs/phase10_acceptance.md`.
- **Acceptance and tests.** Rebuild the manuscript and figures from
  authorized evidence, reconcile estimates and limitations, verify
  release artifacts and checksums, pass staging smoke/rollback checks
  and obtain independent scientific and operational approval.
- **Deliverables and blockers.** Final manuscript, reproducibility
  package, release artifact manifest and signed release record.
  Missing scientific evidence limits claims, even if deployment passes.
- **Completion checklist.** Reconcile claims → reproduce → review with
  authors and operators → obtain release permission → publish approved
  deliverables.
