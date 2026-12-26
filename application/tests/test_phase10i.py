"""Phase 10I: the installer uses exact packages and moves only verified files."""

import json
import re

import pytest

from application import app_data
from application.phase8_model import ROOT
from application.phase10e_models import load_release

LOCK = dict(re.findall(r"^([\w.-]+)==(\S+) --hash=sha256:[0-9a-f]{64}$",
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
