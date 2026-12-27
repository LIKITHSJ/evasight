# EVASIGHT master handover

## Repository and pause

Research repository C:\Users\Sharath\evasight-ml-research. Remote is LIKITHSJ/evasight. Current branch
`sharath-phase10-completion`, approved local HEAD `f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5`, last-known remote tracking HEAD
`f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5`. No commits after the approved Phase 10C checkpoint. Phase
10D work is uncommitted. No approval to commit or push it, merge any
PR, or begin Phase 10E. Other registered worktrees and branch references
are listed in the backup. Sharath controls phase authorization. Likhith
is a collaborator and has no additional operational evasion datasets.
The collaborator request remains a draft. See the backup PR-status
record for live query results and historical references.

## Research purpose and history

Evasight examines intrusion classification and explanation stability
using original flow features and retrospective transformed-pair
research. Benchmark classifier label disagreements, retrospective
paired attribution changes, human-review prioritization, and confirmed
operational evasion are distinct endpoints. Historical stress tests
did not independently validate operational evasion detection.

Use README, docs/STATUS.md, paper/manuscript.md, paper/experiment_log.md
and paper/experimental_results.md as the chronology. Phase 4 corrected
historical paired evidence and exposed limited eligible pairs. Phase 5
was descriptive and sensitivity-aware. Phase 6 found zero independent
eligible paired archive examples and evaluated original-flow explanation
quality. Phase 7 built the local evidence viewer and application.
Phase 8 added parity-qualified inference on 32 registered originals
with experimental explainers. Phase 9 documented production readiness
and reproduced guarded parity while scientific and deployment gates
remained open. The Phase 10 acceptance register records final
independent approval for 10A at 0788398 and 10B at 837cd96, and 10C at
f2dce3f238c213e12b8de0c5d5ae184bb05e1fc5. Branch refs and the Git logs preserve exact earlier hashes.
Avoid upgrading historical exploratory findings to approval claims.

10A added strict record checks and distinct readiness surfaces. 10B
qualified fixed-reference Permutation SHAP on raw positive-class
probability. The first 10C empirical LIME variant passed only 10/12;
anchor error explained the two final failures. The approved follow-up
uses 25% anchor weight with a free intercept. It passed 12/12 in each
of development, untouched validation and fresh test, with six exact
replays and median rank correlation 0.94928. Anchor accuracy is
in-sample. Weighted held-out fidelity refers to the empirical
neighborhood. Raising anchor weight reduced median effective fitting
sample size from 2146 to 15.93. Phase 10C is a fixed-model localhost
qualification. It does not establish capture-held-out generalization.
Earlier failures and full numerical evidence are retained.

10D initially measured score-only triage on exposed CIC-IDS2017 scores.
At 1% review, raw margin found 515 classification disagreements,
calibrated margin 232 and fixed random 12. Independently adjudicated
evasion labels were unavailable. The prospective follow-up added
intake guards and compared acquisition routes. The bounded public
IoT-23 v1 audit covered 1,211,383 flows and yielded four preliminary
class-supported captures. Independent review verified the executed
archive's 44 payloads, 34-file patch, aggregate arithmetic, and v2
validator malformed-input rejection. The expanded acquisition and
full SQLite audit subsequently completed locally, without independent
review. Four prior Phase 10D archives and Phase 10A-C reviews remain
separate Desktop evidence.

## Application and reproducibility

The Windows localhost app uses FastAPI in application/server.py, a
read-only evidence catalog, and a React/TypeScript frontend in
application/web. Its registered CIC-IDS2017 full-model MLP workflow
shows raw and calibrated probabilities, attribution charts and
per-result status; it supports JSON export. The existing guarded worker
limits scope to registered records, one job with cancellation, 30 s and
2 GiB, and checksum-bound artifacts. Preserve Phase 10A/10B/10C
safeguards and qualified SHAP/LIME. The experimental IoT-23 work has
no runtime integration.

Activate the existing .venv as needed. Start with .\start_evasight.cmd
and browse localhost port 8765. The application Python check is
.venv/Scripts/python.exe -m pytest application/tests -q. Frontend
commands are npm.cmd --prefix application/web run test, lint, build and
test:browser (Edge needs the running localhost service). The standalone
TypeScript command is npm.cmd --prefix application/web exec -- tsc
--noEmit --project application/web/tsconfig.json. See environment and
validation records. Full historical attack-workflow regression is
separate and was not run during the expanded benchmark checks.

## Data and next actions

Large files remain in place. The backup inventories data/ and artifacts/,
the IoT-23 cache, model/checksum bindings, and review archives.
Raw flow records, SQLite indexes, virtual environment and node_modules
are intentionally excluded from the ZIP. The verified IoT-23 data backup
is documented below. The live repository
is unchanged except for these two new handover documents.

On return, follow PHASE10D_RESUME_CHECKPOINT.md. Verify the saved hashes,
then finish the grouping assessment from completed aggregate evidence.
Keep seven verified independent groups with sufficient class support,
freeze before any training, and document provenance, power and
leakage. Operational evasion requires independent evidence from
authorized public research sources or independently documented
custodians. Do not depend on Likhith for acquisition. Production auth,
deployment readiness, and capture-held-out detector effectiveness
remain separate unresolved requirements.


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
