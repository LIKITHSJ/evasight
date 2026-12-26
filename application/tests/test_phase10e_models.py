"""Phase 10E: three study models with predictions and SHAP, bound to their files, evidence and originals."""

import copy
import hashlib
import json
import math
import os
import shutil
import time

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from application import phase10e_models
from application.phase8_api import Execution
from application.phase8_guard import run_worker
from application.phase8_model import MODEL_ID, PARITY_ATOL, ROOT
from application.phase10e_models import (
    EVIDENCE,
    SHAP_EVIDENCE,
    Detector,
    explain,
    load_release,
    model_state,
    read_row,
    shap_state,
    verified_bytes,
    verify_evidence,
)
from application.server import create_app
from scripts.qualify_phase10e_shap import contributions, independent

URL = "/api/local/jobs"
HEADERS = {"X-Evasight-Local": "1"}
RELEASE = load_release(ROOT)
MODELS = {item["id"]: item for item in RELEASE["models"]}
windows = pytest.mark.skipif(os.name != "nt", reason="Windows guard required")
each_model = pytest.mark.parametrize("model_id", MODELS)


@pytest.fixture(autouse=True)
def local_source(monkeypatch):
    monkeypatch.setenv("PYTHONPATH", str(ROOT / "src"))


def test_release_holds_only_the_three_approved_models():
    assert {key: (item["dataset"], item["tag"]) for key, item in MODELS.items()} == {
        "cic2017-xgb-study": ("cic2017", "xgb_improved"),
        "cic2018-xgb-study": ("cic2018", "xgb_cic2018_improved"),
        "unsw-xgb-study": ("unsw", "xgb_unsw"),
    }
    verify_evidence(ROOT, RELEASE)
    for item in MODELS.values():
        labels = [row["label"] for row in item["observations"]]
        assert (labels.count(0), labels.count(1)) == (16, 16)
        assert len({row["position"] for row in item["observations"]}) == 32
    assert "1 in 5" in MODELS["unsw-xgb-study"]["warning"]


@windows
@each_model
def test_real_prediction_and_shap_with_lime_locked(model_id):
    item = MODELS[model_id]
    expected = item["observations"][-1]
    body = {"model": model_id, "position": expected["position"], "operation": "predict"}
    with TestClient(create_app()) as client:
        capability = next(row for row in client.get("/api/local/capabilities").json()["models"] if row["id"] == model_id)
        assert capability["methods"] == {"predict": "qualified", "shap": "qualified", "lime": "disabled"}
        listed = client.get(f"/api/local/originals?model={model_id}&q={expected['position']}").json()["rows"]
        assert {key: expected[key] for key in ("position", "label", "category")} in listed
        refused = client.post(URL, json={**body, "operation": "lime"}, headers=HEADERS)
        assert refused.status_code == 409 and "not qualified for this model" in refused.json()["detail"]
        results = {}
        for operation in ("predict", "shap"):
            job = client.post(URL, json={**body, "operation": operation}, headers=HEADERS).json()
            deadline = time.monotonic() + 40
            while job["status"] == "running" and time.monotonic() < deadline:
                time.sleep(0.05)
                job = client.get(f"{URL}/{job['id']}").json()
            assert job["status"] == "complete", job
            results[operation] = job["result"]
    result = results["shap"]
    assert "explanation" not in results["predict"]
    assert result["raw"] == results["predict"]["raw"]
    explanation = result["explanation"]
    assert (explanation["algorithm"], explanation["output"], explanation["quality_pass"]) == ("tree", "log_odds", True)
    assert ("1 in 11" in (explanation["caution"] or "")) == (model_id == "unsw-xgb-study")
    assert len(explanation["weights"]) == len(explanation["features"]) == len(explanation["values"])
    total = explanation["base_value"] + sum(explanation["weights"])
    assert 1 / (1 + math.exp(-total)) == pytest.approx(result["raw"], abs=1e-4)
    assert result["wall_seconds"] < 30
    assert result["calibrated"] == pytest.approx(expected["calibrated"], abs=PARITY_ATOL)
    assert (result["model"], result["warning"]) == (model_id, item["warning"])
    assert result["provenance"]["model"] == item["files"]["model"][1]
    assert result["peak_working_set_bytes"] < 2 * 1024**3


