# Phase 8 LIME qualification

The finite candidate set used continuous standardized neighborhoods, ridge alpha 1, every feature, 1,024 fit rows and 1,023 scored independent holdout rows. The development comparison tested the default kernel width and half of that width. Neither passed any of eight development attempts. Median held-out R² was .3003 for the default kernel and .1816 for the narrower kernel. The predeclared tie-break selected the default kernel.

Across six separate test originals, median fitted weighted R² was .4034, median held-out weighted R² was **.1239**, and median absolute anchor error was **.0391**. **Zero of 12** distinct attempts met both the held-out .5 R² and .05 anchor-error criteria. Median between-seed absolute-rank Spearman was .693 and top-10 Jaccard .909. Replay differences were zero and all outcomes were numerically defined. Eighteen qualification explanations including replay used .116 s of method compute time. The shared worker wall and peak working set are reported in the SHAP report.

The implementation remains **experimental**. Each result visibly reports its fitted and held-out fidelity, anchor error and failure warning. Improved replay or rank overlap cannot establish useful surrogate fidelity.
