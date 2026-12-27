# Phase 10C empirical LIME qualification protocol

The selected development candidate is empirical-expanded-local. It passed
10 of 12 development quality checks and had median held-out weighted R²
of 0.8569, six defined rank comparisons and six exact replays. Selection
used validation data only.

The target is the raw positive-class MLP probability. Sample 65,536
training positions without replacement with NumPy seed 100302. Apply the
checksum-bound production preprocessor in feature order and deduplicate
model inputs. Exclude exact model-space duplicates of each anchor. Rank
reference rows by Euclidean distance after dividing model-space
coordinates by training-reference standard deviations floored at 0.1.
Split the closest 16,384 originals by seeded permutation into equal fit
and holdout sets. Include the anchor as the first fitting row only. Use
a Gaussian distance kernel with bandwidth 0.35 times the median
non-anchor fit distance. Fit all feature coefficients via LimeBase 0.2.0.1
with an SVD ridge regressor and alpha 0.03. Coefficients represent changes
in local surrogate probability per unit of the scaled feature.

The estimand is the weighted linear projection around the anchor under
this sampled empirical reference distribution. It depends on the distance
metric and includes only observed training rows plus the original anchor.
The expanded support may span distinct flow populations. Fidelity on that
support establishes neither counterfactual effects nor detector validity.

Draw three positions of each original label from the test partition
using seed 100303 and the cumulative prior-use exclusions. Neither model
predictions nor explanation outcomes enter the draw. Run seeds 42, 43,
42 per anchor. Held-out R² uses the weighted held-out mean and is undefined
when weighted output variance is at most 1e-12. Require 12/12 distinct
checks at R² >= 0.50 and anchor error <= 0.05, six valid replays
with maximum error <= 1e-7, six defined absolute-coefficient rank
comparisons with median Spearman >= 0.80, and zero incomplete or numerical
failures. Replays must also pass quality. Retain all outcomes. Any later
candidate requires a fresh cohort and an updated prior-use ledger.
