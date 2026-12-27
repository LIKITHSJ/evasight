import json

import pytest

from application.tests.test_phase10d_intake_v2 import intake  # noqa: F401


@pytest.mark.parametrize("variant", ("root-outcome", "binding-outcome", "prior-outcome", "whitespace",
                                     "root-duplicate", "nested-duplicate"))
def test_authoritative_cli_rejects_invalid_input(intake, variant):  # noqa: F811
    import subprocess
    import sys

    manifest, directory = intake
    if variant == "root-outcome":
        manifest["outcome"] = 1
    elif variant == "binding-outcome":
        manifest["bindings"]["outcome"] = "a" * 64
    elif variant == "prior-outcome":
        manifest["prior_use"]["outcome"] = []
    elif variant == "whitespace":
        manifest["prior_use"]["id"] = [" evaluation"]
    text = json.dumps(manifest)
    if variant == "root-duplicate":
        text = '{"endpoint":"classification_failure",' + text[1:]
    elif variant == "nested-duplicate":
        text = text.replace('"bindings": {', '"bindings": {"permission":"duplicate",', 1)
    path = directory / "manifest.json"
    path.write_text(text, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "scripts.validate_phase10d_intake_v2", str(path), str(directory)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 1
    assert "Intake rejected" in result.stderr


def test_authoritative_cli_valid_is_provisional_and_legacy_cannot_approve(intake):  # noqa: F811
    import subprocess
    import sys

    manifest, directory = intake
    path = directory / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    strict = subprocess.run(
        [sys.executable, "-m", "scripts.validate_phase10d_intake_v2", str(path), str(directory)],
        capture_output=True, text=True, check=True,
    )
    assert json.loads(strict.stdout)["state"] == "metadata_consistent_pending_evidence_review"
    old = subprocess.run(
        [sys.executable, "-m", "scripts.validate_phase10d_followup", str(path)],
        capture_output=True, text=True, check=False,
    )
    assert old.returncode != 0 and "Historical validator only" in old.stderr
