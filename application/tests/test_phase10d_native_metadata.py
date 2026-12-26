import pytest

from scripts.audit_phase10d_native_metadata import audit

MALWARE = b"| CTU-IoT-Malware-Capture-1-1 | Malware | Pi | A | B | C | D | E | F | G |"
BENIGN = b"CTU-Honeypot-Capture-2-1 | Benign | Router | A | B | C | D | E | F | G"


def test_counts_files_without_assuming_family_independence():
    split = BENIGN.replace(b"2-1", b"2-2")
    result = audit(b"\n".join((MALWARE, BENIGN, split)))
    assert result["capture_files"] == 3
    assert result["benign_only_scenario_device_families"] == 1
    assert result["shared_device_families"] == []
    assert result["evaluation_membership_frozen"] is False


def test_reports_shared_families():
    result = audit(b"\n".join((MALWARE, BENIGN.replace(b"Router", b"Pi"))))
    assert result["shared_device_families"] == ["Pi"]


@pytest.mark.parametrize("invalid", (BENIGN, b"\n".join((MALWARE, MALWARE, BENIGN))))
def test_rejects_incomplete_or_duplicate_metadata(invalid):
    with pytest.raises(ValueError):
        audit(invalid)