@windows
def test_worker_refuses_lime_for_a_study_model():
    position = MODELS["unsw-xgb-study"]["observations"][0]["position"]
    with pytest.raises(RuntimeError, match="Worker failed"):
        run_worker({"model": "unsw-xgb-study", "operation": "lime", "position": position})


@pytest.mark.parametrize("model_id", ["cic2017-xgb", "cic2018-xgb", "unsw-xgb", "unsw-mlp", "cic2018-mlp"])
def test_other_models_stay_locked(model_id):
    with TestClient(create_app()) as client:
        listed = {row["id"]: row for row in client.get("/api/local/capabilities").json()["models"]}
        assert listed[model_id]["state"] != "qualified" and set(listed[model_id]["methods"].values()) == {"disabled"}
        body = {"model": model_id, "position": 10, "operation": "predict"}
        assert client.post(URL, json=body, headers=HEADERS).status_code == 422


def test_each_model_file_is_listed_once():
    with TestClient(create_app()) as client:
        digests = [row["sha256"] for row in client.get("/api/catalog").json()["models"]]
        listed = [row["id"] for row in client.get("/api/local/capabilities").json()["models"]]
    assert len(digests) == len(set(digests)) == 6
    assert len(listed) == len(set(listed)) == 9


def test_originals_of_one_model_are_not_accepted_for_another():
    own = {row["position"] for row in MODELS["unsw-xgb-study"]["observations"]}
    other = next(row["position"] for row in MODELS["cic2018-xgb-study"]["observations"] if row["position"] not in own)
    with TestClient(create_app()) as client:
        body = {"model": "unsw-xgb-study", "position": other, "operation": "predict"}
        assert client.post(URL, json=body, headers=HEADERS).status_code == 404


@each_model
def test_registered_scores_replay_by_feature_name(model_id):
    item = MODELS[model_id]
    detector = Detector(*(verified_bytes(ROOT / path, digest) for path, digest in
                          (item["files"]["model"], item["files"]["calibrator"])))
    row = item["observations"][0]
    frame = read_row(ROOT / item["files"]["test"][0], row["position"], detector.features)
    raw, calibrated = detector.scores(frame)
    assert calibrated[0] == pytest.approx(row["calibrated"], abs=PARITY_ATOL)
    assert detector.scores(frame[detector.features[::-1]])[0][0] == raw[0]
    with pytest.raises(KeyError):
        detector.scores(frame.drop(columns=detector.features[0]))



@each_model
def test_every_registered_original_uses_the_qualified_shap_calculation(model_id):
    item = MODELS[model_id]
    content = [verified_bytes(ROOT / path, digest) for path, digest in
               (item["files"]["model"], item["files"]["calibrator"])]
    detector = Detector(*content)
    positions = [row["position"] for row in item["observations"]]
    frame = pd.read_parquet(ROOT / item["files"]["test"][0], columns=detector.features).iloc[positions]
    values, qualified, _ = contributions(detector, frame)
    reference = independent(json.loads(content[0]), values, detector.trees)
    raw = detector.scores(frame)[0]
    for row in range(len(frame)):
        result = explain(detector, frame.iloc[[row]], float(raw[row]), "digest", None)
        json.dumps(result, allow_nan=False)
        assert result["quality_pass"] is True
        shown = [*result["weights"], result["base_value"]]
        np.testing.assert_allclose(shown, qualified[row], rtol=0, atol=PARITY_ATOL)
        np.testing.assert_allclose(shown, reference[row], rtol=0, atol=1e-4)


