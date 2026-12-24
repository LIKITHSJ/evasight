# Phase 6D exploratory original-flow explanation quality

The six validation originals were selected independently of explanation outcomes. They already belonged to the model-development validation partition, and this study supports only exploratory quality statements. The distinct-seed summaries below refer to 12 observation–seed runs per configuration across six originals. The third pass checks replay only. No significance tests or population estimates are reported.

| Metric | SHAP | LIME continuous | LIME discretized |
| --- | ---: | ---: | ---: |
| Median absolute completeness error, min–max | .0161 (.00014–.1920) | — | — |
| Median fitted weighted R² | — | .4071 | .2863 |
| Median held-out weighted R², min–max | — | .2912 (−30.4967–.3037) | .1473 (.0791–.2933) |
| Held-out weighted R² interquartile range | — | .2705–.2957 | .1061–.2009 |
| Median absolute anchor error, min–max | — | .0544 (.000002–.5232) | .3963 (.0397–.6190) |
| Quality failures among 12 distinct runs | 6 | 12 | 12 |
| Median between-seed absolute-rank Spearman across originals | .866 | .534 | .613 |
| Median between-seed top-10 Jaccard across originals | .742 | .667 | .429 |
| Maximum same-seed replay weight difference | 0 | 0 | 0 |

The SHAP quality threshold was residual above .02. For LIME a run passed only when holdout R² was at least .5 and anchor error at most .05. The SHAP median absolute residual was .00086 for the three benign originals and .10223 for the three malicious originals across the two distinct seeds. All six flagged SHAP runs were on the three malicious cases. Median continuous LIME holdout R² was .2938 for benign and .2665 for malicious originals. For discretized LIME it was .1272 and .1554 respectively. These class summaries are conditional on the selected cases, score distributions and small configuration. They cannot support a directional class effect.

The reference rows contained 91 nonconstant feature pairs with absolute correlation at least .9. Median fractions of out-of-range holdout coordinates were .356 for continuous and .168 for discretized, over nonconstant coordinates relative to the small background’s observed ranges. That comparison diagnoses marginal extrapolation only. Median effective holdout counts were approximately 961 and 1,022 respectively. Neither a high effective count nor the lower out-of-range fraction qualified the surrogate. The continuous setting had one or more extreme negative held-out values. The range is retained without clipping. These observations are compatible with neighborhood mismatch and local linear approximation error. This design does not isolate their causes.

Across finite matched runs, median SHAP/LIME absolute-rank Spearman was .253 for continuous LIME and .318 for discretized LIME. Median top-10 Jaccard was .292 and .176 respectively. **Zero matched runs passed both methods’ quality gates**, so the rank comparisons describe the computed outputs only. Same-seed replay establishes implementation repeatability for these inputs. It does not establish validity of either explanation. See the [benchmark report](phase6_shap_lime_benchmark.md) for cost and the [machine-readable results](../artifacts/phase6_final/original_flow_diagnostics.json) for per-run records.
