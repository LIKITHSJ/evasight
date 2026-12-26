# Phase 10B frozen SHAP numerical protocol

Use the existing checksum-bound float32 scaler, 79-column feature order and
CPU evaluation-mode CIC-IDS2017 MLP. Explain the raw positive-class sigmoid
probability. The calibrated result is displayed separately.

Use PCG64 seed 100201 to draw 32 positions without replacement from the
entire training partition. Keep the ordered positions fixed across methods.
An independent second training background, seed 100202, is used only for
background-mean sensitivity on development data. It does not enter selection.
The empirical masker defines an interventional feature game. Its masked
feature combinations are numerical evaluations and do not establish
physically realizable network flows.

Use PCG64 seed 100203 for four validation originals, two per class, excluding
recorded Phase 6, 8 and 9 development IDs. Compare stock GradientExplainer
with 4,096 draws, DeepExplainer with explicit sigmoid module and built-in
additivity validation, and stock PermutationExplainer with 4 and 16
antithetic permutations. Use seeds 42, 43 and 42 replay per case. Use batched
model evaluations. DeepExplainer has no estimator seed. Repeated output
with a fixed reference is determinism, not between-seed estimator evidence.
Also probe DeepExplainer's historical functional sigmoid wrapper on one
development case. Confirm wrapper parity on the background and all evaluated
originals against the bundle predictor.

For the gradient baseline, decompose the sampled completeness residual into
an empirical-reference-mean term and a remaining integration term using the
installed PyTorch GradientExplainer sampling schedule. Independently compare
float32 and float64 prediction means on the same inputs. Neither check
adjusts any attribution. For permutations compare paired low-to-high-budget
rank and L1 differences per seed and distinguish additivity from convergence.

Select among stochastic genuine SHAP settings with all eight distinct
development passes, four valid replays within 1e-7 and four defined rank
comparisons with median at least .80. Prefer the smaller permutation setting
only if its paired low-to-high median rank is at least .95 and median relative
L1 at most .15. Otherwise prefer the larger setting if it meets the gate.
If both GradientExplainer and permutation qualify for selection, prefer
the permutation game because each full traversal accounts for the output
difference without Monte Carlo path-integral error.

After selection, use PCG64 seed 100204 for six new original test rows, three
per class. Exclude the checksum-bound historical ledger, Phase 6 recorded
test IDs, all Phase 8 original positions and all Phase 9 parity positions.
Validation and test partitions are distinct. Freeze the selected algorithm,
budget, observations, feature order, background and seeds before computing
any qualification outcomes. Run qualification once with seeds 42, 43, 42.
Require every one of 12 distinct calls to pass absolute residual <= .02,
all six replay errors <= 1e-7, six defined rank comparisons and median
absolute-attribution Spearman >= .80. Reject incomplete, malformed or
inconsistent records and leave historical files intact.

Use one guarded child, two CPU threads, 120 s and 4 GiB per diagnostic run.
Interactive acceptance retains the existing 30 s and 2 GiB limits. This is
numerical qualification on original observations. Capture independence and
independent cybersecurity performance are outside its scope.
