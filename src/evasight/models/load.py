"""Load a trained detector by tag: features, input matrix, calibrated score and SHAP values of the margin."""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from evasight.attacks.perturb import CANON

ART = Path("artifacts")
BACKGROUND = 64  # training rows used as the SHAP reference of the MLP


def load_model(tag: str, train: Path = Path("data/processed/unsw_nb15/train.parquet")):
    """Tags: an XGBoost artifact name such as xgb_unsw, or mlp_unsw_s<seed>.

    Returns (feats, matrix, score, contribs). contribs(X) has the bias in the last column and each
    row sums to the margin (log-odds before calibration).
    """
    return _mlp(tag, train) if tag.startswith("mlp_") else _xgb(tag)


def _xgb(tag: str):
    import xgboost as xgb

    bst = xgb.Booster()
    bst.load_model(ART / f"{tag}.json")
    c = joblib.load(ART / f"{tag}_cal.joblib")
    feats, bi = c["feats"], bst.attr("best_iteration")
    rng = (0, int(bi) + 1) if bi is not None else (0, 0)
    back = {v: k for k, v in CANON.items() if k in feats}

    def matrix(d):
        return d.rename(columns=back)[feats].to_numpy("float64")

    def dm(X):
        return xgb.DMatrix(X.astype("float32"), feature_names=bst.feature_names)

    def score(X):
        return c["iso"].predict(bst.predict(dm(X), iteration_range=rng))

    def contribs(X):
        return bst.predict(dm(X), pred_contribs=True, iteration_range=rng).astype("float64")

    return feats, matrix, score, contribs


def deep_contribs(Z: np.ndarray, B: np.ndarray, layers: list[tuple[np.ndarray, np.ndarray]]) -> np.ndarray:
    """DeepSHAP for a ReLU network: the DeepLIFT rescale rule averaged over the rows of B.

    layers: (weight, bias) per linear layer, the last one giving a single logit. No sampling is
    involved, and each row plus the mean logit of B (last column) sums to the logit of that row.
    """
    def forward(A):
        pre = []
        for i, (w, b) in enumerate(layers):
            A = A @ w.T + b
            if i < len(layers) - 1:
                pre.append(A)
                A = np.maximum(A, 0)
        return pre, A[:, 0]

    pz, _ = forward(Z)
    pb, fb = forward(B)
    phi = np.zeros_like(Z)
    for r in range(len(B)):
        m = layers[-1][0]
        for (w, _), a, b in zip(reversed(layers[:-1]), reversed(pz), reversed(pb)):
            d = a - b[r]
            small = np.abs(d) < 1e-9
            slope = np.where(small, a > 0, (np.maximum(a, 0) - np.maximum(b[r], 0)) / np.where(small, 1, d))
            m = (m * slope) @ w
        phi += m * (Z - B[r])
    return np.c_[phi / len(B), np.full(len(Z), fb.mean())]


def _mlp(tag: str, train: Path):
    import torch

    d = ART / "mlp_unsw" / tag.removeprefix("mlp_unsw_")
    ck = torch.load(d / "mlp_unsw.pt", map_location="cpu", weights_only=True)
    pre = joblib.load(d / "mlp_unsw_preprocessor.joblib")
    feats, num = list(pre["selected_features"]), list(ck["numeric_features"])
    sd = {k: v.numpy().astype("float64") for k, v in ck["state_dict"].items()}
    vocab = {c: {float(k): i for k, i in v.items()} for c, v in pre["categorical_vocabularies"].items()}
    emb = [sd[f"embeddings.{i}.weight"] for i in range(len(vocab))]
    ids = sorted({int(k.split(".")[1]) for k in sd if k.startswith("network.")})
    layers = [(sd[f"network.{i}.weight"], sd[f"network.{i}.bias"]) for i in ids]
    scaler, iso = pre["standard_scaler"], pre["isotonic_calibrator"]
    ni = [feats.index(c) for c in num]
    # network input column -> feature position (the columns of one embedding are added up)
    owner = np.concatenate([ni, *(np.full(e.shape[1], feats.index(c)) for c, e in zip(vocab, emb))]).astype(int)

    def matrix(df):
        return df[feats].to_numpy("float64")

    def encode(X):
        out = [(X[:, ni].astype("float32") - scaler.mean_) / scaler.scale_]
        for (c, v), e in zip(vocab.items(), emb):
            u, inv = np.unique(X[:, feats.index(c)], return_inverse=True)
            out.append(e[np.array([v.get(float(x), 0) for x in u])[inv]])
        return np.hstack(out)

    def logit(X):
        A = encode(X)
        for w, b in layers[:-1]:
            A = np.maximum(A @ w.T + b, 0)
        return (A @ layers[-1][0].T + layers[-1][1])[:, 0]

    def score(X):
        return iso.predict(1 / (1 + np.exp(-np.clip(logit(X), -700, 700))))

    tr = pd.read_parquet(train, columns=feats)
    ref = matrix(tr.iloc[np.random.default_rng(0).choice(len(tr), BACKGROUND, replace=False)])
    B = encode(ref)

    def contribs(X, chunk=4096):
        rows = []
        for i in range(0, len(X), chunk):
            p = deep_contribs(encode(X[i:i + chunk]), B, layers)
            f = np.zeros((len(p), len(feats) + 1))
            np.add.at(f.T, owner, p[:, :-1].T)
            f[:, -1] = p[:, -1]
            rows.append(f)
        return np.concatenate(rows) if rows else np.zeros((0, len(feats) + 1))

    contribs.logit, contribs.reference = logit, ref  # lets the values be checked against sampled Shapley values
    return feats, matrix, score, contribs
