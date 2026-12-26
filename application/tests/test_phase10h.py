"""Phase 10H: the application has no logins, so it must serve this computer only."""

import logging
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from application.phase8_model import MODEL_ID, ROOT
from application.server import create_app

JOBS = "/api/local/jobs"
HEADERS = {"X-Evasight-Local": "1"}
BODY = {"model": MODEL_ID, "position": 10, "operation": "predict"}


@pytest.fixture(scope="module")
def app():
    return create_app()


def client(app, host="127.0.0.1"):
    return TestClient(app, base_url="http://127.0.0.1:8765", client=(host, 50000))


@pytest.mark.parametrize("host", ["127.0.0.1", "127.0.0.9", "::1"])
def test_this_computer_is_accepted(app, host):
    assert client(app, host).get("/api/health").status_code == 200


@pytest.mark.parametrize("host", ["192.168.1.5", "10.0.0.2", "169.254.3.4", "203.0.113.9", "::", "0.0.0.0",
                                  "fe80::1", "2001:db8::1", "localhost.example", ""])
def test_other_computers_are_refused_on_every_route(app, host):
    remote = client(app, host)
    paths = ["/", "/predict", "/assets/main.js", "/api/health", "/api/catalog", "/api/openapi.json",
             "/api/local/capabilities", "/api/local/originals", f"{JOBS}/{uuid4()}", f"{JOBS}/{uuid4()}/report"]
    for path in paths:
        response = remote.get(path)
        assert response.status_code == 403, path
        assert response.json() == {"detail": "Evasight accepts connections from this computer only"}
        assert response.headers["X-Frame-Options"] == "DENY"
    assert remote.post(JOBS, json=BODY, headers=HEADERS).status_code == 403
    assert remote.delete(f"{JOBS}/{uuid4()}", headers=HEADERS).status_code == 403


def test_every_changing_route_requires_the_local_header_and_same_origin(app):
    local = client(app)
    changing = [(method.upper(), path) for path, item in app.openapi()["paths"].items()
                for method in item if method not in {"get", "head", "options"}]
    assert sorted(changing) == [("DELETE", f"{JOBS}/{{job_id}}"), ("POST", JOBS)]
    for method, path in changing:
        url = path.replace("{job_id}", str(uuid4()))
        assert local.request(method, url, json=BODY).status_code == 403
        for origin in ("http://evil.example", "http://127.0.0.1:5173", "https://127.0.0.1:8765", "null"):
            assert local.request(method, url, json=BODY, headers={**HEADERS, "Origin": origin}).status_code == 403


def test_other_websites_cannot_read_responses(app):
    for origin in ("http://evil.example", "http://localhost:5173"):
        response = client(app).get("/api/catalog", headers={"Origin": origin})
        assert not [name for name in response.headers if name.startswith("access-control-")]
        assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    preflight = client(app).options(JOBS, headers={
        "Origin": "http://evil.example", "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "x-evasight-local"})
    assert not preflight.is_success


@pytest.mark.parametrize("host", ["evil.example", "192.168.1.5:8765", "127.0.0.1.evil.example"])
def test_rebound_host_names_are_refused(app, host):
    assert client(app).get("/api/health", headers={"Host": host}).status_code == 400


def test_refusals_do_not_log_request_details(app, caplog):
    with caplog.at_level(logging.DEBUG, logger="evasight"):
        client(app, "203.0.113.9").get("/api/health?private=value", headers={"Authorization": "Bearer private"})
    messages = [record.getMessage() for record in caplog.records if record.name.startswith("evasight")]
    assert messages == ["remote_client_refused"]


def test_sharing_stays_unavailable_and_the_launcher_uses_this_computer_only(app):
    response = client(app).get("/api/readiness/shared")
    assert response.status_code == 503 and response.json()["ready"] is False
    launcher = (ROOT / "start_evasight.ps1").read_text(encoding="utf-8-sig")
    assert launcher.count("--host") == 1 and "--host 127.0.0.1 " in launcher
