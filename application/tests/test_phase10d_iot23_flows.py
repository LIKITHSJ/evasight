import pytest

from scripts.audit_phase10d_iot23_flows import scan

HEADER = b"#fields ts id.orig_h id.orig_p id.resp_h id.resp_p proto service duration orig_bytes resp_bytes orig_pkts resp_pkts label det_label\n"
ROW = b"1 source 10 destination 11 tcp - 0.1 0 0 1 1 benign -\n"


def test_preserves_binary_label_and_detects_duplicates(tmp_path):
    path = tmp_path / "a.log"
    path.write_bytes(HEADER + ROW + ROW + ROW.replace(b"1 source", b"2 source").replace(b"benign", b"Malicious"))
    events, vectors = {}, {}
    data = scan(path, events, vectors)
    assert data["labels"] == {"Benign": 2, "Malicious": 1}
    assert data["within_capture_exact_event_duplicate_rows"] == 1
    second = tmp_path / "b.log"
    second.write_bytes(HEADER + ROW + ROW.replace(b"1 source", b"3 source"))
    result = scan(second, events, vectors)
    assert result["cross_capture_event_rows_by_first_seen_capture"] == {"a.log": 1}
    assert result["cross_capture_feature_rows_by_first_seen_capture"] == {"a.log": 2}


def test_unknown_labels_fail_closed(tmp_path):
    path = tmp_path / "unknown.log"
    path.write_bytes(HEADER + ROW.replace(b"benign", b"unverified"))
    with pytest.raises(ValueError, match="Unknown binary label"):
        scan(path, {}, {})
