"""Startup checks in start_evasight.ps1. A bad setup must stop with a reason, not serve a broken page."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(os.name != "nt", reason="The launcher supports Windows only")


@pytest.fixture
def workspace(tmp_path):
    root = tmp_path / "workspace"
    package = root / "src/evasight"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    shutil.copy(ROOT / "start_evasight.ps1", root)
    return root


def fake_environment(folder):
    python = folder / ".venv/Scripts/python.exe"
    python.parent.mkdir(parents=True)
    python.write_bytes(b"not an executable")
    return python


def launch(root, python=None):
    env = {key: value for key, value in os.environ.items() if key not in {"PYTHONPATH", "EVASIGHT_PYTHON"}}
    if python:
        env["EVASIGHT_PYTHON"] = str(python)
    run = subprocess.run(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File",
         str(root / "start_evasight.ps1"), "-CheckOnly"],
        check=False, capture_output=True, text=True, env=env, cwd=root.parent, timeout=60,
    )
    return run.returncode, " ".join((run.stdout + run.stderr).split())


def test_project_package_resolves_from_this_workspace(workspace):
    code, output = launch(workspace, sys.executable)
    assert code == 0, output
    assert "Environment check passed" in output


def test_missing_project_package_stops_startup(workspace):
    (workspace / "src/evasight/__init__.py").unlink()
    (workspace / "src/evasight").rmdir()
    code, output = launch(workspace, sys.executable)
    assert code != 0
    assert "evasight package" in output
    assert "Environment check passed" not in output


def test_missing_python_is_reported(workspace):
    code, output = launch(workspace)
    assert code != 0
    assert "No Python environment found" in output


def test_invalid_override_does_not_fall_back(workspace):
    fake_environment(workspace)
    code, output = launch(workspace, workspace / "absent.exe")
    assert code != 0
    assert "EVASIGHT_PYTHON" in output
    assert "Using Python" not in output


def test_own_environment_precedes_the_original_workspace(workspace):
    own = fake_environment(workspace)
    shared = fake_environment(workspace.parent / "evasight-ml-research")
    assert f"Using Python: {own}" in launch(workspace)[1]
    own.unlink()
    assert f"Using Python: {shared}" in launch(workspace)[1]
