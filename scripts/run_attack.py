"""Grid evasion attack against the calibrated XGBoost baseline on the CIC-IDS2017 Improved test split.

Usage: python -u scripts/run_attack.py --execution-mode historical --eps 0.1 0.25 0.5 1.0
Writes artifacts/v2/adv_eps<eps>.parquet and artifacts/v2/attack_summary.csv.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb

from evasight.attacks.perturb import CANON, canon
from evasight.attacks.search import PrimaryExecutionNotApprovedError, grid_attack
from evasight.data.split import NON_FEATURE

ART = Path("artifacts")
TEST = Path("data/processed/cic_ids2017_improved/test.parquet")


def load_scorer(model=ART / "xgb_improved.json", cal=ART / "xgb_improved_cal.joblib"):
    bst = xgb.Booster()
    bst.load_model(model)
    c = joblib.load(cal)
    iso, feats = c["iso"], c["feats"]
    bi = bst.attr("best_iteration")
    rng = (0, int(bi) + 1) if bi is not None else (0, 0)  # use the early-stopped trees only
    back = {v: k for k, v in CANON.items() if k in feats}  # canonical names -> model names

    def score(df: pd.DataFrame) -> np.ndarray:
        X = df.rename(columns=back)[feats].astype("float32")
        return iso.predict(bst.predict(xgb.DMatrix(X), iteration_range=rng))

    return score


def summarise(cat: pd.Series, s0: np.ndarray, s: np.ndarray, eps: float) -> pd.DataFrame:
    det = s0 >= 0.5  # only flows the model caught can be evaded
    g = pd.DataFrame({"cat": cat, "detected": det, "evaded": det & (s < 0.5)})
    t = g.groupby("cat").agg(n=("detected", "size"), detected=("detected", "sum"), evaded=("evaded", "sum"))
    t.loc["ALL"] = t.sum()
    t["evasion_%"] = (100 * t.evaded / t.detected.where(t.detected > 0)).round(2)
    return t.assign(eps=eps).reset_index()


def main(
    eps_list,
    out=ART / "v2",
    test=TEST,
    tag="xgb_improved",
    execution_mode="blocked",
):
    if execution_mode not in {"blocked", "historical", "conservative_sensitivity"}:
        raise ValueError(
            "execution_mode must be blocked, historical, or conservative_sensitivity"
        )

    if execution_mode == "blocked":
        raise PrimaryExecutionNotApprovedError(
            "Attack execution is blocked by default. "
            "Explicitly select historical or conservative_sensitivity mode."
        )

    is_unsw = tag.startswith(("xgb_unsw", "mlp_unsw"))
    if execution_mode == "conservative_sensitivity" and is_unsw:
        raise ValueError(
            "conservative_sensitivity mode does not support the custom UNSW perturbation."
        )

    eps_values = [float(value) for value in eps_list]
    if not eps_values or not np.isfinite(eps_values).all():
        raise ValueError("eps_list must contain finite values and cannot be empty")
    if any(value < 0.0 for value in eps_values):
        raise ValueError("eps_list cannot contain negative values")

    eps_list = eps_values
    out.mkdir(parents=True, exist_ok=True)
    a = pd.read_parquet(test)
    a = a[a["label"] == 1].reset_index(drop=True)
    cat = a["attack_cat"].astype(str)
    flows = canon(a.drop(columns=[c for c in NON_FEATURE if c in a])).astype("float64")
    if tag.startswith("mlp_"):
        from evasight.models.load import load_model
        _, matrix, predict, _ = load_model(tag, Path(test).parent / "train.parquet")
        def score(d):
            return predict(matrix(d))
    else:
        score = load_scorer(ART / f"{tag}.json", ART / f"{tag}_cal.joblib")
    kw = {}
    if is_unsw:  # Argus features use their own perturbation and rules.
        import json

        from evasight.attacks.unsw import perturb_unsw, rules_unsw
        codes = json.loads((Path(test).parent / "category_codes.json").read_text())
        tcp = (flows["proto"] == codes["proto"]["tcp"]).to_numpy()
        kw = {"step": lambda f, a, b, e: perturb_unsw(f, a, b, e, tcp), "rules_fn": rules_unsw}
    s0 = score(flows)
    print("check vs train log, recall@0.5 on clean attacks:")
    print(pd.Series(s0 >= 0.5).groupby(cat).mean().round(4).sort_values().to_string(), "\n")
    res = []
    best_s, best_adv = s0.copy(), flows.copy()
    for eps in sorted(eps_list):  # budget eps includes every smaller budget, so evasion never drops
        adv, s, _ = grid_attack(
            flows,
            score,
            eps,
            execution_mode=execution_mode,
            **kw,
        )
        better = s < best_s
        best_s = np.where(better, s, best_s)
        best_adv.loc[better] = adv.loc[better]
        best_adv.assign(attack_cat=cat, score_orig=s0, score_adv=best_s).to_parquet(out / f"adv_eps{eps}.parquet")
        res.append(summarise(cat, s0, best_s, eps))
        print(f"eps={eps}: evasion {res[-1].iloc[-1]['evasion_%']}% of detected attacks")
    pd.concat(res).to_csv(out / "attack_summary.csv", index=False)
    print(pd.concat(res).pivot(index="cat", columns="eps", values="evasion_%").to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--eps", type=float, nargs="+", default=[0.1, 0.25, 0.5, 1.0])
    p.add_argument("--out", default="artifacts/v3")
    p.add_argument("--data", default=str(TEST))
    p.add_argument("--tag", default="xgb_improved")
    p.add_argument(
        "--execution-mode",
        choices=["blocked", "historical", "conservative_sensitivity"],
        required=True,
        help="Explicitly designate the attack execution mode.",
    )
    a = p.parse_args()
    main(
        a.eps,
        Path(a.out),
        Path(a.data),
        a.tag,
        execution_mode=a.execution_mode,
    )
