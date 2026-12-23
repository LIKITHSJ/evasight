# Phase 10C anchor-weighting follow-up v1

Reuse the expanded empirical neighborhood, training sample, raw probability
target and held-out Gaussian kernel of the previous frozen configuration.
Compare its unit anchor weight to anchor shares 0.005, 0.02, 0.08 and
0.25 of total fitting weight, with ridge alpha 0.03 and a free intercept.
Set the anchor weight to share times non-anchor mass divided by one minus
share. This makes anchor influence comparable across neighborhood sizes.
Fit through LimeBase using its public weighted regressor interface.

Development uses the six previous validation cases. Select the smallest
share passing all twelve quality checks, all six replay quality checks
and coefficient comparisons at tolerance 1e-7, all six defined rank
comparisons with median absolute-attribution Spearman at least 0.80, and
zero incomplete or numerical failures. Confirm the selected policy once
on six untouched validation originals, three per label, seed 100304.
Only then may a single fresh qualification cohort be drawn using seed
100305 and the cumulative test exclusions. Use seeds 42, 43, 42 per
observation. The qualification gate is identical to the development
gate. Freeze source, input, development evidence and cohort bindings
before computing qualification outcomes.

The anchor residual is an in-sample diagnostic. Held-out fidelity
evaluates generalization within the selected empirical neighborhood.
The anchor term changes the weighted linear projection objective without
fixing the intercept or changing holdout weights.
