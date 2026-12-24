# Phase 5 exploratory analysis protocol v1

## Question and scope

Among changed rows at epsilon 1.00, compare clean-to-transformed SHAP instability
between the four rows that crossed the calibrated detection threshold and the
seven that remained detected. The 13 unchanged rows are consistency controls.
The budget and metric were chosen after the pilot outcomes were known. The
24 selected, initially detected malicious observations are the observational
units. Budgets are repeated conditions and seeds are explanation repeats.
Results are descriptive. The analysis uses existing explanations, performs no
hypothesis tests, and fits no detector.

## Reproduction

From the repository root, use the existing environment. The analysis creates
its versioned output directory and refuses to overwrite an existing directory.

```powershell
& .\.venv\Scripts\python.exe -B scripts/analyze_paired_shap_conservative_v2.py
& .\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_analyze_paired_shap_conservative_v2.py
& .\.venv\Scripts\python.exe -B -m pytest -ra -p no:cacheprovider
& .\.venv\Scripts\ruff.exe check --no-cache scripts/analyze_paired_shap_conservative_v2.py tests/test_analyze_paired_shap_conservative_v2.py
git diff --check
```

The analysis script is version 1. Python 3.11.6, NumPy 2.4.6, pandas 3.1.1,
SciPy 1.17.1, and Matplotlib 3.11.2 were used. PyArrow 26.0.1 was used for
capture provenance. The manifest records exact input paths and trusted hashes
for the five corrected paired-SHAP files and the verified feature-order
reference. It also records the analysis script hash and all 18 analysis
output hashes. All 16 trusted Phase 4 checks and six prospective baseline
comparisons passed. Prospective digests establish continuity with Phase 4R.

The results directory is
`artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v1`.
The original historical analysis and Phase 4 artifacts retain separate paths.
The NPZ is opened with pickle disabled.

## Definitions and validation

For each row and budget, average the signed SHAP vectors in their archived
79-feature order across seeds 42–51. MAAD is the mean absolute difference of
those vectors, in raw-probability attribution units. Absolute L1 is the sum of
the same absolute differences and equals 79 times MAAD. Relative L1 divides by
the clean vector's L1 norm floored at 1e-12. The actual norm, floor activation,
and a descriptive near-zero flag for norms below 1e-8 are recorded. Spearman
uses SciPy average ranks on feature magnitudes and records constant-vector
results as undefined. The historical top-20 Jaccard uses NumPy argsort of
attribution magnitudes. A separate comparison breaks equal-magnitude ties by
ascending feature index. No cutoff ties were observed.

The 96 unique (epsilon, test row ID) records are checked against condition CSVs
and NPZ arrays for observation and category order, group flags, input changes,
and scores. The feature order is checked against the verified background
archive. Recomputed metrics are checked against the saved paired CSV with
absolute tolerance 1e-12 and relative tolerance 1e-9. The same tolerances
apply to the seed means, score reconciliation, completeness residuals, and
signed attribution sum SE checks. Group flags and unchanged vectors are
compared exactly. Evasion uses isotonic-calibrated probability below 0.5.
Clean margin is calibrated probability minus 0.5 and serves as context only.

Completeness is raw probability minus expected background probability minus
the signed attribution sum. Feature SD and signed-sum SD use sample SD across
the seeds. The signed sum can mask opposing per-feature changes. Matched-seed
MAAD takes absolute differences before averaging across seeds, which generally
differs from MAAD on the mean vectors. The epsilon 0.10 condition reuses the
clean explanations for all seeds.

The primary effects are the difference of group medians and Cliff's delta,
both oriented as crossed minus changed-but-detected on the reported metric
scale. For similarity metrics, higher values mean greater similarity. Exact
floating-point equality defines ties in the cross-group counts. The 28 pairs
are comparisons among 11 observations. Leave-one-out omits each of those 11
flows in turn. Seed-specific contrasts quantify explanation randomness on
the same flows. Neither diagnostic estimates population uncertainty.

## Output schema and figures

