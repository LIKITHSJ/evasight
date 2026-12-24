# Phase 8 SHAP qualification

Expected gradients used a checksum-bound 128-row train-only background, scaled 79-feature input and raw sigmoid output. Development checks on four originals compared 1,024 with 4,096 draws. The smaller budget passed 4/8 with median absolute residual .02889. The larger budget passed 6/8 with median .00391 and was selected by the frozen rule.

On six separately selected test originals, the 4,096-draw configuration passed **7/12** distinct completeness checks. Median absolute residual was .01503 and the maximum was .04951 probability units. Median between-seed absolute-rank Spearman was .976 and median top-10 Jaccard was 1.000. All six replay differences were zero and no numerical attempt failed. Eighteen qualification explanations including replays used 3.184 s of method compute time. The combined qualification worker used 8.625 s wall time and 1,241.5 MiB peak working set.

The frozen qualification requires all 12 distinct runs to meet the .02 residual threshold. The setting therefore remains **experimental**. The application shows signed contributions, original values, base and explained output, residual, seed, reference provenance and per-result quality status. A result that meets its own threshold does not qualify the setting or support an alert.
