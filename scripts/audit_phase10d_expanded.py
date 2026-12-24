"""Bounded disk-backed label and overlap audit for official IoT-23 flow logs."""

import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

from application.phase10c_lime import peak_working_set
from scripts.audit_phase10d_iot23_flows import EVENT, FEATURES, sha

BATCH = 65536


def initialize(db):
    db.executescript("""
        PRAGMA cache_size = -65536;
        PRAGMA temp_store = FILE;
        PRAGMA journal_mode = TRUNCATE;
        PRAGMA synchronous = NORMAL;
        CREATE TABLE events (digest BLOB PRIMARY KEY, owner INTEGER, last_owner INTEGER) WITHOUT ROWID;
        CREATE TABLE vectors (digest BLOB PRIMARY KEY, owner INTEGER) WITHOUT ROWID;
        CREATE TEMP TABLE batch (digest BLOB PRIMARY KEY, n INTEGER) WITHOUT ROWID;
    """)


def flush(db, table, counts, capture):
    db.execute("DELETE FROM batch")
    db.executemany("INSERT INTO batch VALUES (?,?)", sorted(counts.items()))
    repeats = 0
    cross = Counter()
    if table == "events":
        found = db.execute(
            "SELECT e.owner,e.last_owner,COUNT(*),SUM(b.n) FROM batch b "
            "CROSS JOIN events e ON e.digest=b.digest GROUP BY e.owner,e.last_owner"
        ).fetchall()
        repeats = sum(counts.values()) - len(counts)
        for owner, last_owner, matches, rows in found:
            if last_owner == capture:
                repeats += matches
            if owner != capture:
                cross[owner] += rows
        db.execute("INSERT OR IGNORE INTO events SELECT digest,?,? FROM batch", (capture, capture))
        if cross:
            db.execute("UPDATE events SET last_owner=? WHERE digest IN (SELECT digest FROM batch)", (capture,))
    else:
        cross.update(dict(db.execute(
            "SELECT v.owner,SUM(b.n) FROM batch b CROSS JOIN vectors v ON v.digest=b.digest "
            "WHERE v.owner<>? GROUP BY v.owner", (capture,),
        ).fetchall()))
        db.execute("INSERT OR IGNORE INTO vectors SELECT digest,? FROM batch", (capture,))
    counts.clear()
    return repeats, cross

def scan(db, file, capture):
    labels, details, events, vectors = (Counter() for _ in range(4))
    event_cross, vector_cross = Counter(), Counter()
    duplicates = 0
    schema = ()
    rows = 0
    earliest, latest = float("inf"), float("-inf")

    def commit_batch():
        nonlocal duplicates
        with db:
            within, cross = flush(db, "events", events, capture)
            duplicates += within
            event_cross.update(cross)
            _, cross = flush(db, "vectors", vectors, capture)
            vector_cross.update(cross)

    with file.open("rb") as stream:
        for line in stream:
            if line.startswith(b"#fields"):
                schema = tuple(line.decode("ascii").split()[1:])
                if len(set(schema)) != len(schema) or schema[-2:] not in (
                    ("label", "detailed-label"), ("label", "det_label"),
                ):
                    raise ValueError(f"Unrecognized schema: {file.name}")
                event_fields = tuple(schema.index(name) for name in EVENT)
                feature_fields = tuple(schema.index(name) for name in FEATURES)
            if line.startswith(b"#") or not line.strip():
                continue
            if not schema:
                raise ValueError(f"Missing schema: {file.name}")
            row = line.split(maxsplit=len(schema)-1)
            if len(row) != len(schema):
                raise ValueError(f"Unrecognized row size: {file.name} at record {rows + 1}")
            timestamp = float(row[event_fields[0]])
            earliest, latest = min(earliest, timestamp), max(latest, timestamp)
            label = row[-2].decode("ascii").casefold()
            labels[label if label in ("benign", "malicious") else "unknown_or_ambiguous"] += 1
            details[row[-1].strip().decode("ascii")] += 1
            events[hashlib.sha256(b"\0".join(row[i] for i in event_fields)).digest()] += 1
            vectors[hashlib.sha256(b"\0".join(row[i] for i in feature_fields)).digest()] += 1
            rows += 1
            if rows % BATCH == 0:
                commit_batch()
    if not rows:
        raise ValueError(f"No records: {file.name}")
    if events:
        commit_batch()
    return {
        "schema": schema, "labels": labels, "detailed_labels": details, "rows": rows,
        "first_flow_epoch_seconds": earliest, "last_flow_epoch_seconds": latest,
        "within_capture_event_repeat_rows": duplicates, "event_overlap_by_first_owner": event_cross,
        "feature_overlap_by_first_owner": vector_cross,
    }


def run(directory, index, output, names):
    if output.exists():
        raise FileExistsError(output)
    with index.open("xb"):
        pass
    started = perf_counter()
    results = {}
    with sqlite3.connect(index) as db:
        initialize(db)
        for capture, name in enumerate(names):
            file = directory / f"{name}.conn.log.labeled"
            result = scan(db, file, capture)
            result.update(original_scenario=name, bytes=file.stat().st_size, sha256=sha(file),
                          index_bytes=index.stat().st_size, elapsed_seconds=perf_counter()-started,
                          peak_working_set_bytes=peak_working_set())
            results[name] = result
            print(name, result["rows"], dict(result["labels"]), flush=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump({
            "capture_order": names, "captures": results, "batch_rows": BATCH, "sqlite_cache_kib": 65536,
            "runtime_seconds": perf_counter()-started, "peak_working_set_bytes": peak_working_set(),
            "index_bytes": index.stat().st_size, "event_fields": EVENT, "feature_fields": FEATURES,
            "source_sha256_canonical_lf": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        }, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    run(*(Path(arg) for arg in sys.argv[1:4]), sys.argv[4:])
