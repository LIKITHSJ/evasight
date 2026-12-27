# Evasight

**Do explanations of a network intrusion detector stay stable under constrained flow-feature evasion?**

Evasight investigates whether SHAP and LIME explanations of flow-based intrusion detectors stay stable under aggregate flow-feature transformations motivated by packet padding and delay. Aggregate flow-feature consistency does not establish packet-level realism.

**Answer so far: largely negative.** Once the detector's score is known, explanation instability gave no clear extra sign of evasion in any of six UNSW-NB15 models. For XGBoost, a gain of up to about 0.05 in AUC cannot be ruled out. The study is retrospective, uses testbed traffic and does not replay packets. Read the draft paper: [PDF](paper/evasight_paper.pdf), [IEEE layout](paper/evasight_paper_ieee.pdf).

![Threat model](paper/figures/threat_model.png)

## What is in this repository

- **Constrained flow-feature transformations** for CICFlowMeter features (CIC-IDS2017, CSE-CIC-IDS2018) and Argus/Zeek features (UNSW-NB15). The historical padding- and delay-inspired transformations use budgets relative to each flow, flow-meter timeouts measured from the data (120 s and 5 s for CICFlowMeter, 60 s for Argus), validity rules that clean traffic satisfies, and feature controllability tables (`configs/`).
- **Leak-aware splits**: conflicting labels dropped, duplicate feature vectors removed, no feature vector in two partitions, per-class time blocks for the CIC datasets, and metadata such as the capture day kept out of the model.
- **Calibrated XGBoost baselines** and a gated attack runner.
- **Explanation instability study** with SHAP on eight detectors ([analysis](paper/06_instability.md), [results](results/instability)). LIME instability was not tested.
- **MLP detector** for CIC-IDS2017 with checked SHAP and LIME explanations.
- **Local application** for predictions and explanations on registered test records.
- **Draft paper**, with tables and main numbers checked against the saved results by `scripts/build_paper.py`.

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

As of 27 December 2026. Independent review by Likhith is still open for Phases 10E to 10J.

| Phase | What it covers | State |
|---|---|---|
| 1 to 9 | Data, models, attacks, pilot study, first application | Done, using past data only |
| 10A to 10C | SHAP and LIME checks for the CIC-IDS2017 MLP | Done |
| 10D | Validation on independent operational data | **Search finished, goal not met.** [No public data met the requirements](docs/PHASE10D_FINAL_DISPOSITION.md#closing-decision-27-december-2026) |
| [10E](docs/PHASE10E.md) | Three XGBoost models added to the application | Accepted by Sharath |
| [10F](docs/PHASE10F.md) | Rerun of the instability study on a second computer | Accepted by Sharath, with limits |
| [10G](docs/application_testing.md) | Regression and browser tests | Accepted by Sharath |
| [10H](docs/PHASE10H.md) | Security for local use | Accepted by Sharath, with limits |
| [10I](docs/PHASE10I.md) | Installation on Windows and Mac | Accepted by Sharath. Runs on Windows and on a real Mac (M2) |
| [10J](docs/PHASE10J.md) | Final paper and release | Prepared, waiting for both authors |

The full log is in [docs/STATUS.md](docs/STATUS.md).

## Local application

Each person runs Evasight on their own computer. It has no logins, so do not share a running copy over a network.

| Dataset | Model | Prediction | SHAP | LIME |
|---|---|---|---|---|
| CIC-IDS2017 | MLP | Yes | Yes | Yes |
| CIC-IDS2017 | XGBoost | Yes | Yes | No |
| CSE-CIC-IDS2018 | XGBoost | Yes | Yes | No |
| UNSW-NB15 | XGBoost | Yes, but it wrongly flags about 21% of benign test flows | Yes, with a caution | No |

You need Python 3.13 and, for a Git copy, Node.js and a folder with the data and model files, which are not in Git.
Use `python3.13` on a Mac and `py -3.13` on Windows:

```text
py -3.13 run_evasight.py install --data-from "FOLDER"
py -3.13 run_evasight.py start
```

Then open **http://127.0.0.1:8765**. A complete copy (zip) already has the data, so `install` alone is enough.
See [START_HERE.md](START_HERE.md) for the short version, the [installation guide](docs/INSTALL.md) and the
[user guide](docs/application_user_guide.md).

The results show that the models reproduce their original behaviour on registered test records. They do not show
how the models would perform on new or live traffic.
