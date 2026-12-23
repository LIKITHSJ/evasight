"""Post hoc checks on the gain found by run_stability.py (UNSW-NB15). Usage: python scripts/check_gain.py TAG [TAG ...]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

sys.path.insert(0, str(Path(__file__).parent))
from run_stability import load_model

from evasight.eval.stability import SCORE, instability, jitter_columns, match, matched_auc

D = Path("data/processed/unsw_nb15/test.parquet")
KEY = ["proto", "service", "state", "spkts", "dpkts", "dbytes", "dmean", "dttl", "swin", "dwin", "trans_depth"]  # untouched by the attack
INST = ["shap_l1_rel", "shap_rank", "shap_top10"]


def compare(P, N, raw, title, boot=300):
    d = pd.concat([P, N], ignore_index=True)
    y = np.r_[np.ones(len(P), int), np.zeros(len(N), int)]
    g = pd.factorize(pd.util.hash_pandas_object(d[[c for c in KEY if c in d]], index=False))[0]
    if min(len(P), len(N)) < 100:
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


def main(tag):
    feats, matrix, score, contribs = load_model(tag)
    te = pd.read_parquet(D)
    att, ben = te[te.label == 1].reset_index(drop=True), te[te.label == 0]
    adv = pd.read_parquet(f"artifacts/unsw40_attack/{tag}/adv_eps1.0.parquet")
    Xc, Xa, Xb = matrix(att), matrix(adv), matrix(ben)
    s0, s1, sb = score(Xc), score(Xa), score(Xb)
    ev, mi, bp = np.flatnonzero((s0 >= .5) & (s1 < .5)), np.flatnonzero(s0 < .5), np.flatnonzero(sb < .5)
    ref = Xb[bp]
    cols, whole = jitter_columns(pd.DataFrame(ref)), (ref == np.round(ref)).all(0)
    bp = np.random.default_rng(0).choice(bp, min(len(bp), 5 * len(ev)), replace=False)

    def table(X, cat):
        d = instability(X, contribs, cols, whole)
        d["size"] = np.abs(contribs(X)[:, :-1]).sum(1)
        return pd.concat([d, pd.DataFrame(X, columns=feats)], axis=1).assign(cat=np.asarray(cat, str))

    E, M, B = table(Xa[ev], att.attack_cat[ev]), table(Xc[mi], att.attack_cat[mi]), table(Xb[bp], ["benign"] * len(bp))
    print(f"\n===== {tag}\nclass mix (%):")
    print(pd.DataFrame({"evaded": E.cat.value_counts(normalize=True), "missed": M.cat.value_counts(normalize=True)}).fillna(0).mul(100).round(1).to_string())
    compare(E, B, feats, "evaded vs benign")
    compare(M, B, feats, "missed (never attacked) vs benign")
    compare(E, M, feats, "evaded vs missed")
    c = min(set(E.cat) & set(M.cat), key=lambda k: -min((E.cat == k).sum(), (M.cat == k).sum()))
    e, m = E[E.cat == c].reset_index(drop=True), M[M.cat == c].reset_index(drop=True)
    compare(e, m, feats, f"evaded vs missed, {c} only")
    i, j = match(e.margin.to_numpy(), m.margin.to_numpy(), .1 * np.std(np.r_[e.margin, m.margin]))
    for k in INST:
        r = matched_auc(e[k].to_numpy()[i], m[k].to_numpy()[j], 300)
        print(f"  same score, {c} only, {k}: {r}")


for t in sys.argv[1:]:
    main(t)
