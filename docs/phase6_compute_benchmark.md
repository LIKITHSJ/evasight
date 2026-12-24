# Phase 6C development compute benchmark

The [benchmark script](../scripts/benchmark_phase6_original_flow.py) used six genuine CIC-IDS2017 validation originals, three per class, selected with PCG64 seed 61303. The 128-row training reference came from the first 4,096 training rows. That reference is a convenience sample for resource diagnostics. The existing 79-feature MLP and preprocessor were held fixed. The checksum-bound [benchmark result](../artifacts/phase6_adaptive/development_benchmark.json) records dataset and model hashes, IDs, features, package versions and measurements.

## Measured results

The machine reported 24 logical processors, 33.4 GB physical RAM and about 279 GB free. The run used PyTorch 2.15.0+cpu, no available CUDA device and two PyTorch/BLAS threads. It took 0.720 seconds from entry to the point before output serialization, excluding imports. Peak process working set was 689,934,336 bytes (658 MiB), including imports and Parquet loading. Method-phase memory values are cumulative process peaks. They cannot be interpreted as incremental method allocations.

| Diagnostic | Measured result |
| --- | --- |
| SHAP expected gradients, 256 draws per flow/seed, two seeds | 0.093 and 0.085 seconds for six flows per seed. Median absolute per-seed completeness residual 0.0020, maximum 0.1186 probability units. Median between-seed top-10 Jaccard 0.742. |
| LIME continuous standardized inputs, 512 draws, two seeds | 0.038 seconds across 12 fit calls. Median fitted weighted R² 0.266 and median anchor error 0.0059. Two calls reached both fitted R² ≥ .5 and anchor error ≤ .05. |
| LIME discretized inputs, same draws and seeds | 0.219 seconds across 12 fit calls. Median fitted weighted R² 0.452 and median anchor error 0.2811. One call reached both diagnostic cutoffs. |

The tested representation changed apparent fit and anchor error in opposite directions in this sample. Fitted-neighborhood R² measures in-sample local fit. Held-out surrogate fidelity remains unmeasured. Neither representation is qualified by this run. The cases and repeats cannot establish why historical fidelity was low or support a population conclusion.

## Resource and next gates

The smoke run used 3,072 gradient draws and 12,288 LIME neighborhood predictions, with budget checks between calls at 120 seconds after imports and a 4 GiB process working-set ceiling. Those checks do not preempt an individual call. The run used no execution path for attack searches or paired validation. Treat timings as measured at the stated workload only.

For a separately approved development qualification, benchmark realistic background and draw sizes in ascending shards with an external wall-clock and memory guard. Include imports, I/O, fitting and held-out predictions in the time budget. Predeclare a development configuration grid, inspect correlated-feature and neighborhood coverage diagnostics, and keep the training background fixed across comparable runs. Evaluate discretization, feature selection and neighborhood assumptions using held-out local samples. Record seeds, endpoint IDs, draw counts, score semantics and package versions. Use bounded batches, benchmark one worker before any parallelism, and prevent nested BLAS oversubscription. For an approved larger job, use immutable checksum-bound inputs and separate atomic shard outputs. A resume must verify configuration, hashes, IDs and seed ranges before skipping a shard. Full-scale time and memory have not been established. The reduced smoke configuration supplies no substitute for the confirmatory settings.
