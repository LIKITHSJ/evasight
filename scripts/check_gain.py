"""Post hoc checks on the results of run_stability.py. Usage: python scripts/check_gain.py [--fpr 0.01] TAG [TAG ...]"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

from evasight.attacks.perturb import CANON
from evasight.eval.stability import (
    SCORE,
    instability,
    jitter_columns,
    match,
    matched_auc,
    threshold_at_fpr,
)
from evasight.models.load import load_model

P = Path("data/processed")
# features the attack does not touch; flows that agree on all of them count as one group
UNSW = ["proto", "service", "state", "spkts", "dpkts", "dbytes", "dmean", "dttl", "swin", "dwin", "trans_depth"]
CIC = ["protocol", "total_fwd_packets", "total_backward_packets", "total_length_of_bwd_packets", "bwd_packet_length_max",
       "init_win_bytes_forward", "bwd_init_win_bytes", "act_data_pkt_fwd"]


def files(tag):
    """Test split, attack output and group key for a model tag."""
    if tag.startswith("xgb_unsw"):
        return P / "unsw_nb15/test.parquet", f"artifacts/unsw40_attack/{tag}/adv_eps1.0.parquet", UNSW
    if tag.startswith("mlp_unsw"):
        return P / "unsw_nb15/test.parquet", f"artifacts/unsw_mlp_attack/{tag}/adv_eps1.0.parquet", UNSW
    if tag == "xgb_cic2018_improved":
        return P / "cic_ids2018_improved/test.parquet", "artifacts/cic2018_improved/adv_eps1.0.parquet", CIC
    return P / "cic_ids2017_improved/test.parquet", "artifacts/v5/adv_eps1.0.parquet", CIC


INST = ["shap_l1_rel", "shap_rank", "shap_top10"]


def compare(P, N, raw, key, title, boot=300):
    d = pd.concat([P, N], ignore_index=True)
    y = np.r_[np.ones(len(P), int), np.zeros(len(N), int)]
    g = pd.factorize(pd.util.hash_pandas_object(d[key], index=False))[0]
    if min(len(P), len(N)) < 50:
        return print(f"{title}: too few flows ({len(P)}, {len(N)})")
    sets = {"score+jitter": SCORE, "+instability": SCORE + INST, "+SHAP size": SCORE + ["size"], "+raw features": SCORE + raw}
    p = {}
    for k, c in sets.items():
        m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, max_leaf_nodes=8, min_samples_leaf=20, l2_regularization=1.0, random_state=0)
        p[k] = cross_val_predict(m, d[c], y, groups=g, cv=StratifiedGroupKFold(5, shuffle=True, random_state=0), method="predict_proba")[:, 1]
    rng, base = np.random.default_rng(0), p["score+jitter"]
    W = [np.bincount(rng.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g] for _ in range(boot)]
    print(f"\n{title}: {len(P)} vs {len(N)} flows, {len(set(g[y == 1]))} and {len(set(g[y == 0]))} distinct groups")
    for k, v in p.items():
        f, t, _ = roc_curve(y, v)
        s = f"  {k:14s} AUC {roc_auc_score(y, v):.4f}  TPR@1%FPR {np.interp(.01, f, t):.3f}"
        if k != "score+jitter":
            b = [roc_auc_score(y, v, sample_weight=w) - roc_auc_score(y, base, sample_weight=w) for w in W]
            s += "  gain {:+.4f} [{:+.4f}, {:+.4f}]".format(roc_auc_score(y, v) - roc_auc_score(y, base), *np.percentile(b, [2.5, 97.5]))
        print(s)


def main(tag, fpr=None):
    feats, matrix, score, contribs = load_model(tag)
    data, attack, key = files(tag)
    names = [CANON.get(c, c) for c in feats]
    key = [c for c in key if c in names]  # a constant column is not a model feature
    print(f"\n===== {tag}\ngroup key: {key}")
    te = pd.read_parquet(data)
    att, ben = te[te.label == 1].reset_index(drop=True), te[te.label == 0]
    adv = pd.read_parquet(attack)
    Xc, Xa, Xb = matrix(att), matrix(adv), matrix(ben)
    s0, s1, sb = score(Xc), score(Xa), score(Xb)
    thr = .5
    if fpr is not None:
        va = pd.read_parquet(data.parent / "val.parquet")
        thr = threshold_at_fpr(score(matrix(va[va.label == 0])), fpr)
    print(f"threshold {thr:.4f}, benign FPR {(sb >= thr).mean():.2%}")
    ev, mi, bp = np.flatnonzero((s0 >= thr) & (s1 < thr)), np.flatnonzero(s0 < thr), np.flatnonzero(sb < thr)
    ref = Xb[bp]
    cols, whole = jitter_columns(pd.DataFrame(ref, columns=feats)), (ref == np.round(ref)).all(0)
    rng = np.random.default_rng(0)
    bp = rng.choice(bp, min(len(bp), 5 * len(ev)), replace=False)
    mi = rng.choice(mi, min(len(mi), 5 * len(ev)), replace=False)

    def table(X, cat):
        d = instability(X, contribs, cols, whole)
        d["size"] = np.abs(contribs(X)[:, :-1]).sum(1)
        return pd.concat([d, pd.DataFrame(X, columns=names)], axis=1).assign(cat=np.asarray(cat, str))

    E, M, B = table(Xa[ev], att.attack_cat[ev]), table(Xc[mi], att.attack_cat[mi]), table(Xb[bp], ["benign"] * len(bp))
    print("class mix (%):")
    print(pd.DataFrame({"evaded": E.cat.value_counts(normalize=True), "missed": M.cat.value_counts(normalize=True)}).fillna(0).mul(100).round(1).to_string())
    compare(E, B, names, key, "evaded vs benign")
    compare(M, B, names, key, "missed (never attacked) vs benign")
    compare(E, M, names, key, "evaded vs missed")
    # Same class and same score: pairs matched on the margin inside each class.
    width, a, b = .1 * np.std(np.r_[E.margin, M.margin]), [], []
    for c in sorted(set(E.cat) & set(M.cat)):
        e, m = np.flatnonzero(E.cat == c), np.flatnonzero(M.cat == c)
        i, j = match(E.margin.to_numpy()[e], M.margin.to_numpy()[m], width)
        a, b = a + list(e[i]), b + list(m[j])
        if len(i):
            print(f"  {c}: {len(i)} pairs")
    print("evaded vs missed, same class and same score (0.5 = no difference):")
    for k in ["margin", "margin_sd", *INST]:
        r = matched_auc(E[k].to_numpy()[a], M[k].to_numpy()[b], 300)
        print(f"  {k:12s} {r}")
    print("  distinct groups:", E.iloc[a][key].drop_duplicates().shape[0], "and", M.iloc[b][key].drop_duplicates().shape[0])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fpr", type=float)
    p.add_argument("tags", nargs="+")
    a = p.parse_args()
    for t in a.tags:
        main(t, a.fpr)
