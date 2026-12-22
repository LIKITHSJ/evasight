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
