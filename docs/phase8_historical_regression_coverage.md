# Phase 8 historical regression coverage

The release closure run collected 180 tests, passed 73, recorded zero failures
among executed tests and left 107 unexecuted. The covered inventory includes
dataset loading and splitting, improved CIC-IDS2017 preprocessing, MLP checks,
paired-SHAP statistical and revision checks, the runner's mocked rejection
paths, Phase 7 and Phase 8 API coverage and two fail-closed search checks.
The [release test record](application_testing.md) preserves the original run.

During reconciliation, 11 previously unexecuted cases passed in 1.92 seconds.
They check invalid budgets, invalid grid levels and rejection of custom steps
in the restricted modes. These tests exercised rejection paths without running
attack generation. The cumulative inventory now has 84 passing cases and
96 unexecuted cases out of the original 180. This combines two audit runs.

The remaining gaps are historical CIC-IDS perturbation and UNSW perturbation
tests and the remaining search-suite cases. These suites contain execution
tests as well as guard or identity checks. They were not used to generate or
retune historical results. The audit made no changes to tests, scientific
criteria or application configuration.
