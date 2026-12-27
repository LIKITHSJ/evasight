"""Phase 10G regression: real inference, unavailable capabilities, damaged evidence, limits and recovery."""

import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from application import phase8_api, phase8_guard, phase8_model
from application.evidence import MAX_BYTES, Registry
from application.phase8_api import Execution
from application.phase8_guard import Cancelled, run_worker
from application.phase8_model import INPUTS, MODEL_ID, ROOT, Bundle, rows, trusted
from application.server import DOCS, create_app

URL = "/api/local/jobs"
HEADERS = {"X-Evasight-Local": "1"}
RELEASE = json.loads((ROOT / "application/phase8_qualification.json").read_text(encoding="utf-8"))
POSITIONS = [item["position"] for item in RELEASE["observations"]]


def request(operation="predict", position=10):
    return {"model": MODEL_ID, "position": position, "operation": operation}


def finish(client, job, seconds=45):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        state = client.get(f"{URL}/{job['id']}").json()
        if state["status"] not in {"running", "cancelling"}:
            return state
        time.sleep(0.02)
    pytest.fail("Worker did not finish")


@pytest.fixture
def local_source(monkeypatch):
    monkeypatch.setenv("PYTHONPATH", str(ROOT / "src"))


@pytest.fixture(scope="module")
def bundle():
    return Bundle()


# Real inference -----------------------------------------------------------------------------

def test_real_prediction_through_the_api(local_source):
    with TestClient(create_app()) as client:
        capabilities = client.get("/api/local/capabilities").json()
        assert capabilities["methods"] == dict.fromkeys(("predict", "shap", "lime"), "qualified")
        response = client.post(URL, json=request(position=POSITIONS[0]), headers=HEADERS)
        assert response.status_code == 202
        job = finish(client, response.json())
        assert job["status"] == "complete", job["detail"]
        stored = client.get(f"/api/predictions?offset={POSITIONS[0]}&limit=1").json()["rows"][0]
        for key in ("raw", "calibrated"):
            assert job["result"][key] == pytest.approx(stored[key], abs=phase8_model.PARITY_ATOL)
        report = client.get(f"{URL}/{job['id']}/report")
        assert report.json()["result"] == job["result"]
        assert "attachment" in report.headers["content-disposition"]


def test_all_registered_originals_match_archived_scores(bundle):
    raw, calibrated = bundle.scores(rows("test", POSITIONS, bundle.features))
    with np.load(trusted("reference"), allow_pickle=False) as record:
        assert np.abs(raw - record["raw_probabilities"][POSITIONS]).max() <= phase8_model.PARITY_ATOL
        assert np.abs(calibrated - record["calibrated_probabilities"][POSITIONS]).max() <= phase8_model.PARITY_ATOL


def test_scores_use_feature_names_not_column_order(bundle):
    frame = rows("test", POSITIONS[:4], bundle.features)
    expected = bundle.scores(frame)
    reordered = bundle.scores(frame[bundle.features[::-1]])
    for left, right in zip(expected, reordered, strict=True):
        np.testing.assert_array_equal(left, right)
    with pytest.raises(KeyError):
        bundle.scores(frame.drop(columns=bundle.features[0]))


@pytest.mark.parametrize("value", [np.nan, np.inf, -np.inf])
def test_invalid_feature_values_are_rejected(bundle, value):
    frame = rows("test", POSITIONS[:1], bundle.features).astype("float64")
    frame.iloc[0, 5] = value
    with pytest.raises(ValueError, match="invalid"):
        bundle.scores(frame)


@pytest.mark.parametrize("positions", [[], [-1], [274132]])
def test_positions_outside_the_partition_are_rejected(positions):
    with pytest.raises(ValueError, match="outside partition"):
        rows("test", positions, None)


# Damaged or missing model files -------------------------------------------------------------