def test_shap_locks_alone_when_its_evidence_is_altered_or_missing(monkeypatch):
    item = MODELS["unsw-xgb-study"]
    altered = {**RELEASE, "shap": {**RELEASE["shap"], "evidence_sha256": "0" * 64}}
    if os.name == "nt":
        assert shap_state(ROOT, RELEASE, item)[0] == "qualified"
        assert shap_state(ROOT, altered, item)[0] == "disabled"
        assert shap_state(ROOT, {key: RELEASE[key] for key in RELEASE if key != "shap"}, item)[0] == "disabled"
        assert model_state(ROOT, altered, item)[0] == "qualified"
        monkeypatch.setattr(phase10e_models, "SHAP_EVIDENCE", "docs/audit/absent.json")
        assert shap_state(ROOT, RELEASE, item)[0] == "missing evidence"


@pytest.mark.parametrize("change", ["passed", "gate"])
def test_a_failed_shap_gate_is_never_released(tmp_path, change):
    report = json.loads((ROOT / SHAP_EVIDENCE).read_bytes())
    result = report["results"]["unsw-xgb-study"]
    if change == "passed":
        result["passed"] = False
    else:
        result["gates"]["fidelity"] = False
    content = json.dumps(report).encode()
    (tmp_path / "docs/audit").mkdir(parents=True)
    (tmp_path / SHAP_EVIDENCE).write_bytes(content)
    release = {"shap": {"evidence_sha256": hashlib.sha256(content).hexdigest()}}
    phase10e_models.verify_shap(tmp_path, release, "cic2017-xgb-study")
    with pytest.raises(ValueError, match="does not qualify"):
        phase10e_models.verify_shap(tmp_path, release, "unsw-xgb-study")


def test_altered_model_and_position_outside_the_split_are_refused(tmp_path):
    path, digest = MODELS["unsw-xgb-study"]["files"]["model"]
    content = bytearray((ROOT / path).read_bytes())
    content[len(content) // 2] ^= 1
    (tmp_path / "model.json").write_bytes(content)
    with pytest.raises(ValueError, match="mismatch"):
        verified_bytes(tmp_path / "model.json", digest)
    with pytest.raises(ValueError, match="outside partition"):
        read_row(ROOT / MODELS["unsw-xgb-study"]["files"]["test"][0], 52640, ["label"])


@pytest.mark.parametrize("change", ["model", "test", "digest"])
def test_a_release_that_disagrees_with_the_evidence_is_refused(change):
    release = copy.deepcopy(RELEASE)
    if change == "digest":
        release["evidence_sha256"] = "0" * 64
    else:
        release["models"][0]["files"][change][1] = "0" * 64
    with pytest.raises(ValueError, match="Phase 10E evidence"):
        verify_evidence(ROOT, release)


def test_unsafe_states_lock_the_model(monkeypatch, tmp_path):
    item = MODELS["unsw-xgb-study"]
    assert model_state(tmp_path, RELEASE, item)[0] == "missing evidence"
    changed = {**RELEASE, "packages": {**RELEASE["packages"], "xgboost": "0"}}
    if os.name == "nt":
        assert model_state(ROOT, changed, item)[0] == "incompatible"
        assert model_state(ROOT, {**RELEASE, "evidence_sha256": "0"}, item)[0] == "disabled"
        monkeypatch.setattr(phase10e_models, "EVIDENCE", "docs/audit/absent.json")
        assert model_state(ROOT, RELEASE, item)[0] == "missing evidence"


def test_missing_release_record_keeps_the_service_running(tmp_path):
    (tmp_path / "docs/audit").mkdir(parents=True)
    shutil.copy(ROOT / EVIDENCE, tmp_path / EVIDENCE)
    execution = Execution(tmp_path)
    try:
        assert execution.state_of("unsw-xgb-study")[0] == "missing evidence"
        assert not any(row.id in MODELS for row in execution.capabilities().models)
        assert execution.state_of(MODEL_ID)[0] == "missing evidence"
    finally:
        execution.close()
