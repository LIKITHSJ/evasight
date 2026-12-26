"""Phase 10I: exact packages, verified files, and a self-check before other computers may predict."""

import json
import re
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

import run_evasight
from application import app_data, phase8_guard, platform_check
from application.phase8_api import Execution
from application.phase8_model import MODEL_ID, ROOT
from application.phase10e_models import load_release

LOCK = dict(re.findall(r"^([\w.-]+)==(\S+) (?:--hash=sha256:[0-9a-f]{64} ?){1,2}$",
                       (ROOT / "application/requirements-lock.txt").read_text(encoding="utf-8"), re.MULTILINE))


def test_lock_holds_every_qualified_version_with_a_checksum():
    lines = (ROOT / "application/requirements-lock.txt").read_text(encoding="utf-8").splitlines()
    assert len(LOCK) == len([line for line in lines if line and not line.startswith("#")])
    qualified = json.loads((ROOT / "application/phase8_qualification.json").read_text(encoding="utf-8"))["packages"]
    for packages in (qualified, load_release(ROOT)["packages"]):
        assert {name: LOCK[name] for name in packages} == packages


def test_every_required_file_is_present_and_verified(capsys):
    app_data.main(["check"])
    assert "verified" in capsys.readouterr().out


@pytest.fixture
def folders(monkeypatch, tmp_path):
    source, target = tmp_path / "source", tmp_path / "target"
    (source / "data").mkdir(parents=True)
    target.mkdir()
    (source / "data/a.bin").write_bytes(b"good")
    digest = "770e607624d689265ca6c44884d0807d9b054d23c473c106c72be9de08b7376c"
    monkeypatch.setattr(app_data, "required", lambda: {"data/a.bin": digest})
    return source, target


def test_copy_verifies_and_repeats_safely(folders):
    source, target = folders
    assert app_data.transfer(source, target) == [] == app_data.transfer(source, target)
    assert (target / "data/a.bin").read_bytes() == b"good"
    assert [path.name for path in (target / "data").iterdir()] == ["a.bin"]


def test_damaged_missing_or_different_files_are_reported(folders):
    source, target = folders
    (source / "data/a.bin").write_bytes(b"bad")
    assert "different in" in app_data.transfer(source, target)[0]
    assert not (target / "data").exists()
    (source / "data/a.bin").unlink()
    assert "missing in" in app_data.transfer(source, target)[0]
    (target / "data").mkdir()
    (target / "data/a.bin").write_bytes(b"mine")
    (source / "data/a.bin").write_bytes(b"good")
    assert "not overwritten" in app_data.transfer(source, target)[0]
    assert (target / "data/a.bin").read_bytes() == b"mine"


# Other computers ----------------------------------------------------------------------------

def write_record(root, **changes):
    results = {f"{MODEL_ID}/predict": True, f"{MODEL_ID}/shap": False}
    record = {"signature": platform_check.signature(), "results": results, **changes}
    (root / "artifacts").mkdir(exist_ok=True)
    (root / platform_check.RECORD).write_text(json.dumps(record), encoding="utf-8")


@pytest.mark.parametrize("system", ["nt", "posix"])
def test_self_check_controls_what_a_computer_may_run(monkeypatch, tmp_path, system):
    monkeypatch.setattr(platform_check, "os", SimpleNamespace(name=system))
    unchecked = platform_check.blocked(tmp_path, MODEL_ID, "predict")
    assert (unchecked is None) == (system == "nt")
    write_record(tmp_path)
    assert platform_check.blocked(tmp_path, MODEL_ID, "predict") is None
    assert "did not reproduce" in platform_check.blocked(tmp_path, MODEL_ID, "shap")
    assert "did not reproduce" in platform_check.blocked(tmp_path, "unsw-xgb-study", "predict")
    write_record(tmp_path, signature={"system": "another computer"})
    assert (platform_check.blocked(tmp_path, MODEL_ID, "shap") is None) == (system == "nt")
    (tmp_path / platform_check.RECORD).write_text("[", encoding="utf-8")
    assert "damaged" in platform_check.blocked(tmp_path, MODEL_ID, "predict")


def test_failed_self_check_locks_only_that_feature(monkeypatch):
    def blocked(root, model_id, operation):
        return "reason" if (model_id, operation) in {(MODEL_ID, "lime"), ("unsw-xgb-study", "shap")} else None

    monkeypatch.setattr("application.phase8_api.blocked", blocked)
    monkeypatch.setattr(platform_check, "blocked", blocked)
    execution = Execution(ROOT)
    states = {item.id: item.methods for item in execution.capabilities().models}
    execution.close()
    assert states[MODEL_ID] == {"predict": "qualified", "shap": "qualified", "lime": "disabled"}
    assert states["unsw-xgb-study"] == {"predict": "qualified", "shap": "disabled", "lime": "disabled"}
    assert states["cic2018-xgb-study"]["shap"] == "qualified"


def test_self_check_detects_a_different_score(monkeypatch):
    release = load_release(ROOT)
    release["models"][2]["observations"][5]["calibrated"] += 1e-5
    monkeypatch.setattr(platform_check, "load_release", lambda root: release)
    assert platform_check.check_study("unsw-xgb-study", "predict")["passed"] is False


@pytest.mark.parametrize(("system", "machine", "version", "message"), [
    ("Windows", "AMD64", (3, 13), None), ("Darwin", "arm64", (3, 13), None),
    ("Darwin", "x86_64", (3, 13), "Intel"), ("Linux", "x86_64", (3, 13), "Only"),
    ("Darwin", "arm64", (3, 12), "3.13"),
])
def test_installer_names_unsupported_computers(monkeypatch, system, machine, version, message):
    monkeypatch.setattr(run_evasight.platform, "system", lambda: system)
    monkeypatch.setattr(run_evasight.platform, "machine", lambda: machine)
    monkeypatch.setattr(run_evasight.sys, "version_info", (*version, 5))
    found = run_evasight.supported()
    assert found is None if message is None else message in found


@pytest.mark.skipif(sys.platform == "win32", reason="Process groups replace Windows job objects elsewhere")
def test_worker_ends_when_the_application_dies(monkeypatch):
    code = ("import subprocess, sys, time\n"
            "worker = subprocess.Popen([sys.executable, '-m', 'application.phase8_worker'], stdin=subprocess.PIPE)\n"
            "print(worker.pid, flush=True)\ntime.sleep(1.5)\n")
    keep = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
    worker = SimpleNamespace(pid=int(keep.stdout), poll=lambda: 0)
    deadline = time.monotonic() + 10
    while phase8_guard.resident_bytes(worker) and time.monotonic() < deadline:
        time.sleep(0.2)
    assert not phase8_guard.resident_bytes(worker)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows measures each process separately")
def test_worker_is_not_charged_for_the_memory_of_its_parent():
    code = ("from application.phase8_guard import run_worker\n"
            "from application.phase10e_models import ROOT, load_release\n"
            "ballast = bytearray(1200 * 1024**2)\nballast[::4096] = b'x' * len(ballast[::4096])\n"
            "model = load_release(ROOT)['models'][2]\n"
            "result = run_worker({'model': model['id'], 'operation': 'predict',\n"
            "                     'position': model['observations'][0]['position']}, memory=1024**3)\n"
            "print(result['peak_working_set_bytes'])\n")
    done = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    assert 50 * 1024**2 < int(done.stdout) < 1024**3
