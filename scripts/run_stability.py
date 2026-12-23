"""Does SHAP instability reveal evasion beyond the model score? (XGBoost with TreeSHAP, MLP with DeepSHAP)

Reads the flows written by scripts/run_attack.py. Example:
  python scripts/run_stability.py --tag xgb_unsw --data data/processed/unsw_nb15/test.parquet \
      --adv artifacts/unsw40_attack/xgb_unsw/adv_eps1.0.parquet --out artifacts/stability/xgb_unsw

Groups, all from the test split:
  evaded  attacks the model caught (score at or above the threshold) that fall below it after the attack
  clean   the same flows before the attack
  benign  benign flows the model lets through
  missed  unmodified attacks the model lets through

Fixed before running. Primary: gain in cross-fitted AUC, evaded against benign, from adding SHAP
instability to the score and the score's own jitter. Secondary: AUC on pairs matched on the margin
(benign, missed), evaded against its clean version, and SHAP drift at an equal change of margin.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from evasight.eval.stability import (
    SCORE,
    SHAP,
    incremental,
    instability,
    jitter_columns,
    match,
    matched_auc,
    sampled_shapley,
    threshold_at_fpr,
)
from evasight.models.load import load_model


def main(tag, data, adv_path, out, sigma=0.05, copies=20, ratio=5, cap=5000, boot=1000, seed=0, fpr=None):
    feats, matrix, score, contribs = load_model(tag)
    te = pd.read_parquet(data)
    att = te[te["label"] == 1].reset_index(drop=True)
    adv = pd.read_parquet(adv_path)
    Xc, Xa, Xb = matrix(att), matrix(adv), matrix(te[te["label"] == 0])
    s0, s1, sb = score(Xc), score(Xa), score(Xb)
    if len(att) != len(adv) or not np.allclose(s0, adv["score_orig"], atol=1e-5) or not np.allclose(s1, adv["score_adv"], atol=1e-5):
        raise SystemExit("The attack file does not match this model and test split; rerun scripts/run_attack.py.")

    thr = 0.5
    if fpr is not None:  # operating point chosen on the validation split
        va = pd.read_parquet(Path(data).parent / "val.parquet")
        thr = threshold_at_fpr(score(matrix(va[va["label"] == 0])), fpr)
    det = s0 >= thr
    ev = np.flatnonzero(det & (s1 < thr))
    rng = np.random.default_rng(seed)
    if len(ev) > cap:
        ev = np.sort(rng.choice(ev, cap, replace=False))
    passed, missed = np.flatnonzero(sb < thr), np.flatnonzero(~det)
    margin = lambda X: contribs(X).sum(1)
    me, mb, mm = margin(Xa[ev]), margin(Xb[passed]), margin(Xc[missed])
    cal = 0.1 * np.std(np.r_[me, mb])
    eb, jb = match(me, mb, cal)
    em, jm = match(me, mm, cal)
    rb = rng.choice(len(passed), min(len(passed), ratio * len(ev)), replace=False)
    rm = rng.choice(len(missed), min(len(missed), ratio * len(ev)), replace=False)

    cols = jitter_columns(pd.DataFrame(Xb[passed], columns=feats))
    whole = (Xb[passed] == np.round(Xb[passed])).all(0)
    ins = lambda X: instability(X, contribs, cols, whole, sigma, copies, seed=seed)
    E, C = ins(Xa[ev]), ins(Xc[ev])
    B, R, M = ins(Xb[passed][jb]), ins(Xb[passed][rb]), ins(Xc[missed][jm])
    U = ins(Xc[missed][rm])
    names = SCORE + SHAP
    on = lambda P, i, N: {c: matched_auc(P[c].to_numpy()[i], N[c].to_numpy(), boot, seed) for c in names}

    # Drift against the clean version: SHAP values sum to the margin, so drift is at least |margin change|.
    ch = np.flatnonzero(det & (np.abs(Xa - Xc) > 1e-9 * (1 + np.abs(Xc))).any(1))
    if len(ch) > 4 * cap:  # thin out only the flows that stay detected
        keep, rest = ch[s1[ch] < thr], ch[s1[ch] >= thr]
        ch = np.sort(np.r_[keep, rng.choice(rest, 4 * cap, replace=False)])
    pa, pc = contribs(Xa[ch]), contribs(Xc[ch])
    dm, dr = np.abs(pa.sum(1) - pc.sum(1)), np.abs(pa - pc)[:, :-1].sum(1)
    evd = s1[ch] < thr
    ie, io = match(dm[evd], dm[~evd], 0.1 * dm.std())

    res = {
        "tag": tag, "attack_file": str(adv_path), "features": len(feats), "jittered_features": [c for c, k in zip(feats, cols) if k],
        "sigma": sigma, "copies": copies, "seed": seed,
        "threshold": thr, "test_fpr": float((sb >= thr).mean()), "test_recall": float(det.mean()),
        "counts": {"detected": int(det.sum()), "evaded": int((det & (s1 < thr)).sum()), "evaded_used": len(ev), "benign_passed": len(passed), "missed": len(missed)},
        "primary_evaded_vs_benign": incremental(E, R, boot, seed),
        "evaded_vs_missed": incremental(E, U, boot, seed),
        "matched_vs_benign": on(E, eb, B), "matched_vs_missed": on(E, em, M),
        "evaded_more_unstable_than_own_clean": {c: float((E[c] > C[c]).mean()) for c in names[1:]},
        "drift": {"changed_detected": len(ch), "evaded": int(evd.sum()),
                  "spearman_drift_margin_change": float(pd.Series(dr).corr(pd.Series(dm), method="spearman")),
                  "auc_unmatched": auc(dr[evd], dr[~evd]),
                  "matched_on_margin_change": matched_auc(dr[evd][ie], dr[~evd][io], boot, seed)},
    }
    if hasattr(contribs, "logit"):  # DeepSHAP is a shortcut: compare it with sampled Shapley values on a few flows
        q = Xa[ev[:20]], Xb[passed[rb[:20]]]
        q = np.concatenate(q)
        a, b = contribs(q)[:, :-1], sampled_shapley(q, contribs.reference, contribs.logit)
        res["deepshap_check"] = {
            "flows": len(q),
            "median_rank_correlation": float(np.median([pd.Series(np.abs(u)).corr(pd.Series(np.abs(v)), method="spearman") for u, v in zip(a, b)])),
            "median_relative_l1": float(np.median(np.abs(a - b).sum(1) / np.abs(b).sum(1)))}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pd.concat([E.assign(group="evaded"), C.assign(group="clean"), R.assign(group="benign"),
               B.assign(group="benign_matched"), U.assign(group="missed"), M.assign(group="missed_matched")]).to_parquet(out / "instability.parquet")
    (out / "summary.json").write_text(json.dumps(res, indent=1))
    report(res)
    return res


def report(r):
    c, g = r["counts"], r["primary_evaded_vs_benign"]
    print(f"\n===== {r['tag']}: threshold {r['threshold']:.4f}, benign FPR {r['test_fpr']:.2%}, recall {r['test_recall']:.2%}")
    print(f"detected {c['detected']}, evaded {c['evaded']} ({c['evaded'] / max(c['detected'], 1):.2%}), missed {c['missed']}")
    if "auc" in g:
        print("evaded vs benign, AUC:", {k: round(v, 4) for k, v in g["auc"].items()},
              "gain over score and jitter {:+.4f} [{:+.4f}, {:+.4f}]".format(g["gain_over_score_jitter"], *g["gain_over_score_jitter_ci"]))
    for k in ("matched_vs_benign", "matched_vs_missed"):
        print(k, {m: None if v["auc"] is None else round(v["auc"], 3) for m, v in r[k].items()}, "pairs", r[k]["margin"]["n_pairs"])
    d = r["drift"]
    print("drift: correlation with margin change", round(d["spearman_drift_margin_change"], 3), "| same margin change", d["matched_on_margin_change"])


def auc(a, b):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(np.r_[np.ones(len(a)), np.zeros(len(b))], np.r_[a, b])) if len(a) and len(b) else None


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--tag", required=True)
    p.add_argument("--data", required=True)
    p.add_argument("--adv", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sigma", type=float, default=0.05)
    p.add_argument("--copies", type=int, default=20)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--fpr", type=float, help="set the threshold at this false-positive rate on validation instead of 0.5")
    a = p.parse_args()
    main(a.tag, a.data, a.adv, a.out, a.sigma, a.copies, seed=a.seed, fpr=a.fpr)
