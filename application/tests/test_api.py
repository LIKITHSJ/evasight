"""Test controlled serving, provenance and response contracts without local datasets."""

import hashlib
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from application.server import create_app

CATALOG = Path(__file__).resolve().parents[1] / "catalog.json"


@pytest.fixture
def fixture(tmp_path):
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    item = catalog["artifacts"]["observations"]
    observed = b"epsilon,group,maad,spearman\n1,crossing,0.02,NA\n0.1,unchanged,0,1\n"
    item["sha256"] = hashlib.sha256(observed).hexdigest()
    artifact = tmp_path / item["path"]
    artifact.parent.mkdir(parents=True)
    artifact.write_bytes(observed)
    registry = tmp_path / "application/catalog.json"
    registry.parent.mkdir()
    registry.write_text(json.dumps(catalog), encoding="utf-8")
    client = TestClient(create_app(tmp_path, tmp_path / "dist"))
    return client, artifact, observed


def test_catalog_status_and_missing_evidence(fixture):
    client, _, _ = fixture
    assert client.get("/api/health").json()["mode"] == "read-only"
    catalog = client.get("/api/catalog").json()
    assert len(catalog["datasets"]) == 3
    status = catalog["artifacts"]["observations"]
    assert status["state"] == "verified"
    assert "path" not in status
    assert catalog["artifacts"]["ledger"]["state"] == "missing"
    assert client.get("/api/results/ledger").json() == {"detail": "missing"}
    assert client.get("/").status_code == 503
    readiness = client.get("/api/readiness")
    assert readiness.status_code == 503
    assert readiness.json()["frontend"] is False
    assert readiness.json()["evidence"]["ledger"] == "missing"
    assert readiness.headers["cache-control"] == "no-store"


def test_filter_pagination_and_null(fixture):
    client, _, _ = fixture
    payload = client.get("/api/tables/observations?budget=1&limit=1").json()
    assert payload["total"] == 1
    assert payload["rows"] == [{"epsilon": 1, "group": "crossing", "maad": 0.02, "spearman": None}]
    assert client.get("/api/tables/observations?offset=1&limit=1").json()["rows"][0]["group"] == "unchanged"
    assert client.get("/api/tables/observations?limit=101").status_code == 422


def test_readiness_evaluates_capabilities_separately(fixture, monkeypatch, tmp_path):
    from types import SimpleNamespace

    from application.evidence import Registry
    from application.phase8_api import Execution

    client, _, _ = fixture
    dist = tmp_path / "dist"
    for name in ("index.html", "assets/main.js", "assets/main.css"):
        path = dist / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")
    monkeypatch.setattr(Registry, "status", lambda self, key: SimpleNamespace(state="verified"))
    monkeypatch.setattr(Execution, "model_state", lambda self: ("disabled", "fixture"))
    assert client.get("/api/readiness").status_code == 503
    assert client.get("/api/readiness/viewer").status_code == 200
    assert client.get("/api/readiness/inference").status_code == 503
    assert client.get("/api/readiness/shared").status_code == 503

    monkeypatch.setattr(Execution, "model_state", lambda self: ("qualified", "fixture"))
    assert client.get("/api/readiness/inference").status_code == 503
    (tmp_path / "application/phase8_qualification.json").write_text(
        '{"observations":[{"position":0,"label":0,"category":"BENIGN"}]}', encoding="utf-8",
    )
    client = TestClient(create_app(tmp_path, dist))
    checks = []

    def verify(key, root):
        assert root == tmp_path
        checks.append(key)

    monkeypatch.setattr("application.server.trusted", verify)
    assert client.get("/api/readiness/inference").status_code == 200
    assert checks == ["model", "scaler", "test"]
    assert client.get("/api/readiness").status_code == 200
    assert client.get("/api/readiness/shared").status_code == 503

    def corrupt(key, root):
        raise ValueError("digest mismatch")

    monkeypatch.setattr("application.server.trusted", corrupt)
    inference = client.get("/api/readiness/inference")
    assert inference.status_code == 503
    assert inference.json()["prediction"] == "integrity-failed"
    assert client.get("/api/readiness/viewer").status_code == 200


@pytest.mark.parametrize("observations", [
    "0",
    [{}],
    [{"position": 274132, "label": 0, "category": "BENIGN"}],
    [{"position": 0, "label": 2, "category": "BENIGN"}],
    [{"position": 0, "label": 0, "category": "  "}],
    [{"position": 0, "label": 0, "category": "BENIGN"}] * 2,
    [{"position": True, "label": 0, "category": "BENIGN"}],
    [{"position": 0, "label": True, "category": "BENIGN"}],
], ids=["not-list", "missing-fields", "position", "label", "category", "duplicate", "bool-position", "bool-label"])
def test_malformed_observation_registry_keeps_only_viewer_ready(fixture, monkeypatch, tmp_path, observations):
    from types import SimpleNamespace

    from application.evidence import Registry
    from application.phase8_api import Execution

    dist = tmp_path / "dist"
    for name in ("index.html", "assets/main.js", "assets/main.css"):
        path = dist / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")
    (tmp_path / "application/phase8_qualification.json").write_text(
        json.dumps({"observations": observations}), encoding="utf-8",
    )
    monkeypatch.setattr(Registry, "status", lambda self, key: SimpleNamespace(state="verified"))
    monkeypatch.setattr(Execution, "model_state", lambda self: ("qualified", "fixture"))
    monkeypatch.setattr("application.server.trusted", lambda key, root: None)
    client = TestClient(create_app(tmp_path, dist))
    inference = client.get("/api/readiness/inference")
    assert inference.status_code == 503
    assert inference.json()["prediction"] == "integrity-failed"
    assert client.get("/api/readiness").status_code == 503
    assert client.get("/api/readiness/viewer").status_code == 200


def test_integrity_failure_and_read_only(fixture):
    client, artifact, observed = fixture
    assert client.get("/api/tables/observations").status_code == 200
    assert client.post("/api/tables/observations", json={"maad": 1}).status_code == 405
    assert artifact.read_bytes() == observed
    artifact.write_bytes(observed.replace(b"0.02", b"0.99"))
    assert client.get("/api/tables/observations").status_code == 409
    assert client.get("/api/experiments/observations").json()["state"] == "integrity-failed"


def test_unknown_paths_hosts_and_exports(fixture):
    client, _, _ = fixture
    assert client.get("/api/experiments/unknown").status_code == 404
    assert client.get("/api/documents/%2e%2e%2fREADME.md").status_code == 404
    assert client.get("/api/health", headers={"Host": "external.example"}).status_code == 400
    response = client.get("/api/reports/datasets.csv")
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["x-frame-options"] == "DENY"
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert "attachment" in response.headers["content-disposition"]
    assert "split_sha256" in response.text
    assert client.get("/api/reports/unknown.csv").status_code == 422
