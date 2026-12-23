# Phase 10C LIME development and qualification

Phase 10B approval is recorded in the acceptance register. The GitHub
branch and the workspace both pointed to commit
837cd96789f729048513bc9480f00047b39c9f23 at the start of Phase 10C.

## Historical diagnosis

Phase 6 continuous and discretized LIME each passed 0/12. The observed
reference had 91 feature pairs with absolute correlation at least 0.9.
Continuous neighborhoods had 35.6% of scored coordinates outside the
observed marginal reference ranges. Discretization reduced that fraction
to 16.8%, with worse median holdout fidelity and anchor error. The
continuous effective sample size was approximately 961. Phase 8 continuous
LIME again passed 0/12, with median fitted and held-out R² of 0.4034 and
0.1239, median anchor error 0.0391, rank correlation 0.6927 and exact
replays. Halving its kernel bandwidth hurt development holdout fidelity.
Phase 9's empirical ridge screen passed at most 2/8, with median fitted
and holdout R² of 0.7441 and 0.3346 at its stronger setting.

The Phase 10C continuous reproduction had full weighted design rank,
median held-out variance 0.0308 and median effective holdout count 825
(range 93–1,002). Median ridge-system condition number was 3.08.
Its persistent fitted-to-holdout gap and low rank stability therefore
occurred even with substantial output variation, good typical
conditioning and exact replay. Independent Gaussian sampling breaks
dependencies observed in the training inputs. The historical comparison
supports neighborhood mismatch and linear approximation error, while
the experiment cannot apportion the error between those causes.

Empirical neighborhoods retain original joint observations. The first
three empirical configurations had weighted design ranks between 38 and
65 for 79 features. One anchor's held-out model variance was below
1e-12 across seeds and replay despite effective sample sizes often near
the absolute holdout count. Scaling, lower ridge regularization and
kernel changes jointly affected conditioning and attribution ranks.
These comparisons do not isolate their individual causal effects.
Expanded support resolved the undefined scores, but the expanded
candidate's largest development anchor error exceeded 0.35 even with
held-out R² over 0.94 on that run. Stronger locality weighting improved
anchor agreement while reducing median held-out fidelity. Empirical
coefficients describe local slopes in the stated feature representation.
They have no additive SHAP or causal interpretation.

## Development outcomes

| Candidate | Fitted R² | Held-out R² | Anchor error | Rank Spearman | Checks passed | Undefined runs including replay | Wall s | Peak GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Continuous | .4215 | .2874 | .00562 | .5678 | 0/12 | 0 | 2.49 | 1.14 |
| Empirical | .3189 | .1409 | .00030 | .9452 | 2/12 | 3 | 3.45 | 1.26 |
| Empirical conditioned | .1865 | .1010 | .00011 | .9080 | 2/12 | 3 | 3.80 | 1.26 |
| Empirical broad kernel | .4629 | .1511 | .00168 | .8350 | 2/12 | 3 | 3.83 | 1.27 |
| Empirical expanded | .9402 | .9404 | .04677 | .9361 | 6/12 | 0 | 4.66 | 1.29 |
| Empirical expanded, stronger locality | .8626 | .8569 | .00491 | .9414 | 10/12 | 0 | See audit | See audit |

Metrics in the table are medians over defined comparisons. All defined
same-seed replays were exact. Complete development JSON includes effective
sample size, variance, weighted design rank, ridge condition estimates,
wall time, peak working set and per-attempt measurements. LIME 0.2.0.1
LimeBase fitted the surrogates. The historical continuous reproduction
uses the installed tabular package's private neighborhood generator to
obtain independent held-out rows while preserving the historical
distribution. The empirical variants use the public LimeBase interface.

## Independent qualification outcome

The selected configuration passed 10/12 distinct quality checks. All six
rank comparisons were defined with median Spearman 0.96598. All six
replays were valid and exact. There were zero incomplete or numerical
failures. Median held-out R² was 0.80076 and median anchor error was
0.000743. Test observation 215671 had held-out R² of 0.89370 and 0.89035,
with anchor errors of 0.10540 and 0.09822. Its replay repeated the first
failure exactly. This establishes an anchor bias for the frozen linear
surrogate on that observation despite good predictive fidelity across
its empirical neighborhood. The comparison cannot establish that all
local linear surrogates must fail.

The research process used 3.79 seconds and 1.27 GiB peak working set.
The guarded application integration gate remained closed. The browser
screenshots cover the existing experimental LIME and qualified SHAP
views. They do not show the research candidate. The frozen test cohort
is now prior-use data for subsequent Phase 10C work.

[Protocol](phase10c_protocol.md) ·
[Frozen configuration](audit/phase10c_freeze.json) ·
[Qualification evidence](audit/phase10c_qualification.json)
