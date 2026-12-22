# Phase 6 experiment and reproducibility record

| Record | Scope | Evidence |
| --- | --- | --- |
| Phase 6B qualification | Prior-use and capture audit. Zero eligible archived pairs. | [Qualification](phase6b_cohort_qualification.md) |
| Adaptive pilot | Six model-development validation originals. Timing and fitted LIME fidelity. | [Pilot](phase6_compute_benchmark.md) |
| Guarded original-flow development study | Six different validation originals. SHAP residual and rank, LIME held-out fidelity, same-seed replay. | [Protocol](phase6_original_flow_protocol_v1.md), [results](phase6_explanation_quality_results.md) |

From the repository root with the established Python, PyTorch and explainer
environment, run `.venv\Scripts\python.exe -B scripts/run_phase6_guarded_diagnostics.py`.
The runner requires the existing local split, model, scaler, ledger and adaptive
benchmark record. It refuses to overwrite the result. Its JSON binds the inputs
and code. The canonical reviewed result SHA-256 is
`967d42824eaad5961773329da1f78ebbfedf375f0e9e28baaca695d954af1958`.
Timing and working set may vary on replay. Original-flow diagnostics are
exploratory and no operational detector validation was performed.
