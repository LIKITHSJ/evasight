import pytest

from scripts.validate_phase10d_followup import BINDINGS, LINKS, PARTITIONS, validate_manifest


@pytest.fixture
def manifest():
    return {
        "endpoint": "classification_failure",
        "bindings": dict.fromkeys(BINDINGS, "a" * 64),
        "records": [
            {"id": name, "partition": name, **{link: f"{link}-{name}" for link in LINKS}}
            for name in PARTITIONS
        ],
        "prior_use": {link: [] for link in LINKS},
    }


def test_valid_metadata_never_reports_qualification(manifest):
    result = validate_manifest(manifest)
    assert result["state"] == "metadata_consistent_pending_evidence_review"
    assert result["captures"] == dict.fromkeys(PARTITIONS, 1)


@pytest.mark.parametrize("link", LINKS)
def test_reject_cross_partition_and_prior_use(manifest, link):
    entry = manifest["records"][2]
    manifest["prior_use"][link] = [entry[link]]
    with pytest.raises(ValueError, match="Prior-use overlap"):
        validate_manifest(manifest)
    manifest["prior_use"][link] = []
    entry[link] = manifest["records"][0][link]
    with pytest.raises(ValueError, match="Cross-partition overlap"):
        validate_manifest(manifest)


def test_rejects_outcomes_and_missing_permission(manifest):
    manifest["records"][2]["label"] = 1
    with pytest.raises(ValueError, match="Invalid record fields"):
        validate_manifest(manifest)
    manifest["records"][2].pop("label")
    manifest["bindings"].pop("permission")
    with pytest.raises(ValueError, match="Missing evidence bindings"):
        validate_manifest(manifest)
