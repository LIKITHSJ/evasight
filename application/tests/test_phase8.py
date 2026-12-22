import json
import os
import threading
import time

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application.phase8_api import Execution
from application.phase8_guard import Cancelled, run_worker
from application.phase8_model import MODEL_ID, ROOT

URL = "/api/local/jobs"
HEADERS = {"X-Evasight-Local": "1"}
REQUEST = {"model": MODEL_ID, "position": 10, "operation": "predict"}


@pytest.fixture
def service(monkeypatch, tmp_path):
    entered = threading.Event()

    def worker(payload, *, cancel):
        entered.set()
        if payload["operation"] == "shap":
            raise TimeoutError
        if payload["operation"] == "lime":
            return {"explanation": {"state": "experimental", "quality_pass": False}}
        if cancel.wait(1):
            raise Cancelled
        return {"raw": 0.1, "calibrated": 0.15}

    execution = Execution(tmp_path, worker)
    execution.release = {"observations": [{"position": 10, "label": 0, "category": "BENIGN"}]}
    monkeypatch.setattr(execution, "model_state", lambda op="predict": ("qualified", "fixture"))
    app = FastAPI()
    app.include_router(execution.router())
    with TestClient(app) as client:
        yield client, entered
    execution.close()


def wait(client, url):
    for _ in range(100):
        response = client.get(url).json()
        if response["status"] not in {"running", "cancelling"}:
            return response
        time.sleep(0.02)
    pytest.fail("Worker did not finish")


def test_input_bounds_and_cross_origin(service):
    c, _ = service
    assert c.post(URL, json=REQUEST).status_code == 403
    assert c.post(URL, json=REQUEST, headers={**HEADERS, "Origin": "http://elsewhere"}).status_code == 403
    assert c.post(URL, json={**REQUEST, "features": [0]}, headers=HEADERS).status_code == 422
    assert c.post(URL, json={**REQUEST, "position": 11}, headers=HEADERS).status_code == 404
    assert c.post(URL, json={**REQUEST, "model": "../evil"}, headers=HEADERS).status_code == 422
    assert c.post(URL, json={**REQUEST, "padding": "x" * 1024}, headers=HEADERS).status_code == 413
    assert c.get("/api/local/originals?limit=17").status_code == 422


def test_cancellation_and_single_worker(service):
    c, entered = service
    response = c.post(URL, json=REQUEST, headers=HEADERS)
    assert response.status_code == 202 and entered.wait(1)
    assert c.post(URL, json=REQUEST, headers=HEADERS).status_code == 429
    url = f"{URL}/{response.json()['id']}"
    c.delete(url, headers=HEADERS).raise_for_status()
    assert wait(c, url)["status"] == "cancelled"
    assert c.get(f"{url}/report").status_code == 409


def test_timeout_and_failed_quality_export(service):
    c, _ = service
    for operation, status in (("shap", "timed-out"), ("lime", "complete")):
        response = c.post(URL, json={**REQUEST, "operation": operation}, headers=HEADERS)
        response.raise_for_status()
        url = f"{URL}/{response.json()['id']}"
        assert wait(c, url)["status"] == status
        if status == "complete":
            assert not c.get(f"{url}/report").json()["result"]["explanation"]["quality_pass"]


def test_release_parity_and_quality_states():
    report = json.loads((ROOT / "application/phase8_qualification.json").read_text())
    assert len(report["observations"]) == 32
    for metric in ("raw", "calibrated"):
        assert report["parity"][metric]["maximum_delta"] <= report["tolerance"]
        assert report["parity"][metric]["threshold_agreement"] == 32
    for method in ("shap", "lime"):
        assert report["methods"][method]["state"] == "experimental"
        assert report["methods"][method]["qualification"]["passes"] < 12


@pytest.mark.skipif(os.name != "nt", reason="Windows guard required")
def test_real_worker_deadline_and_precancel():
    with pytest.raises(TimeoutError):
        run_worker({"operation": "predict", "position": 10}, seconds=0.001)
    cancelled = threading.Event()
    cancelled.set()
    with pytest.raises(Cancelled):
        run_worker({"operation": "predict", "position": 10}, cancel=cancelled)
