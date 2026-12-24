import hashlib
import json

import pytest

from scripts.validate_phase10d_followup import BINDINGS, PARTITIONS
from scripts.validate_phase10d_intake_v2 import IDENTITIES, load_unique, validate_v2


@pytest.fixture
def intake(tmp_path):
    prior = {name: [] for name in IDENTITIES}
    bindings = {}
    for name in BINDINGS:
        data = json.dumps(prior if name == "prior_use" else {}).encode()
        (tmp_path / f"{name}.json").write_bytes(data)
        bindings[name] = hashlib.sha256(data).hexdigest()
    result = {"endpoint": "classification_failure", "prior_use": prior, "bindings": bindings,
              "records": [{"partition": p, **dict.fromkeys(IDENTITIES, p)} for p in PARTITIONS]}
    return result, tmp_path


def test_readiness_is_provisional_and_hashes_are_checked(intake):
    manifest, directory = intake
    assert validate_v2(manifest, directory)["state"] == "metadata_consistent_pending_evidence_review"
    (directory / "permission.json").write_text("changed")
    with pytest.raises(ValueError, match="digest mismatch"):
        validate_v2(manifest, directory)


def test_rejects_duplicate_keys_and_outcome_side_channel(intake):
    manifest, directory = intake
    path = directory / "duplicate.json"
    path.write_text('{"capture":"first","capture":"second"}')
    with pytest.raises(ValueError, match="Duplicate JSON"):
        load_unique(path)
    manifest["outcomes"] = []
    with pytest.raises(ValueError, match="top-level"):
        validate_v2(manifest, directory)


def test_rejects_prior_record_overlap_and_noncanonical_alias(intake):
    manifest, directory = intake
    manifest["prior_use"]["id"] = ["evaluation"]
    with pytest.raises(ValueError, match="Prior-use overlap by id"):
        validate_v2(manifest, directory)
    manifest["prior_use"]["id"] = ["Evaluation"]
    with pytest.raises(ValueError, match="Noncanonical"):
        validate_v2(manifest, directory)


@pytest.mark.parametrize("link", ("original_scenario", "device_group"))
def test_rejects_related_capture_fragments_in_different_partitions(intake, link):
    manifest, directory = intake
    manifest["records"][0][link] = manifest["records"][2][link]
    with pytest.raises(ValueError, match=f"Cross-partition overlap by {link}"):
        validate_v2(manifest, directory)
