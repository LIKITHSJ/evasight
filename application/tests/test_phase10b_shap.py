import shutil

import numpy as np
import pytest
import torch

from application.phase8_model import ROOT
from application.phase8_worker import qualification_summary
from application.phase10b_release import qualified_shap
from application.phase10b_shap import permutation, probability_wrapper, verify_wrapper


def test_permutation_shap_additive_fixture():
    reference = np.array([[0.0, 2.0], [2.0, 0.0]], dtype=np.float32)
    observation = np.array([4.0, 3.0], dtype=np.float32)

    def predict(data):
        return 0.1 + 0.1 * data[:, 0] + 0.05 * data[:, 1]

    weights, base = permutation(predict, reference, observation, 42, 4)
    assert weights.shape == (2,)
    np.testing.assert_allclose(weights, [0.3, 0.1], atol=1e-7)
    assert base == pytest.approx(0.25)
    assert base + weights.sum() == pytest.approx(float(predict(observation[None, :])[0]))
    replay, _ = permutation(predict, reference, observation, 42, 4)
    np.testing.assert_array_equal(weights, replay)


def test_permutation_shap_two_feature_interaction():
    reference = np.zeros((1, 2), dtype=np.float32)
    observation = np.ones(2, dtype=np.float32)
    weights, base = permutation(lambda x: x[:, 0] * x[:, 1], reference, observation, 43, 4)
    assert base == 0
    np.testing.assert_allclose(weights, [0.5, 0.5], atol=1e-7)


def test_probability_wrapper_matches_raw_and_has_column_output():
    class Bundle:
        model = torch.nn.Sequential(torch.nn.Linear(2, 1), torch.nn.Dropout(0.5)).eval()

        def predict(self, x):
            with torch.no_grad():
                return torch.sigmoid(self.model(torch.from_numpy(x))).numpy().ravel()

    bundle = Bundle()
    samples = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.float32)
    assert verify_wrapper(bundle, samples) == 0
    assert probability_wrapper(bundle.model)(torch.from_numpy(samples)).shape == (2, 1)


def test_permutation_gate_rejects_different_algorithm_or_budget():
    cases = [
        [{"observation": pos, "seed": seed, "algorithm": "permutation", "setting": 16,
          "weights": [0.1, 0.2], "residual": 0.0, "base_value": 0.1,
          "explained_probability": 0.4, "quality_pass": True, "compute_seconds": 0.0}
         for seed in (42, 43, 42)]
        for pos in range(6)
    ]

    def state():
        return qualification_summary(cases, "shap", list(range(6)), 2, 16, algorithm="permutation")[1]

    assert state() == "qualified"
    cases[-1][-1]["algorithm"] = "gradient"
    assert state() == "disabled"
    cases[-1][-1].update(algorithm="permutation", setting=4)
    assert state() == "disabled"


def test_qualification_release_refuses_modified_evidence(tmp_path):
    for name in ("application/phase10b_shap.py", "docs/audit/phase10b_freeze.json",
                 "docs/audit/phase10b_qualification.json"):
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    assert qualified_shap(tmp_path)["algorithm"] == "permutation"
    evidence = tmp_path / "docs/audit/phase10b_qualification.json"
    with evidence.open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="digest mismatch"):
        qualified_shap(tmp_path)
