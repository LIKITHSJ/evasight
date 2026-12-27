# Evasight user guide

Run the Windows startup command from the repository root. Open
`http://127.0.0.1:8765`. Leave the server terminal open, and use Ctrl+C there
to shut down. Use `-Port 8780` when the default port is occupied.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\start_evasight.ps1
```

| Page | What you can inspect |
| --- | --- |
| Overview | Study record, artifact status, dataset coverage and core Phase 6 quality measurements. |
| Dataset explorer | Select a dataset and split to see category counts, ordered features and provenance. |
| Model performance | Switch raw and calibrated CIC-IDS2017 full-MLP metrics. Page through saved predictions and inspect registered checkpoint metadata. |
| SHAP explorer | Select a validation original and seed to inspect signed attributions, repeatability and the historical global summary. |
| LIME explorer | Select an original, seed and representation. Browse held-out fidelity, fitted fidelity, anchor error and flagged weights. |
| Explanation stability | Select the archived condition and group. Examine MAAD, overlap, rank, margins and matched-seed ranges. |
| Phase 6 diagnostics | Compare benchmark resources, LIME quality, rank agreement, qualification and research decisions. |
| Research reports | Download bounded CSV summaries and inspect the local integrity state. |
| About & methodology | Read the working manuscript, frozen protocol and reproducibility and readiness records. |

The reported historical label identifies the scope of a recorded experiment.
Verified describes local byte integrity. Neither confers current model
validity. Missing artifacts leave a labeled empty state. A hash mismatch
prevents serving the affected artifact. Restore the exact approved copy
instead of editing an expected digest to make a mismatched file display.

The tracked catalog lists artifact names, expected checksums and relative
locations. Local files under `artifacts/` are intentionally ignored by Git.
Obtain approved copies through the project's existing research artifact handoff,
or follow the [Phase 6 reproducibility record](phase6_reproducibility.md) and the
[Phase 5 protocols](phase5_exploratory_protocol_v2.md). A rerun can legitimately
produce different timing data and therefore a different hash. A new published
run should receive a reviewed registry entry. The compact aggregate catalog can
render without the large datasets and models.

## Predict and explain an original flow

Open **Prediction and explainability**, select CIC-IDS2017 and its qualified
Improved MLP, and search or page through the registered original records.
Generate a prediction to see the raw and calibrated scores, threshold, predicted
class and separate dataset label. Request qualified Permutation SHAP or
qualified anchor-weighted empirical-neighborhood LIME to inspect signed
attributions for raw positive-class probability. LIME shows held-out
weighted R? and anchor error. A failed per-result quality gate marks the
explanation unreliable even when the method is qualified. Cancel an active
job or export a completed result as JSON. The SHAP and LIME explorer pages
retain the earlier research results.

When the execution bundle is unavailable, consult the capability message and use
the archived research pages. The retrospective stability page retains Phase 5
group comparisons and their limitations.
