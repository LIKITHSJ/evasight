import sqlite3

from scripts import audit_phase10d_expanded as audit

HEADER = b"#fields ts id.orig_h id.orig_p id.resp_h id.resp_p proto service duration orig_bytes resp_bytes orig_pkts resp_pkts label det_label\n"
ROW = b"1 source 10 destination 11 tcp - 0.1 0 0 1 1 benign -\n"


def test_streaming_overlap_spans_batches_and_captures(tmp_path, monkeypatch):
    monkeypatch.setattr(audit, "BATCH", 2)
    first, second = tmp_path / "one.log", tmp_path / "two.log"
    first.write_bytes(HEADER + ROW * 3)
    second.write_bytes(HEADER + ROW * 3 + ROW.replace(b"1 source", b"2 source").replace(b"benign", b"unknown"))
    index = tmp_path / "events.sqlite"
    with sqlite3.connect(index) as db:
        audit.initialize(db)
        original = audit.scan(db, first, 0)
        other = audit.scan(db, second, 1)
    assert original["within_capture_event_repeat_rows"] == 2
    assert other["within_capture_event_repeat_rows"] == 2
    assert other["event_overlap_by_first_owner"] == {0: 3}
    assert other["feature_overlap_by_first_owner"] == {0: 4}
    assert other["labels"] == {"benign": 3, "unknown_or_ambiguous": 1}


def test_shared_collection_context_is_not_device_identity():
    from scripts.audit_phase10d_expanded_groups import summarize

    source = (
        b"| a | Malware | Pi | family | 2019-01-01 | host-a | gateway | 1 | 1 | 1 |\n"
        b"| b | Malware | Pi | family | 2019-01-01 | host-b | gateway | 1 | 1 | 1 |\n"
        b"| c | Malware | Pi | family | 2019-01-02 | host-a | gateway | 1 | 1 | 1 |\n"
    )
    result = summarize(source, ["a", "b", "c"])
    assert result["day_and_gateway_context_count"] == 2
    assert result["same_day_and_reported_gateway"] == [["a", "b"]]
    assert result["same_reported_host_address"] == [["a", "c"]]
    assert result["independent_device_or_session_count"] is None


def test_support_and_context_bounds_include_transitive_file_links():
    from scripts.assess_phase10d_expanded_groups import assess

    labels = {"benign": 100, "malicious": 100}
    rows = {
        "a": {"labels": labels, "event_overlap_by_first_owner": {}},
        "b": {"labels": labels, "event_overlap_by_first_owner": {"1": 1}},
        "c": {"labels": {"benign": 1}, "event_overlap_by_first_owner": {"0": 1}},
        "d": {"labels": labels, "event_overlap_by_first_owner": {}},
    }
    context = {
        "candidate_context": {name: {} for name in ("a", "b", "d")},
        "same_day_and_reported_gateway": [], "same_reported_host_address": [["b", "d"]],
    }
    result = assess({"capture_order": ["a", "c", "b", "d"], "captures": rows}, context)
    assert result["preliminary_class_supported_captures"] == ["a", "b", "d"]
    assert result["context_upper_bound_after_exact_event_links"] == 2
    assert result["context_upper_bound_if_reported_host_reuse_links_devices"] == 1
    assert result["approved_evaluation_partitions"] is None
