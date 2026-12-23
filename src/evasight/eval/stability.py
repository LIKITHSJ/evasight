"""Explanation instability of a tree detector, and whether it adds anything to the model score.

Everything here is reference-free: it uses only the flow the detector receives, never the clean
version of an attacked flow, which a defender does not have.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict

SCORE = ["margin", "margin_sd"]  # score and its own jitter: available without any explanation
SHAP = ["shap_l1", "shap_l1_rel", "shap_rank", "shap_top10"]


CODES = {"proto", "service", "state", "protocol"}  # categories stored as numbers


def jitter_columns(X: pd.DataFrame, min_unique: int = 17) -> np.ndarray:
    """Columns that get noise. Categories, flags and TTL-like columns with few values stay fixed."""
    return (X.nunique() >= min_unique).to_numpy() & ~np.isin(X.columns.astype(str), list(CODES))


def sampled_shapley(X: np.ndarray, B: np.ndarray, f, perms: int = 10, seed: int = 0) -> np.ndarray:
    """Shapley values of f with background B, estimated from random feature orders and their reverses."""
    rng, (n, d) = np.random.default_rng(seed), X.shape
    phi = np.zeros((n, d))
    for _ in range(perms):
        o = rng.permutation(d)
        for order in (o, o[::-1]):
            Z = np.repeat(B[None], n, 0)
            prev = f(Z.reshape(-1, d)).reshape(n, -1).mean(1)
            for j in order:
                Z[:, :, j] = X[:, j, None]
                cur = f(Z.reshape(-1, d)).reshape(n, -1).mean(1)
                phi[:, j] += cur - prev
                prev = cur
    return phi / (2 * perms)


def threshold_at_fpr(benign_scores: np.ndarray, fpr: float) -> float:
    """Lowest score threshold (alert if score >= threshold) that keeps the false-positive rate at or below fpr."""
    u, n = np.unique(benign_scores, return_counts=True)
    rate = n[::-1].cumsum()[::-1] / n.sum()  # share of benign flows at or above each value
    ok = np.flatnonzero(rate <= fpr)
    return float(u[ok[0]]) if len(ok) else float(np.nextafter(u[-1], np.inf))


def _ranks(phi: np.ndarray) -> np.ndarray:
    r = rankdata(np.abs(phi), axis=1)
    r -= r.mean(1, keepdims=True)
    return r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-12)


def _top(phi: np.ndarray, k: int) -> np.ndarray:
    m = np.zeros(phi.shape, bool)
    np.put_along_axis(m, np.argpartition(-np.abs(phi), k - 1, axis=1)[:, :k], True, axis=1)
    return m


def instability(X: np.ndarray, contribs, cols: np.ndarray, whole: np.ndarray, sigma: float = 0.05, copies: int = 20,
                k: int = 10, seed: int = 0) -> pd.DataFrame:
    """Spread of the SHAP vector over small multiplicative noise.

    contribs(X) returns SHAP values with the bias in the last column, so a row sums to the margin.
    Each copy uses its own generator, so two calls with the same rows in the same order (an attacked
    flow and its clean version) get identical noise. cols marks the columns that get noise, whole the
    ones that hold whole numbers and are rounded back.
    """
    X = np.asarray(X, "float64")
    k = min(k, X.shape[1])
    full = contribs(X)
    p0, m0 = full[:, :-1], full.sum(1)
    r0, t0, n0 = _ranks(p0), _top(p0, k), np.abs(p0).sum(1)
    l1, rk, tp, ms = np.zeros(len(X)), np.zeros(len(X)), np.zeros(len(X)), np.empty((copies, len(X)))
    for c in range(copies):
        e = np.random.default_rng([seed, c]).normal(0, sigma, (len(X), int(cols.sum())))
        Z = X.copy()
        Z[:, cols] *= 1 + e
        Z[:, whole] = np.round(Z[:, whole])
        f = contribs(Z)
        p = f[:, :-1]
        ms[c] = f.sum(1)
        l1 += np.abs(p - p0).sum(1)
        rk += 1 - (_ranks(p) * r0).sum(1)
        t = _top(p, k)
        tp += 1 - (t & t0).sum(1) / (t | t0).sum(1)
    return pd.DataFrame({"margin": m0, "margin_sd": ms.std(0), "shap_l1": l1 / copies,
                         "shap_l1_rel": l1 / copies / np.maximum(n0, 1e-12),
                         "shap_rank": rk / copies, "shap_top10": tp / copies})


def match(a: np.ndarray, b: np.ndarray, caliper: float) -> tuple[np.ndarray, np.ndarray]:
    """Greedy 1:1 nearest match on a scalar, without replacement. Returns index pairs (into a, b)."""
    order = np.argsort(b, kind="stable")
    bs, free = b[order], np.ones(len(b), bool)
    ia, ib = [], []
    for i in np.random.default_rng(0).permutation(len(a)):
        p = int(np.searchsorted(bs, a[i]))
        best, bj = caliper, -1
        j = p
        while j < len(bs) and bs[j] - a[i] <= best:
            if free[j]:
                best, bj = bs[j] - a[i], j
                break
            j += 1
        j = p - 1
        while j >= 0 and a[i] - bs[j] <= best:
            if free[j]:
                if bj < 0 or a[i] - bs[j] < best:
                    bj = j
                break
            j -= 1
        if bj >= 0:
            free[bj] = False
            ia.append(i)
            ib.append(order[bj])
    return np.array(ia, int), np.array(ib, int)


def _ci(v) -> list[float]:
    v = np.asarray(v, float)
    return [float(x) for x in np.nanpercentile(v, [2.5, 97.5])] if len(v) else [np.nan, np.nan]


def matched_auc(pos: np.ndarray, neg: np.ndarray, boot: int = 1000, seed: int = 0) -> dict:
    """AUC over matched pairs with a pair bootstrap. 0.5 means no signal once the score is held fixed."""
    n, rng = len(pos), np.random.default_rng(seed)
    if n < 10:
        return {"n_pairs": n, "auc": None, "ci": None}
    y = np.r_[np.ones(n), np.zeros(n)]
    f = lambda i: roc_auc_score(y, np.r_[pos[i], neg[i]])
    return {"n_pairs": n, "auc": float(f(np.arange(n))), "ci": _ci([f(rng.integers(0, n, n)) for _ in range(boot)])}


def incremental(pos: pd.DataFrame, neg: pd.DataFrame, boot: int = 1000, seed: int = 0) -> dict:
    """Cross-fitted AUC of the score, the score plus its jitter, and both plus SHAP instability."""
    d = pd.concat([pos, neg], ignore_index=True)
    y = np.r_[np.ones(len(pos), int), np.zeros(len(neg), int)]
    if min(len(pos), len(neg)) < 50:
        return {"n_pos": len(pos), "n_neg": len(neg), "note": "too few flows"}
    cv = StratifiedKFold(5, shuffle=True, random_state=seed)
    p = {}
    for name, cols in (("score", SCORE[:1]), ("score_jitter", SCORE), ("score_jitter_shap", SCORE + SHAP)):
        m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, max_leaf_nodes=8,
                                           min_samples_leaf=20, l2_regularization=1.0, random_state=seed)
        p[name] = cross_val_predict(m, d[cols], y, cv=cv, method="predict_proba")[:, 1]
    rng, a, b = np.random.default_rng(seed), [], []
    ip, ineg = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    for _ in range(boot):
        i = np.r_[rng.choice(ip, len(ip)), rng.choice(ineg, len(ineg))]
        s = [roc_auc_score(y[i], p[k][i]) for k in p]
        a.append(s[2] - s[0])
        b.append(s[2] - s[1])
    auc = {k: float(roc_auc_score(y, v)) for k, v in p.items()}
    return {"n_pos": len(pos), "n_neg": len(neg), "auc": auc,
            "gain_over_score": auc["score_jitter_shap"] - auc["score"], "gain_over_score_ci": _ci(a),
            "gain_over_score_jitter": auc["score_jitter_shap"] - auc["score_jitter"],
            "gain_over_score_jitter_ci": _ci(b)}
