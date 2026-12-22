# Phase 9 evidence and deployment handoff

## Historical recovery request for Likhith

Could you locate the original backup objects in the
[26-item recovery inventory](audit/phase9_recovery_request.csv)? The CSV lists
each original relative path, expected SHA-256, source manifest, dataset and
research phase. Please provide the approved private transfer location, archive
digest, member paths and run or release identifiers. If a historical object is
unavailable, identify the covering backup or run lineage if known. Keep raw
data, binary models and access details out of the pull request.

The fetched remote returned no release or tag inventory that supplies these
objects. Phase 8 located 19 alternate copies; the remaining 21 missing paths
and five mismatched versions need a separate source. The request is prepared
for private handoff. No recovery message has been sent.

Stage supplied bytes in a separate researcher-controlled directory. Use
Get-FileHash -Algorithm SHA256 -LiteralPath with each staged member and compare
against the CSV and original source manifest. Record source, member path,
observed digest, size and disposition. Accept exact matches for historical
recovery. Keep mismatches alongside the acquisition record and preserve the
working copy and original manifests. Archive-level hashes establish archive
identity separately from member-level hashes. Any new reproduction needs a
distinct baseline ID, input manifests, frozen protocol and author approval.

## Independent review handoff

The review coordinator should assign the 96 outstanding historical cases to
an independently authorized reviewer using the frozen baseline commit and
approved isolated environment. Request collected node IDs, per-test outcomes,
exact dependency versions, time, verification date, and commit and input
digests. Reconcile the signed report with the existing 84 executed cases.
No reviewer execution or approval has been received.

For additional model combinations, obtain a model-specific manifest binding
checkpoint, preprocessor, ordered feature schema, split, calibrator and
row-level saved predictions. CIC-IDS2018 original and rerun checkpoints need
separate score and split lineage. UNSW also needs the fitted categorical
vocabularies and held-out unknown-category policy. XGBoost needs independently
bound score and calibration references. Keep those configurations disabled
pending parity and representative held-out evaluation.

The public CIC-IDS2017 labels describe flow-level intrusion categories and
UNSW-NB15 provides labeled traffic and train/test files. Neither published
description establishes an independent label for the requested operational
evasion endpoint or capture isolation from Evasight model development.
Request an authorized existing dataset with immutable observation and capture
IDs, capture dates and environments, independently adjudicated binary
endpoint labels, adjudication provenance and an inventory of features
available at inference. The dataset steward should identify all capture
overlap with training, calibration and explanation work. A statistician
should freeze the endpoint, minimum event and capture support, score-only
comparator, operating false-positive budget and capture-clustered uncertainty
procedure before granting access to held-out outcomes.
[CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html),
[UNSW-NB15](https://research.unsw.edu.au/projects/unsw-nb15-dataset)

## Deployment boundary

The shipped topology remains same-origin, single-process Windows loopback.
The worker guard uses Win32 Job Objects. A Linux container cannot run the
current guarded inference and Docker Desktop's Linux engine was unavailable.
The Windows launcher, the built UI and /api/readiness can support local
acceptance. /api/health is liveness. Readiness reports frontend files and
verified viewer evidence and exposes prediction availability separately. It
does not execute a health inference. Research artifacts remain read-only.
Jobs are intentionally ephemeral and the launcher continues to have one
worker admission slot.

For shared staging, use an approved identity-aware HTTPS gateway with a
private backend, default-deny authorization, per-user job ownership and
quotas, TLS certificate lifecycle, trusted proxy allowlist, secret injection
and audit logs. Role mapping and persistent jobs require an explicit shared
deployment design. Verify denied unauthenticated requests and cross-user
job access, quotas, TLS, lost-worker recovery and shutdown before staging
acceptance. Use versioned checksum-bound artifacts, an immutable previous
deployment build, and verified restore into an empty staging directory.
Rollback must re-test readiness, score parity and authorization against the
previous deployment. Container worker isolation, production configuration,
shared authentication, restore and rollback have no tested implementation.

GitHub Pages can publish a reviewed static artifact but cannot host the
Python backend. Render free services have idle shutdown and ephemeral disks.
Neither provides a qualified integrated deployment for the Windows worker.
For initial shared staging budget a Windows worker host with at least two
available CPU threads, memory headroom above the existing 2 GiB job ceiling
plus the API and operating system, and private storage sized by the verified
bundle. Measure concurrent host memory and latency before committing to
a host size or price. No host or external account was provisioned.
[GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages),
[Render free service limits](https://render.com/docs/free)
