# Phase 9 acceptance register

| Requirement | Acceptance criterion | Initial state |
| --- | --- | --- |
| Historical reproducibility | Every historical digest has a verified copy, or a separately approved and versioned reproduction baseline is supplied. | Pending original backups |
| Regression | All 180 baseline cases pass with independently signed evidence for any restricted runs. | Partial |
| Supported inference | Exact row, label and calibration lineage; max raw and calibrated error at most 1e-6 and 100% threshold agreement on the frozen replay. Independent performance requires capture-held-out labels. | Local 32-record gate passed |
| Other models | Per-checkpoint scaler or vocabulary, schema, split, score lineage and the same parity gate. | Pending evidence |
| SHAP | All distinct qualification runs meet absolute completeness residual at most .02, replay error at most 1e-7, and median between-seed rank Spearman at least .80 on disjoint observations. | Experimental |
| LIME | All distinct qualification runs meet held-out weighted R-squared at least .50 and absolute anchor error at most .05, with the same replay and rank criteria. Verify held-out neighborhood validity. | Experimental |
| Independent detector | Independently adjudicated labels, capture-held-out isolation, inference-time inputs and a frozen score-only comparator. Prespecify minimum support and uncertainty before any fit. | Pending cohort and endpoint |
| Production security | Established identity provider, default-deny authorization, per-user job ownership and quotas, TLS, trusted proxy boundary, secret injection, dependency audit and negative acceptance tests. | Pending |
| Deployment | Clean staging install, working isolated two-core worker, recovery, rollback, restore and load-budget tests on the target platform. | Pending |
| Manuscript | Reproducible claims with registered evidence, limitation and author approval. | Working draft |
| Review | Verified archive and requested collaborator review on a stacked delivery. | Pending |

## Frozen original-flow replay

Use only the Phase 8 checksum-bound CIC-IDS2017 full MLP, scaler, original test
partition and saved scores. Select 64 positions per binary class with NumPy
PCG64 seed 90001, sampling without replacement from sorted positions.
Exclude the 491-position historical ledger, the 32 Phase 8 registry positions
and the known Phase 6 test benchmark positions where recorded. Process in
sorted batches of at most 32. Check unmodified labels and categories against
the reference. Compare raw and calibrated probabilities with maximum and
median absolute error and threshold agreement at the unchanged inclusive
.50 cutoff. Stop on input identity or numerical failure. Budget one process,
two CPU threads, at most 120 seconds and a 4 GiB hard job-memory limit.
The saved scores have already been exposed historically. Class-balanced
replay measures software agreement and cannot estimate population accuracy
or establish independent scientific validation. Do not expand the runtime
registry based on this diagnostic.

## Frozen explanation development screen

Use seed 90002 to sample two validation originals per class from sorted
positions, excluding Phase 6 adaptive and final development IDs and Phase 8
development IDs. Use seeds 42 and 43. Compare SHAP at 16,384 draws with a
128-row train-only background against the same budget with 256 background
rows. Both backgrounds come from the first 4,096 training positions, using
a nested permutation with seed 90003. Retain the existing raw sigmoid
output and .02 completeness threshold.

Assess an empirical local ridge surrogate as a separately named alternative
to LIME. Use original training rows only. Split 4,096 training rows from the
same permutation into two disjoint pools. For each seed, sample 1,024 per
pool, take the nearest 128 in standardized Euclidean distance and compare
Gaussian kernel bandwidth multipliers 0.5 and 1.0 relative to the median fit
distance. Use ridge alpha 1, all features, and independent empirical held-out
rows. Fit an anchor observation with weight 1 and report both fitted and
held-out weighted R-squared and absolute anchor error. Apply .50 and .05
held-out and anchor gates respectively. This empirical surrogate does not
claim to implement LIME or establish causal attribution.

One process, two CPU threads, at most 120 seconds and 4 GiB hard job memory.
Run at most 32 explanations. Report the screen without qualification or
promotion. A genuinely independent cohort and approved validity criteria
remain prerequisites to selecting and qualifying a production method.

## Measured disposition

| Requirement | Disposition | Evidence or dependency |
| --- | --- | --- |
| Historical reproducibility | BLOCKED | Recovery inventory requests 26 originals from the archive steward. |
| Complete regression | BLOCKED | 84 passed, 0 failed, and 96 unexecuted of 180 baseline cases. Independent signed evidence is pending. |
| Local frontend, backend and supported inference | PASS | Four Edge cases, seven verified viewer items, and exact raw and calibrated replay on all 128 additional originals. The live pool still contains 32 records. |
| Expanded model and independent accuracy qualification | BLOCKED | Separate model and score lineage and capture-held-out independent evidence are required. |
| Qualified SHAP | FAIL | Both bounded development candidates missed the unchanged completeness gate. Existing SHAP stays experimental. |
| Qualified LIME or agreed alternative | FAIL | Both empirical alternatives missed the unchanged held-out fidelity and anchor gate. Existing LIME stays experimental. |
| Independent detector | BLOCKED | The authorized cohort and prospectively actionable endpoint described in the handoff are absent. |
| Production security | BLOCKED | Local security headers and readiness were added and tested. Shared identity, ownership and production dependency review are outstanding. |
| Deployment, restart, backup and rollback | BLOCKED | Windows local acceptance passed. Shared staging and container qualification were not demonstrated. |
| Installation | PASS for existing Windows environment | Launcher compiled and served the application on 8765. A clean production install remains unverified. |
| Research manuscript and documentation | BLOCKED for final acceptance | Working draft updated and handoff supplied. Independent evidence, manuscript build and author approval are outstanding. |
| Independent review | BLOCKED for approval | Evidence prepared for stacked collaborator review. |

The 128-original replay matched raw and calibrated scores exactly, with
128 threshold decisions agreeing for each representation. Worker wall time
was 3.125 s and peak working set was 707,731,456 bytes.

At 16,384 draws, SHAP passed 6/8 with 128 background rows and 7/8 with 256.
Median and maximum absolute residuals were .00549/.02603 and .00237/.02252.
Median between-seed rank correlations were .993 and .984. The empirical
surrogate passed 1/8 and 2/8 at the narrow and default relative bandwidths.
Median held-out weighted R-squared was .2535 and .3346, with median anchor
errors .0321 and .0338. Numeric failures were zero. The combined screen took
15.203 s and 1,326,161,920 bytes peak working set. No replay or independent
qualification was performed in this development-only screen.

The scoped Python regression runs took 14.66 and 1.60 s, with one transport
deprecation warning. Ruff, TypeScript and ESLint passed. Three frontend unit
tests and four Edge integration tests passed. Edge took 16.9 s. Production
npm dependency audit reported zero vulnerabilities and pip check passed.
The Python vulnerability scanner was unavailable. No Python advisory result
or shared deployment security sign-off is claimed.

See the [machine-readable replay](audit/phase9_original_flow_replay.json),
[explanation screen](audit/phase9_explanation_screen.json),
and [recovery and deployment handoff](phase9_handoff.md).
