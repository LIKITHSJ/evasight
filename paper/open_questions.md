# Evasight open research and provenance questions

## Data identity and preprocessing

1. Reconcile `docs/audit/cic_ids2017_audit.json` (2,827,876 input rows and 329,896
   duplicates) with the improved-release validation report (2,099,976 input rows) and
   current processed partitions. Which exact artifact does the 11.7% duplicate rate describe?
2. Reconcile the current CSE-CIC-IDS2018 processed total (7,986,637), audit JSON
   `rows_written` (2,486,278), older manuscript total (9,780,124), benign fraction 0.1,
   and duplicate counts (1,400,893 versus 1,598,383). Tie them to source and output
   checksums before publishing sampling or prevalence claims.
3. Confirm that all training artifacts were generated from the current checksum-identified
   processed files and the documented split implementation.
4. Decide and document the rare-class policy. In the current CIC-IDS2017 test partition,
   Heartbleed and SQL Injection each have two records; category recall is not a stable
   population estimate at that support. For CIC-IDS2018, investigate zero Dropbox Download
   recall (13 test records), DoS Slowloris recall (1,274 records), and Web Attack - SQL
   recall (4/6); do not generalize estimates from the smallest supports. Per-category
   recall-derived estimates are 852 raw versus 685 calibrated attack misses, with benign
   false positives increasing from about 42 to 91 at threshold 0.5. Obtain prediction
   arrays or confusion matrices to verify these derived counts before operational claims.
5. Keep the legacy 77-feature CIC controllability table separate from the improved
   83-feature table. Confirm whether the CSE-CIC-IDS2018 classifications are validated
   feature by feature or inherited solely because the columns match.

## Model and experiment provenance

6. Resolve the different historical XGBoost calibration results in the user-supplied
   experiment report versus `README.md`/`docs/STATUS.md`. Link each to model hash, split
   checksum, calibration object, predictions and exact metric calculation.
7. Strengthen independent reproducibility for the completed CIC-IDS2017 and CIC-IDS2018
   full MLP baselines: identify each source commit, associate exact dataset hashes with each
   run, archive each complete execution log, and retain test predictions/confusion matrices
   so category-level miss counts can be audited. Both runs are supported by supplied
   execution records and matching local checkpoint metadata. A same-seed CIC-IDS2018
   deterministic rerun produced identical epoch histories and byte-identical model and
   preprocessor artifacts; this supports repeatability in the tested setup but not
   cross-platform or independent benchmark reproducibility. Source/data checksum/log
   association and a complete software-environment fingerprint remain missing, and
   multi-seed variability has not been measured.
8. Complete the full UNSW-NB15 MLP run; preserve train-only preprocessing and the untouched
   test protocol.
9. Record the exact MAPLE import guard patch, SHAP package/environment hashes and Windows
   Smart App Control conditions. Do not claim an unmodified SHAP installation.
10. Resolve version warnings when loading the scikit-learn 1.9.1 preprocessor in a
    scikit-learn 1.4.2 environment; reproduce in the serialization environment or
    regenerate compatible artifacts.

## Scientific evaluation

11. Does SHAP explanation instability correlate with adversarial evasion?
12. Does attribution instability differ between successful evasion and unsuccessful score
    reduction?
13. How much explanation instability comes from Monte Carlo approximation versus actual
    model-response changes?
14. How sensitive are explanations to training-background selection? The corrected 128,
    256 and 512-row audit is limited to 59 observations.
15. Anchor-weighted empirical-neighborhood LIME passed Phase 10C for the
    fixed CIC-IDS2017 model and reference. How well does it generalize to
    capture-held-out flows, other reference distributions and other
    checkpoints, given the lower effective fitting sample size?
16. Do the completed CIC-IDS2017 findings generalize across CIC-IDS2018 and UNSW-NB15?
17. Does the initial capture-related feature shortcut, especially
    `fwd_init_win_bytes`, affect explanation rankings and evasion behaviour?
18. Are findings consistent across multiple independently selected cohorts and model seeds?
19. Pre-register split, operating threshold, calibration, metric definitions, confidence
    intervals, multiple-comparison handling and statistical tests.
20. Phase 5 completed a retrospective descriptive comparison on the corrected cohort.
    Independent review accepted the supplied exploratory evidence. Prospective metric selection,
    capture-aware sampling, category and clean-margin comparisons, benign controls, and
    independent evaluation of score-only, explanation-only, and combined approaches remain
    open. The corrected-cohort LIME comparison and exact within-source timestamp linkage
    also remain open.
21. Complete the planned model, dataset, explainer, calibration, perturbation-budget and
    validity-rule ablations. Document unsuccessful or null results.
22. Verify the literature candidates previously named in `paper/02_related_work.md`
    (Apruzzese, Engelen, Lanvin, Arp, Slack, Warnecke, Fidel, Zaro) against primary sources.
    In particular, do not repeat the Zaro 2026 claim about 74–93% invalid perturbations
    until a complete bibliographic record and the underlying study are found.

## Publication readiness

23. Agree authorship order and contributions in `docs/authorship.md`.
24. Complete the related-work search and verify citation completeness; no "first" or
    precedence claim is currently supported.
25. Review the complete manuscript with both authors after the data, model and attack
    records are reconciled. The current work is an evolving draft, not a submission-ready
    paper.


## Phase 6 remaining scientific questions

The bounded original-flow development study is complete. The following research
questions remain open.

- Independent paired SHAP and LIME validation require eligible archived pairs,
  verified linkage, and sufficient common support.
- Capture-held-out operational validation requires independent target labels
  and verified evaluation partitions.
- Incremental predictive value beyond model scores requires a non-circular
  single-flow comparison with inference-time explanation inputs.
- Held-out original-flow explanation quality and cross-dataset transport
  require separately qualified cohorts and explainer configurations.

The [application readiness assessment](../docs/phase6_application_readiness.md)
supports a read-only evidence viewer with inference and live explanations gated.


## Phase 10D operational validation

Which authorized incident collection can provide model-independent evasion adjudication, suitable controls, and incident and capture linkage for an independently powered test? [Acquisition specification](../docs/phase10d_operational_validation_report.md).
