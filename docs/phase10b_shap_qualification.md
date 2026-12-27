# Phase 10B SHAP remediation and local qualification

## Root cause

The model uses 79 standardized float32 inputs, ReLU hidden units and
evaluation-mode dropout. Its final logit is mapped through sigmoid. The
isotonic calibrator remains outside the attribution target. The explicit
sigmoid module matched the model's raw prediction on every examined batch
with zero error. The float64 comparison changed raw output by at most
5.26e-8 across development and primary reference rows. The qualification
reproduced archived raw and calibrated scores and verified shapes.

The 4,096-draw expected-gradients baseline had maximum completeness error
.04123 on development data. Reconstructing the installed SHAP 0.51.0 random
schedule separated the sample-reference mean term from the remaining
integration term. Their median absolute magnitudes were .00796 and .01103,
and maxima .00953 and .03483. These magnitudes support finite Monte Carlo
path integration and finite reference sampling as the observed causes.
Wrapper parity and the precision comparison do not support a target or
rounding mismatch of the observed magnitude. The independent secondary
32-row background moved the raw base from .21943 to .12813. This is a
separate sensitivity result and cannot be inferred from same-reference
seed replay. The old first-4,096-positions frame did not sample the rest of
training. The new sample covers the full eligible training sampling frame.

## Development results

All comparable candidates used four development originals and the same
32-row reference. The functional-sigmoid DeepExplainer probe used one
development original. Timings and memory below come from separate guarded
processes repeating only the frozen development inputs for resource
measurement. Their scientific outputs reproduced. These cold-run times
include model, interpreter and library initialization.

| Method | Completeness checks | Median / max absolute residual | Median rank | Wall s | Peak bytes |
| --- | --- | --- | --- | --- | --- |
| GradientExplainer, 4,096 draws | 5/8 | .01566 / .04123 | .98945 | 6.843 | 1336475648 |
| DeepExplainer, explicit sigmoid | 8/8 | 3.70e-8 / 8.34e-8 | 1.000 deterministic | 3.657 | 1308200960 |
| DeepExplainer, functional sigmoid probe | 0/2 | Additivity assertion | Undefined | 3.703 | 1308655616 |
| PermutationExplainer, budget 4 | 8/8 | 7.05e-15 / 4.46e-13 | .76416 | 7.406 | 1427013632 |
| PermutationExplainer, budget 16 | 8/8 | 8.41e-15 / 2.61e-13 | .92411 | 8.187 | 1434861568 |

DeepExplainer retained its built-in additivity check. The functional sigmoid
probe failed on all three calls with about .21539 discrepancy. The explicit
sigmoid module made the nonlinearity visible to the PyTorch DeepExplainer
hooks and the parity test confirmed the same prediction. Its fixed-reference
seed repeats measure determinism. They provide no evidence of robustness to
background resampling.

The permutation implementation uses forward and reverse marginal changes
against an empirical masker. Complete traversals telescope. The observed
additivity does not establish per-feature convergence. The low-to-high
paired median absolute-attribution rank correlation was .91250 and median
relative L1 was .38870. The lower budget therefore failed both the rank
screen and the low-to-high agreement rule. Budget 16 met the frozen
development screen. The stated budgets use 2p+1 mask evaluations per
nominal permutation. SHAP can take additional traversals on rows with
invariant features. Statistical substitutions are evaluated only as model
inputs within the offline worker and need not be realizable network flows.

[GradientExplainer](https://shap.readthedocs.io/en/stable/generated/shap.GradientExplainer.html),
[DeepExplainer](https://shap.readthedocs.io/en/stable/generated/shap.DeepExplainer.html),
[PermutationExplainer](https://shap.readthedocs.io/en/stable/generated/shap.PermutationExplainer.html)

## Frozen qualification and application

The qualification register binds the authorized local inputs by checksum,
ordered features, the 32 training IDs, the raw reference mean, the selected
16-permutation budget, SHAP and PyTorch versions and the seed schedule.
The frozen ledger lists the Phase 6, 8 and 9 exclusions per partition and
the four Phase 10B development records. Six separately sampled test
originals were evaluated exactly once under the frozen qualification
protocol. No candidate selection used these outcomes.

Permutation SHAP passed 12/12 distinct checks and all six replays.
There were six defined rank comparisons, median Spearman .932757,
zero numerical failures and zero maximum replay error. Median absolute
residual was 1.0092e-13 and the maximum was 1.2849e-12.
Qualification used 8.109 s wall time and 1407877120 bytes peak working set.
A separate arithmetic check recomputed residuals, ranks and replay errors
from the full per-case attribution records.

The guarded application verifies the frozen configuration, qualification
result and implementation digests before enabling SHAP. It checks the
feature order and raw prediction and base-value consistency at execution.
A failed per-result quality check carries an unreliable state. Edge
verified the displayed algorithm, quality badge, cancellation, a 79-weight
JSON report and matching raw prediction. The observed interactive job took
8.016 s and 1430319104 bytes within the existing 30 s and 2 GiB limits.
The checks and historical records for LIME remain in place.

This result qualifies numerical behavior for the fixed empirical reference,
model, package, budget and tested originals. It is not capture-held-out
validation, a claim of causal attribution, a stability guarantee across
background samples, or evidence of operational detector effectiveness.

## Review records

- [Frozen protocol](phase10b_protocol.md)
- [Development comparison](audit/phase10b_development.json)
- [Isolated resource profiles](audit/phase10b_resources.json)
- [Frozen selected configuration and exclusion ledger](audit/phase10b_freeze.json)
- [Qualification and per-case outcomes](audit/phase10b_qualification.json)
