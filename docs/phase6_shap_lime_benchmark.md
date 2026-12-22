# Phase 6C guarded SHAP and LIME benchmark

The [frozen protocol](phase6_original_flow_protocol_v1.md), [resource guard](../scripts/run_phase6_guarded_diagnostics.py) and [numerical worker](../scripts/phase6_original_flow_worker.py) drove a sequential Windows CPU run. The [machine-readable result](../artifacts/phase6_final/original_flow_diagnostics.json) binds the protocol, source, splits, model, scaler, prior-use ledger and development positions by hash. It never reads test explanation outcomes. The test file is read only to digest the bound snapshot.

| Worker | Completed / scheduled | Measured method time | Measured wall time including imports | Peak working set | Method throughput |
| --- | ---: | ---: | ---: | ---: | ---: |
| SHAP, 512 draws per explanation | 18 / 18 | 0.671 s | 4.433 s | 659.9 MiB | 26.8 explanations/s |
| LIME, 1,024 fit and 1,023 evaluated holdout draws per explanation | 36 / 36 | 1.560 s | 5.821 s | 668.0 MiB | 23.1 explanations/s |

There were six validation originals, two distinct seeds and one replay. LIME used two representations. Replay produced zero weight difference for both methods and both LIME settings. All scheduled calls completed, with zero nonfinite SHAP vectors and zero undefined LIME holdout R². Quality flags are reported separately. The diagnostics used CPU PyTorch 2.15.0+cpu with two configured threads and no available CUDA. The guard attached workers before numerical imports, imposed 4 GiB of committed job memory, sampled peak working set every 20 ms and enforced a 120-second wall deadline. It would terminate the job on a guard failure. Both workers finished below their caps.

An illustrative 200-original, 10-seed run at the exact smoke settings and same marginal throughput would imply about 75 seconds of SHAP compute and about 173 seconds of LIME compute for both representations, excluding startup and added I/O. These are linear workload projections, with no measurement at this scale. The original paired protocol’s 100,000 SHAP draws and operational throughput are different workloads and remain unbenchmarked. Any larger study requires a qualified cohort, a reviewed quality configuration, benchmarked full numerical settings and separate workload approval.
