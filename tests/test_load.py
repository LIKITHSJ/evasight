from itertools import pairwise

import numpy as np
import pytest

from evasight.eval.stability import sampled_shapley
from evasight.models.load import deep_contribs


@pytest.fixture
def net():
    rng = np.random.default_rng(0)
    sizes = [5, 16, 8, 1]
    return [(rng.normal(size=(b, a)), rng.normal(size=b)) for a, b in pairwise(sizes)]


def logit(X, layers):
    for w, b in layers[:-1]:
        X = np.maximum(X @ w.T + b, 0)
    return (X @ layers[-1][0].T + layers[-1][1])[:, 0]


def test_deep_contribs_add_up_exactly(net):
    rng = np.random.default_rng(1)
    X, B = rng.normal(size=(30, 5)), rng.normal(size=(8, 5))
    np.testing.assert_allclose(deep_contribs(X, B, net).sum(1), logit(X, net), atol=1e-10)


def test_linear_network_gives_true_shapley_values():
    rng = np.random.default_rng(2)
    layers = [(rng.normal(size=(1, 5)), np.array([0.3]))]
    X, B = rng.normal(size=(10, 5)), rng.normal(size=(8, 5))
    want = (X - B.mean(0)) * layers[0][0]
    np.testing.assert_allclose(deep_contribs(X, B, layers)[:, :-1], want, atol=1e-12)
    np.testing.assert_allclose(sampled_shapley(X, B, lambda Z: logit(Z, layers), perms=1), want, atol=1e-12)


def test_matches_shap_deep_explainer(net):
    torch, shap = pytest.importorskip("torch"), pytest.importorskip("shap")
    mods = []
    for i, (w, b) in enumerate(net):
        lin = torch.nn.Linear(w.shape[1], w.shape[0]).double()
        lin.weight.data, lin.bias.data = torch.tensor(w), torch.tensor(b)
        mods += [lin] + ([torch.nn.ReLU()] if i < len(net) - 1 else [])
    rng = np.random.default_rng(3)
    X, B = rng.normal(size=(6, 5)), rng.normal(size=(8, 5))
    ref = shap.DeepExplainer(torch.nn.Sequential(*mods), torch.tensor(B)).shap_values(torch.tensor(X))
    np.testing.assert_allclose(deep_contribs(X, B, net)[:, :-1], np.asarray(ref).reshape(6, 5), atol=1e-6)