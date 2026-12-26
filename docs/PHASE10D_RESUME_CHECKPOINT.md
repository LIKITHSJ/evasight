# Phase 10D resume checkpoint

## Actual state at pause

The five publisher-expanded precomputed IoT-23 v1 tables completed and
were hashed. Their complete size is 4,186,567,535 bytes against the
6,000,000,000-byte expansion authorization. That is 1,813,432,465
bytes of planned data headroom, excluding small metadata and retry
overhead. The final downloader receipt records 3,593,073,519
bytes attributed to its final resumable run. Earlier attempts and
partial retries are not fully captured by that counter. The original
ten complete tables remain unchanged. All fifteen completed flow files
and individual provenance README hashes verified at pause. Temporary
range and prefix remnants remain; they are redundant for these five
completed files. No missing expansion download needs resumption.
No packet captures, malware executables or payloads were acquired.
IoT-23 v1.0.0 is CC BY 4.0, DOI 10.5281/zenodo.4743746.

Local cache: `C:\Users\Sharath\AppData\Local\Temp\evasight-phase10d-iot23-v1`. Acquisition URLs, sizes and SHA-256 values are
in docs/audit/phase10d_expanded_acquisition.json and the original ten
in docs/audit/phase10d_executed_iot23_v1.json. The full disk-backed
audit exited 0 and wrote docs/audit/phase10d_expanded_flow_audit.json.
It covered 30,423,390 records (8,785,649 benign, 21,637,741
malicious, 0 unknown or ambiguous).
Runtime was 1124.78 s, peak working set
266,051,584 bytes, and index size 1,473,830,912
bytes. Private index: `C:\Users\Sharath\AppData\Local\Temp\evasight-phase10d-iot23-v1\expanded-all.sqlite`.
The acquisition, baseline audit, interim audit and full audit finished
naturally. No Evasight-specific process or port 8765 listener was found
at pause, and no process was terminated as part of this checkpoint.
Earlier acquisition troubleshooting had stopped only previous project
download attempts before resuming their byte prefixes.

## Qualification state

The strict CLI is integrated in the working tree:
`python -m scripts.validate_phase10d_intake_v2 MANIFEST EVIDENCE_DIRECTORY`.
Legacy CLI refuses prospective intake. V2 rejects the reported malformed
classes in CLI tests, including unknown root, binding and prior-use
fields, whitespace in identifiers, and duplicate keys at root and
nested levels. Its prior v2 validation logic received independent
synthetic review; the expanded CLI tests are local evidence only.
Valid metadata stays provisional pending independent provenance.

9 captures meet the 100-per-class support threshold before
independence checks. The publisher context audit reports seven day/gateway
contexts across nine shortlisted captures and six under the conditional
host-reuse linkage. These are bounds, not verified physical-device
or session counts. The final evidence-derived overlap/group assessor
was not executed for this pause. No independent group count has been
verified. Eligibility is pending; no partitions, native model training,
calibration, explanation qualification or review ranking have started.
Keep two independent development, two validation and three evaluation
groups with at least 100 observations per class per qualifying group,
along with provenance, leakage and power gates. Likhith has no
additional operational evasion datasets. Preserve the unsent handoff.
Use authorized public data and independently documented evidence for
future evidence acquisition.

## Resume sequence

1. Compare branch, HEAD, working hashes and saved Git status. Do not
   apply patches to this intact workspace. Use an isolated checkout if
   reconstructing elsewhere and restore the untracked files too.
2. Verify the fifteen flow files against the saved aggregate provenance.
   Prefer the verified durable copy documented below if TEMP is unavailable. Avoid re-downloading or rerunning the full
   audit if all evidence is intact. Only if data is missing, use the
   saved per-file source URLs and exact expected hashes. The authorized
   expanded acquisition command is
   `.venv/Scripts/python.exe -m scripts.acquire_phase10d_expanded
   "<TEMP>/evasight-phase10d-iot23-v1" <new-acquisition-receipt.json>`.
   Preserve the original receipts and keep any new outputs versioned.
3. Next pending computation, after return authorization:
   `.venv/Scripts/python.exe -m scripts.assess_phase10d_expanded_groups docs/audit/phase10d_expanded_flow_audit.json docs/audit/phase10d_expanded_group_context.json`.
   Save a new versioned eligibility output. Reconcile exact-event
   overlap, same-day contexts and unresolved device/session linkage.
   Do not assign evaluation splits until verified.
4. If eligible, freeze cohorts and power gates before native model
   fitting. If ineligible, record exact shortfall and targeted evidence
   needed. If considering additional downloads, check authorization and
   retry accounting; the 6 GB cap has not been increased.
5. Earlier final checks show 87 Python passes with four dependency
   warnings, 3 frontend and 4 Edge passes, plus Ruff, ESLint, TypeScript,
   production build and whitespace checks. No detector-specific runtime
   tests have been run. The expanded review ZIP remains pending; a
   packager draft is preserved where available. Update final research
   records only when work resumes, then obtain independent approval
   before any commit or push. Phase 10E requires explicit permission.


## Durable IoT-23 backup

The verified durable copy is `C:\Evasight_Research_Backup\phase10d-iot23-v1`. It contains 44 copied files
(6,273,798,371 bytes), including all fifteen completed labeled-flow tables and their
READMEs, the three SQLite indexes, completed audit outputs and acquisition records.
Use `C:\Evasight_Research_Backup\phase10d-iot23-v1\SHA256_BACKUP_MANIFEST.json` to verify sizes and SHA-256.
The originals remain at `C:\Users\Sharath\AppData\Local\Temp\evasight-phase10d-iot23-v1`. If TEMP is cleaned, use the durable copy
instead of downloading or rerunning the completed audits. Redundant download
range/prefix pieces were kept only at the original location. Other local
datasets and models are outside this backup.

The prior checkpoint ZIP remains intact. Updated checkpoint ZIP:
`C:\Users\Sharath\OneDrive\Desktop\EVASIGHT_PAUSE_CHECKPOINT_2026-12-23_181212_DATA_BACKUP.zip`.

## Continuation update — 2026-12-24

The full flow audit and data acquisition were not repeated. The saved
aggregate assessor was already run for eligibility v2. A metadata-only
follow-up read the nine candidate publisher READMEs from the durable backup
and verified all nine hashes against the backup manifest. The same publisher
origin-device ID RPi02 (written RPi-02 in capture 60) on captures 34 and 60 strongly supports shared-device
reuse; captures 34/35 and 48/49 name different devices but have overlapping
flow intervals in shared same-day/gateway contexts. Four other candidate
READMEs omit stable device IDs. Group eligibility v3 conservatively records
six preliminary contexts, each with at least 100 benign and 100 malicious
flows before attrition; zero meet the complete independent device/session
gate, so the unchanged seven-group requirement still blocks partitions and
model evaluation. See `docs/audit/phase10d_iot23_provenance_assessment_v1.json`
and `docs/audit/phase10d_expanded_group_eligibility_v3.json`.

TON_IoT documentation supports academic intrusion-classification research,
but public material does not establish the required seven flow-level
capture/session groups or per-group support. No TON_IoT table was downloaded
or inspected. The exact release, group crosswalk, label mapping, duplicates,
prior-use exclusion and reuse-rights discrepancy remain to be resolved. An
unsent custodian request is in `docs/phase10d_custodian_request_draft.md`.
The application, CIC-IDS2017 model, SHAP/LIME bindings, and historical
outputs were not changed or rerun.