def test_damaged_model_file_is_never_loaded(monkeypatch, tmp_path):
    target = tmp_path / INPUTS["model"][0]
    target.parent.mkdir(parents=True)
    content = bytearray((ROOT / INPUTS["model"][0]).read_bytes())
    content[len(content) // 2] ^= 1
    target.write_bytes(content)
    with pytest.raises(ValueError, match="Checksum mismatch"):
        trusted("model", tmp_path)
    monkeypatch.setattr(phase8_model, "trusted", lambda key: target)
    with pytest.raises(ValueError, match="Checksum or size mismatch"):
        phase8_model.trusted_bundle_bytes("model")
    target.unlink()
    with pytest.raises(FileNotFoundError):
        trusted("model", tmp_path)


@pytest.mark.parametrize("field", ["selected_features", "standard_scaler"])
def test_preprocessor_that_disagrees_with_the_model_is_rejected(monkeypatch, bundle, field):
    import joblib

    pre = {"selected_features": list(bundle.features), "standard_scaler": bundle.scaler,
           "isotonic_calibrator": bundle.calibrator}
    pre[field] = (bundle.features[::-1] if field == "selected_features" else SimpleNamespace(n_features_in_=78))
    monkeypatch.setattr(joblib, "load", lambda stream: pre)
    with pytest.raises(ValueError, match="schema disagreement"):
        Bundle()


# Capability states --------------------------------------------------------------------------

def test_missing_files_disable_every_operation(tmp_path):
    execution = Execution(tmp_path)
    assert execution.model_state()[0] == "missing evidence"
    execution.release = RELEASE
    assert {execution.model_state(op)[0] for op in ("predict", "shap", "lime")} == {"missing evidence"}
    app = FastAPI()
    app.include_router(execution.router())
    with TestClient(app) as client:
        assert client.post(URL, json=request(position=POSITIONS[0]), headers=HEADERS).status_code == 409
        assert client.get("/api/local/originals").json() == {"rows": [], "total": 0}
    execution.close()


@pytest.mark.parametrize(("package", "affected"), [
    ("torch", {"predict", "shap", "lime"}), ("shap", {"shap"}), ("lime", {"lime"}),
])
@pytest.mark.parametrize(("missing", "state"), [(False, "incompatible"), (True, "missing evidence")])
def test_package_problems_disable_only_what_needs_them(monkeypatch, package, affected, missing, state):
    real = phase8_api.importlib.metadata.version

    def version(name):
        if name != package:
            return real(name)
        if missing:
            raise phase8_api.importlib.metadata.PackageNotFoundError(name)
        return "0.0.0"

    monkeypatch.setattr(phase8_api.importlib.metadata, "version", version)
    monkeypatch.setattr(phase8_api, "blocked", lambda *_: None)  # tested in test_phase10i.py
    execution = Execution(ROOT)
    found = {op: execution.model_state(op)[0] for op in ("predict", "shap", "lime")}
    execution.close()
    assert found == {op: state if op in affected else "qualified" for op in found}


@pytest.mark.parametrize("method", ["shap", "lime"])
@pytest.mark.parametrize(("error", "state"), [
    (FileNotFoundError, "missing evidence"), (ValueError, "disabled"), (PermissionError, "disabled"),
])
def test_explanation_needs_its_own_verified_evidence(monkeypatch, method, error, state):
    def unavailable(root):
        raise error

    monkeypatch.setattr(phase8_api, f"qualified_{method}", unavailable)
    execution = Execution(ROOT)
    other = "lime" if method == "shap" else "shap"
    assert execution.model_state(method)[0] == state
    assert execution.model_state(other)[0] == execution.model_state()[0] == "qualified"
    execution.close()


# Requests, limits and recovery --------------------------------------------------------------

@pytest.fixture
def service(monkeypatch, tmp_path):
    plan, entered = [], threading.Event()

    def worker(payload, *, cancel):
        entered.set()
        step = plan.pop(0) if plan else None
        if step == "wait":
            if cancel.wait(10):
                raise Cancelled
        elif step is not None:
            raise step
        return {"raw": 0.1}

    execution = Execution(tmp_path, worker)
    execution.release = {"observations": [{"position": 10, "label": 0, "category": "BENIGN"}]}
    monkeypatch.setattr(execution, "model_state", lambda op="predict": ("qualified", "fixture"))
    app = FastAPI()
    app.include_router(execution.router())
    with TestClient(app) as client:
        yield SimpleNamespace(client=client, execution=execution, plan=plan, entered=entered)
    execution.close()


@pytest.mark.parametrize(("body", "kind", "status"), [
    (b"", "application/json", 422), (b"{", "application/json", 422), (b"[]", "application/json", 422),
    (b"\xff\xfe", "application/json", 422), (b"{}", "text/plain", 415),
    (json.dumps({**request(), "position": "10"}).encode(), "application/json", 422),
    (json.dumps({**request(), "position": True}).encode(), "application/json", 422),
    (json.dumps({**request(), "position": 1.5}).encode(), "application/json", 422),
    (json.dumps({**request(), "position": -1}).encode(), "application/json", 422),
    (json.dumps({**request(), "operation": "train"}).encode(), "application/json", 422),
], ids=["empty", "truncated", "list", "not-utf8", "not-json", "text", "bool", "float", "negative", "operation"])
def test_malformed_submissions_never_reach_the_worker(service, body, kind, status):
    response = service.client.post(URL, content=body, headers={**HEADERS, "Content-Type": kind})
    assert response.status_code == status
    assert not service.entered.is_set()


@pytest.mark.parametrize(("problem", "status"), [
    (RuntimeError("private path C:/secret"), "failed"), (MemoryError(), "failed"), (TimeoutError(), "timed-out"),
])
def test_service_recovers_after_a_failed_job(service, problem, status):
    service.plan.append(problem)
    failed = finish(service.client, service.client.post(URL, json=request(), headers=HEADERS).json())
    assert failed["status"] == status and failed["result"] is None
    assert "secret" not in failed["detail"]
    assert service.client.get(f"{URL}/{failed['id']}/report").status_code == 409
    assert finish(service.client, service.client.post(URL, json=request(), headers=HEADERS).json())["status"] == "complete"


def test_retry_after_cancellation_and_late_cancel(service):
    service.plan.append("wait")
    first = service.client.post(URL, json=request(), headers=HEADERS).json()
    assert service.client.delete(f"{URL}/{first['id']}").status_code == 403
    service.client.delete(f"{URL}/{first['id']}", headers=HEADERS).raise_for_status()
    assert finish(service.client, first)["status"] == "cancelled"
    second = finish(service.client, service.client.post(URL, json=request(), headers=HEADERS).json())
    assert second["status"] == "complete"
    assert service.client.delete(f"{URL}/{second['id']}", headers=HEADERS).json()["status"] == "complete"


def test_job_history_is_bounded_and_expires(service, monkeypatch):
    jobs = []
    for _ in range(14):
        jobs.append(finish(service.client, service.client.post(URL, json=request(), headers=HEADERS).json()))
    assert len(service.execution.jobs) == 12
    assert service.client.get(f"{URL}/{jobs[0]['id']}").status_code == 404
    assert service.client.get(f"{URL}/{jobs[-1]['id']}").status_code == 200
    now = time.monotonic()
    monkeypatch.setattr(phase8_api, "time", SimpleNamespace(monotonic=lambda: now + 901))
    assert service.client.get(f"{URL}/{jobs[-1]['id']}").status_code == 404
    assert service.client.get(f"{URL}/not-a-job").status_code == 422


def test_shutdown_cancels_the_running_job(service):
    service.plan.append("wait")
    job = service.client.post(URL, json=request(), headers=HEADERS).json()
    assert service.entered.wait(2)
    started = time.monotonic()
    service.execution.close()
    assert time.monotonic() - started < 5
    assert finish(service.client, job)["status"] == "cancelled"


def test_real_worker_stops_at_the_memory_limit(local_source):
    with pytest.raises((MemoryError, RuntimeError)):
        run_worker(request(position=POSITIONS[0]), memory=96 * 1024**2)


def test_real_worker_cancelled_while_running(local_source, monkeypatch):
    started = []
    real = subprocess.Popen

    def spawn(*args, **kwargs):
        started.append(real(*args, **kwargs))
        return started[-1]

    monkeypatch.setattr(phase8_guard.subprocess, "Popen", spawn)
    cancel = threading.Event()
    timer = threading.Timer(0.5, cancel.set)
    timer.start()
    with pytest.raises(Cancelled):
        run_worker(request("lime", POSITIONS[0]), cancel=cancel)
    assert started[0].poll() is not None


# Evidence, tables and exports ---------------------------------------------------------------

@pytest.fixture
def evidence(tmp_path):
    import hashlib

    catalog = json.loads((ROOT / "application/catalog.json").read_text(encoding="utf-8"))

    def build(content=None, path=None, key="group-summary"):
        item = catalog["artifacts"][key]
        item["path"] = path or item["path"]
        if content is not None:
            item["sha256"] = hashlib.sha256(content).hexdigest()
            target = (tmp_path / item["path"]).resolve()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        (tmp_path / "application").mkdir(exist_ok=True)
        (tmp_path / "application/catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
        return TestClient(create_app(tmp_path, tmp_path / "dist"), raise_server_exceptions=False)

    return build


def test_spreadsheet_formulas_are_neutralised_in_exports(evidence):
    client = evidence(b'epsilon,group\n1,=HYPERLINK("x")\n1, @cmd\n1,+1+1\n')
    lines = client.get("/api/reports/stability.csv").text.splitlines()[1:]
    assert len(lines) == 3
    assert "'=HYPERLINK" in lines[0] and "' @cmd" in lines[1] and "'+1+1" in lines[2]


def test_non_finite_table_values_are_served_as_missing(evidence):
    client = evidence(b"epsilon,group,value\n1,a,nan\n1,b,inf\n1,c,-inf\n")
    response = client.get("/api/tables/group-summary")
    assert response.status_code == 200
    assert [row["value"] for row in response.json()["rows"]] == [None, None, None]


def test_oversized_and_escaping_evidence_is_refused(evidence):
    client = evidence(b"x" * (MAX_BYTES + 1))
    assert client.get("/api/tables/group-summary").status_code == 409
    client = evidence(b"epsilon\n1\n", path="artifacts/../outside.csv")
    assert client.get("/api/tables/group-summary").status_code == 409


def test_missing_document_is_reported_not_a_server_error(evidence):
    client = evidence()
    assert client.get("/api/documents/manuscript").status_code == 404


def test_every_shipped_result_document_and_report_is_available():
    with TestClient(create_app()) as client:
        paths = [f"/api/results/{key}" for key in ("diagnostics", "performance", "ledger")]
        paths += [f"/api/tables/{key}" for key in ("global", "observations", "group-summary")]
        paths += [f"/api/documents/{key}" for key in DOCS]
        paths += [f"/api/reports/{key}.csv" for key in ("datasets", "models", "stability", "quality")]
        assert {path: client.get(path).status_code for path in paths} == dict.fromkeys(paths, 200)
        total = client.get("/api/predictions?limit=1").json()["total"]
        assert client.get(f"/api/predictions?offset={total}").json()["rows"] == []
        assert client.get("/api/predictions?offset=-1").status_code == 422
    assert all(Registry().status(key).state == "verified" for key in Registry().artifacts)


# Startup and shutdown -----------------------------------------------------------------------

def server(port):
    return subprocess.Popen(
        [sys.executable, "-B", "-m", "uvicorn", "application.server:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def test_server_starts_stops_cleanly_and_releases_the_port(local_source):
    port = free_port()
    process = server(port)
    try:
        for _ in range(200):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=2) as response:
                    assert json.load(response)["mode"] == "local-research"
                break
            except OSError:
                assert process.poll() is None, process.stdout.read()
                time.sleep(0.1)
        else:
            pytest.fail("Server did not start")
        process.send_signal(getattr(signal, "CTRL_BREAK_EVENT", signal.SIGINT))
        output, _ = process.communicate(timeout=20)
        assert "Application shutdown complete" in output
        with socket.socket() as probe:
            if os.name != "nt":  # Closed connections keep the port in a waiting state for a while.
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            probe.bind(("127.0.0.1", port))
    finally:
        if process.poll() is None:
            process.kill()


def test_occupied_port_stops_startup(local_source):
    with socket.socket() as holder:
        holder.bind(("127.0.0.1", 0))
        holder.listen()
        process = server(holder.getsockname()[1])
        try:
            output, _ = process.communicate(timeout=30)
        finally:
            if process.poll() is None:
                process.kill()
    assert process.returncode != 0
    assert "address" in output.lower() or "10048" in output
