# Phase 8 frozen engineering and diagnostic protocol

## Numeric parity

The CIC-IDS2017 Improved full MLP is the only execution candidate. Bind the
test, train, validation, checkpoint, preprocessor, prediction cache and
conservative prior-use ledger to their recorded SHA-256 identities. Use PCG64
seed 81801 to draw 16 observations per recorded binary label from sorted test
positions, excluding all 491 ledger positions. Preserve the declared feature
order, float32 scaling, sigmoid of the model logit and the saved isotonic
transform. Use a calibrated cutoff of 0.50 with inclusive ties. Require exact
label and category alignment, maximum absolute discrepancy at most 1e-6 for
raw and calibrated probabilities and complete threshold agreement on both
scores. Operational browsing is restricted to the parity-checked positions.
Model agreement is a software check and carries no new accuracy claim.

## Development selection and exploratory qualification

Select four validation originals, two per class, using the same generator
after the parity draw. Exclude results previously used in both Phase 6
development runs. For qualification take the first three parity cases per
class in sorted order. These six test rows are separated from configuration
selection. Historical whole-test score exposure and incomplete case-level
history preclude an independent scientific generalization claim.

Build one 128-row training-only background with PCG64 seed 81802 from the
first 4,096 training positions. Freeze two SHAP expected-gradients budgets
(1,024 and 4,096 draws), and two continuous LIME ridge settings (alpha 1,
default kernel width and half-width, no feature selection). Use standardized
numeric inputs and raw positive-class probability. Each LIME fit has 1,024
draws; an independent seed-offset neighborhood supplies 1,023 held-out
points after excluding the anchor. For each method, rank settings on
development originals by count passing both distinct seeds, then by median
absolute completeness residual (smaller) or median held-out R² (larger),
then by lower compute setting. Score qualification exactly once with the
selected settings and seed schedule 42, 43, 42 (replay).

SHAP passes an attempt at finite absolute completeness residual ≤ .02.
LIME requires finite held-out weighted R² ≥ .5 and absolute anchor error
≤ .05. To qualify a method require all twelve distinct qualification attempts
to pass, all same-seed replays to agree at absolute tolerance 1e-7, and median
between-seed absolute-rank Spearman ≥ .80. Record top-10 overlap and quality
failures. Constant ranks or unavailable diagnostics never pass. If a finite
setting fails the study gate but runs reliably within resource limits, expose
it as experimental with its per-request quality result. Freeze this plan
before diagnostic execution. Preserve Phase 6 source and historical results.

## Resource bounds

Use one sequential Windows worker, two CPU threads, 4 GiB committed job
memory, 4 GiB monitored peak working set and a 120-second diagnostic wall
limit. At most 32 development and 36 qualification explanations total.
The interactive service accepts one job at a time with no pending queue,
30-second wall timeout, 2 GiB worker memory, explicit cancellation, a bounded
result cache and no writes to evidence. A disconnected client can leave
only one bounded job until its deadline. Terminate on any guard failure.