| Output | Grain and content |
|---|---|
| `observations.csv` | 96 rows keyed by epsilon and test row ID. Category, group flags, separate clean and transformed raw and calibrated scores, clean margin, recalculated and recorded metrics, denominator and rank diagnostics, completeness, and seed variability. |
| `descriptives.csv` | One row per available epsilon, group, and metric. Count, defined count, mean, median, sample SD, extrema, linear-interpolation quartiles, and IQR. Undefined cells use `NA`. Empty groups have no fabricated summaries. |
| `effects.csv` | Five epsilon 1.00 metric contrasts with group medians, median difference, pair counts, ties, and Cliff's delta. |
| `leave_one_out.csv` | Eleven epsilon 1.00 MAAD contrasts keyed by the omitted observation. |
| `matched_seed_maad.csv` | 960 rows keyed by epsilon, observation, and seed. |
| `matched_seed_effects.csv` | Ten epsilon 1.00 MAAD contrasts keyed by seed. |
| `manifest.json` | Script and input provenance, software versions, tolerances, and results SHA-256 manifest. |

Each figure is available in 300 dpi PNG and vector PDF. Figure 1 shows group
counts, figure 2 individual primary MAAD values, figure 3 paired trajectories,
figure 4 individual secondary metrics, figure 5 matched-seed ranges with
seed-mean-vector MAAD points, and figure 6 clean margin versus MAAD.

## Observed results

| Epsilon | Unchanged | Changed, detected | Crossed | Median MAAD, changed detected | Median MAAD, crossed |
|---:|---:|---:|---:|---:|---:|
| 0.10 | 24 | 0 | 0 | — | — |
| 0.25 | 22 | 2 | 0 | 0.009702 | — |
| 0.50 | 21 | 1 | 2 | 0.003128 | 0.015091 |
| 1.00 | 13 | 7 | 4 | 0.002987 | 0.019207 |

Unchanged rows had MAAD zero throughout. At epsilon 1.00, median difference
was +0.016220 and Cliff's delta +1.000 (28 greater, zero smaller, zero ties).
The leave-one-out median differences ranged from +0.012595 to +0.019845,
with delta +1 in all 11 omissions. Matched-seed median differences ranged
from +0.016125 to +0.016368, with delta +1 for every seed. Relative L1 was
higher and Spearman similarity lower in the crossing group. Top-20 Jaccard
similarity was higher in the crossing group, which is a disagreement with
the broader claim that every aspect of explanation stability decreases.

## Capture provenance and interpretation

A read-only exact join recovered 24 unique matches in the existing interim
Parquet. The candidate lookup used pandas row hashes on all 83 float32 flow
features in the processed test representation plus label and category.
Each candidate was checked for exact equality over those fields. The interim
source column was verified against the source column of the timestamp sidecar
over the entire input before assigning provenance. The test row positions
were never used as sidecar offsets. This check used the processed test SHA-256
from the trusted dataset manifest. The observed interim and sidecar digests are
`8791BCADE5AFDCD54470223F6A7A155879303C587F4C6A605F2867CC2125A967`
and `FDA9CD9D2215E9AE85FF77EEF32770206022DAB9ED8A64F0EC7FEC8739F901BF`,
respectively. Those two values describe the local provenance inputs.

All four crossing rows are Thursday Web attacks. Two Brute Force rows share
the interval 12:54–12:57 and two XSS rows share 13:32–13:34. The seven changed,
detected rows are two Tuesday SSH-Patator flows, two Wednesday DoS Hulk flows,
one Wednesday DoS GoldenEye flow, and two Friday Botnet flows. Clean margins
were 0.162806 for every crossing row and 0.369185–0.486256 for the seven
changed, detected rows. Category, capture day, and score margin therefore
separate the groups in this pilot. Removing a single flow or varying the seed
does not address these differences. The pilot motivates comparison in a
larger, independently selected and capture-aware cohort, with a prospective
metric and budget protocol. It supplies no population estimates, causal
claims, detector validation, or evidence of packet-level realism. No primary
attack operator has been approved.
