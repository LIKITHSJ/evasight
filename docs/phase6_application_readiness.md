# Phase 6E application readiness

| Capability | Evidence | Phase 7 gate |
| --- | --- | --- |
| Read-only research viewer | Existing manifest-backed historical SHAP/LIME artifacts and Phase 6 diagnostic records | Ready for implementation review. Check hashes before display and show dataset, model, split and development versus evaluation provenance. |
| Original CIC-IDS2017 classification | Frozen numeric MLP with 79 ordered inputs. XGBoost artifact available. | Offline MLP integration candidate. Verify schema, scaler, golden prediction parity and classifier version at service boundary. |
| Original CIC-IDS2018 classification | Numeric MLP original and rerun checkpoints, plus XGBoost artifact | Keep model bundles separate. Require checkpoint lineage and score parity before enabling a hosted endpoint. |
| Original UNSW-NB15 classification | Embedding MLP and XGBoost artifact | Validate 39 numeric features plus three categorical fields, vocabularies and unknown-category handling. |
| Calibrated scores | Local isotonic MLP calibrators and XGBoost calibration files | Show raw and calibrated values distinctly. Benchmarks explain raw positive-class probabilities. Calibration validity on new captures is unestablished. |
| SHAP | Historical artifacts and resource-guarded original-flow diagnostics for CIC-IDS2017 | Display residual, seeds, background and quality flags. Future interactive execution needs per-job limits and model/schema validation. |
| LIME | Historical artifacts and development fit and holdout diagnostics | Expose fidelity, anchor error and coverage, withhold low-quality explanations from any definitive presentation. |
| Resources | CPU-only benchmark on six validation originals | Later workloads need queue limits, cancellation, memory caps, concurrency controls, approved budgets and benchmarked response times. |
| Operational detector | No verified independent pairing or independently adjudicated capture-held-out comparator cohort | Block operational validation and detector claims. |

The [proposed statistical protocol](phase6_alternative_methodology.md) specifies the non-circular comparator study. Its target is malicious-flow classification with independent ground truth. At inference it uses one flow, its frozen score and, where available, its single-flow explanation. Comparator training, thresholds, calibration and transformations belong inside development captures. An independently labeled and held-out capture evaluation must be approved before training. Both score endpoints already determine crossing in a retrospective pair. Operational evasion-detector effectiveness remains unverified. The application can present existing research outputs while these questions remain open.
