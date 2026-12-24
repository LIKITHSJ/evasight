# Evasight

**Do explanations of a network intrusion detector stay stable under constrained flow-feature evasion?**

Evasight investigates whether SHAP and LIME explanations of flow-based intrusion detectors stay stable under aggregate flow-feature transformations motivated by packet padding and delay. Aggregate flow-feature consistency does not establish packet-level realism. Explanation instability is not yet a validated evasion detector.

![Threat model](paper/figures/threat_model.png)

## What is in this repository

- **Constrained flow-feature transformations** for CICFlowMeter features (CIC-IDS2017, CSE-CIC-IDS2018) and Argus/Zeek features (UNSW-NB15). The historical padding- and delay-inspired transformations use budgets relative to each flow, flow-meter timeouts measured from the data (120 s and 5 s for CICFlowMeter, 60 s for Argus), validity rules that clean traffic satisfies, and feature controllability tables (`configs/`).
- **Leak-aware splits**: conflicting labels dropped, duplicate feature vectors removed, no feature vector in two partitions, per-class time blocks for the CIC datasets, and metadata such as the capture day kept out of the model.
- **Calibrated XGBoost baselines** and a gated attack runner.
- **Explanation stability analysis** with SHAP and LIME is in progress.

## Previously reported historical XGBoost results

These calibrated XGBoost results were previously reported on the test splits. Evasion is the share of initially detected malicious flows whose score fell below 0.5 after transformation. The historical experiments and the corrected Phase 4 CIC-IDS2017 MLP sensitivity experiment are separate.

| Dataset | Features | AUC | Evasion at ε = 0.1 | Evasion at ε = 1.0 |
|---|---|---|---|---|
| CIC-IDS2017 (improved) | 79 | 0.9988 | 0.06% | 0.15% |
| UNSW-NB15 (mean of 3 seeds) | 40 | 0.9647 | 3.11% | 8.21% |
| CSE-CIC-IDS2018 (improved) | 79 | 1.0000 | 0.00% | 0.04% |

UNSW-NB15 leaves out `stcpb` and `dtcpb`, which are random TCP sequence numbers. Across the three seeds, evasion at ε = 1.0 ranges from 7.06% to 9.10%. The two CIC datasets use one seed each.

In these reported experiments, UNSW-NB15 had the lowest test AUC and the highest observed evasion rates at both tabulated budgets. On CIC-IDS2017, most evasions are slow DoS attacks. On CSE-CIC-IDS2018 the near-perfect score partly comes from the TCP initial window size, which fingerprints the attackers' operating system: a shortcut that padding and delay cannot touch, and one we report rather than hide.

## Data

