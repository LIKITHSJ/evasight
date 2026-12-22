# Phase 8 completion and decision register

| Phase | Decision |
| --- | --- |
| 8A | Qualified the CIC-IDS2017 full MLP on 32 bound original records; recorded compatibility and evidence gaps for six other checkpoints. |
| 8B | Implemented search, pagination, model capabilities, real classification and report exports for registered originals. |
| 8C | Compared 1,024 and 4,096 SHAP draws. The selected setting failed the full gate and remains experimentally available. |
| 8D | Compared default and narrow LIME kernels. Neither met the fidelity gate; the selected default setting remains experimentally available with failures visible. |
| 8E | Preserved and surfaced the verified retrospective contrast. Independent operational detector evaluation remains blocked. |
| 8F | Added the prediction and explanation workspace, preserving nine evidence pages. |
| 8G | Added bounded Windows child workers, cancellation, job expiry, origin and body validation, and checksum-bound execution. |
| 8H | Prepared Windows localhost release candidate 0.2.0-rc.1 and a policy-respecting CMD launcher. |
| 8I | Updated the working research draft and companion records. No reproducible manuscript PDF build workflow was found. Venue template, references, and rendered production checks remain open. |
| 8J | Prepared for a stacked draft PR and independent review package. Publication status is reported with the handoff. |

See [model qualification](phase8_model_qualification.md), [SHAP](phase8_shap_qualification.md),
[LIME](phase8_lime_qualification.md), [security](phase8_security_review.md) and
[release readiness](phase8_release_readiness.md) for the limits of the results.
Software parity and application readiness do not establish scientific validity.

## Release closure audit

The current checkout collected 180 Python tests. The audit ran 73 successfully
including two fail-closed search checks. It left 107 collected historical
perturbation and evasion-search cases unexecuted. Four Edge tests passed on the
default port. The 32-position parity rerun reproduced both saved score arrays
and every threshold decision. See the [test record](application_testing.md).

All seven application evidence items and nine bound execution inputs verified.
Across the five historical checksum manifests, 9 of 54 entries verified,
40 were absent, and 5 differed from their archived digests. Differences were
the CIC-IDS2017 improved split metadata, CIC-IDS2017 XGBoost checkpoint and
calibrator, and UNSW XGBoost checkpoint and calibrator. The historical files and
their expected digests were preserved. The original Phase 8 review ZIP matched
its recorded SHA-256.

Keep 0.2.0-rc.1 eligible for localhost collaborator review. Full historical
regression and historical archive integrity remain open. Collaborator approval
and manuscript submission are pending.

## Historical reconciliation follow-up

The audit located digest-exact copies for 19 of 40 historical entries absent
from the release worktree. The other 21 and all five historical mismatch
versions still require original backups. All seven viewer artifacts and nine
execution inputs still verify. Historical reproducibility remains open while
local release acceptance stands. The original closure run remains on record.
Eleven additional rejection-only checks passed during reconciliation.
See the [artifact reconciliation](phase8_historical_artifact_reconciliation.md) and [regression coverage](phase8_historical_regression_coverage.md).