We use the improved releases of CIC-IDS2017 and CSE-CIC-IDS2018 by Liu et al. (IEEE CNS 2022), available from the [project page](https://intrusion-detection.distrinet-research.be/CNS2022/), and the official training and testing sets of UNSW-NB15. The data is not redistributed here. SHA-256 checksums of the files we used are in `docs/`.

## Reproduce

Use an isolated workspace and separate output locations when reproducing experiments to protect existing datasets, models, and result artifacts.

### Execution modes

- `blocked` rejects execution through the attack runner. The underlying search defaults to blocking nonzero searches.
- `historical` preserves the legacy execution path for reproducing historical experiments.
- `conservative_sensitivity` supports exploratory analysis using the documented built-in conservative CIC-IDS2017 flow-feature policy. It limits changes to the documented padding-related allowlist and `flow_bytes_s` policy and preserves temporal features, Category B/C features, packet counts, victim-direction features, and fixed features. Custom UNSW transformations are unsupported.

No primary attack operator has been approved. The runner CLI requires an explicit `--execution-mode`. The examples below select `historical` to reproduce the previously reported XGBoost experiments.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -e ".[dev]"

# UNSW-NB15: load, split, train three seeds, attack each one
python -m evasight.data.loaders unsw
python -m evasight.data.split unsw
python -m evasight.models.gbdt unsw
for s in 1 2; do
  python -c "from pathlib import Path; from evasight.models.gbdt import main; main(seed=$s, data=Path('data/processed/unsw_nb15'), tag='xgb_unsw40_s$s')"
done
for t in xgb_unsw xgb_unsw40_s1 xgb_unsw40_s2; do
  python -u scripts/run_attack.py --execution-mode historical --data data/processed/unsw_nb15/test.parquet --tag $t --out artifacts/unsw40_attack/$t
done

# CIC-IDS2017 (improved): split, train, attack
python -m evasight.data.split
python -m evasight.models.gbdt
python -u scripts/run_attack.py --execution-mode historical --out artifacts/v5

# CSE-CIC-IDS2018 (improved): load, split, train, attack
python -m evasight.data.loader_cic2018_improved load 0.1
python -m evasight.data.split cic2018
python -m evasight.models.gbdt cic2018
python -u scripts/run_attack.py --execution-mode historical --data data/processed/cic_ids2018_improved/test.parquet --tag xgb_cic2018_improved --out artifacts/cic2018_improved

# Check that every processed dataset is ready for modelling
python scripts/check_ready.py
```

Reproducing the reported results depends on matching the dataset versions, splits, configurations, random seeds, and software environment, including dependency versions. Progress and decisions are logged in `docs/STATUS.md`.

## Authors

Likhith (threat model, data, attacks) and Sharath (models, explanations, evaluation).

## Status

Phase 6 completed a bounded original-flow explanation-quality study. No archived
pair qualified for independent confirmatory evaluation. See the
[quality results](docs/phase6_explanation_quality_results.md) and
[decision register](docs/phase6_research_decision_register.md).

## Local research application

Use Python 3.11+ with the repository `.venv` and Node.js 22+. From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r application/requirements.txt
npm.cmd --prefix application/web ci
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\start_evasight.ps1
```

Open **http://127.0.0.1:8765**. Press Ctrl+C in the terminal to stop. Use a
process-scoped execution policy as shown if Windows requires one for the local
script. For manual startup:

```powershell
npm.cmd --prefix application/web run build
.\.venv\Scripts\python.exe -B -m uvicorn application.server:app --host 127.0.0.1 --port 8765 --limit-concurrency 16
```

See the [user guide](docs/application_user_guide.md),
[architecture](docs/application_architecture.md) and [API](docs/application_api.md)
for evidence files and troubleshooting. The application serves verified saved
evidence and recorded summaries. Classification and explanation execution
remain outside the local viewer.

The retrospective Phase 5 SHAP analysis is complete. Its supplied analytical evidence was
independently accepted for exploratory interpretation. Prospective validation, incremental
value beyond model scores, and the corrected-cohort paired LIME comparison remain open.
The [working manuscript](paper/manuscript.md) and [revision 2 protocol](docs/phase5_exploratory_protocol_v2.md)
record the findings and reproducibility steps. Generated analysis outputs and figures are kept
in local versioned artifact directories and are available in the review package.

## Local research application

The localhost application provides offline classification for 32 verified
CIC-IDS2017 originals. Qualified Permutation SHAP and anchor-weighted
empirical-neighborhood LIME explain raw positive-class probability.
Phase 10C received final independent approval. Each LIME result shows
held-out weighted R? and anchor error and flags failed quality checks.
Run `start_evasight.cmd` and open `http://127.0.0.1:8765`. See the
[release guide](docs/phase8_release_readiness.md) for setup and artifact handoff
and the [user guide](docs/application_user_guide.md) for the workflow.


## Phase 10D operational validation

Phase 10D evaluated historical classification-failure screening and found no qualifying independent evasion cohort. The localhost explainers retain their Phase 10C qualification. [Phase 10D report](docs/phase10d_operational_validation_report.md).
