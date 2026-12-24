"""Audit published IoT-23 v1 flow tables without exporting row-level data."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT_URL = "https://mcfp.felk.cvut.cz/publicDatasets/IoT-23-Dataset/IndividualScenarios/"
FEATURES = ("proto", "service", "duration", "orig_bytes", "resp_bytes", "orig_pkts", "resp_pkts")
EVENT = ("ts", "id.orig_h", "id.orig_p", "id.resp_h", "id.resp_p", "proto")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def scan(path, event_owners, vector_owners):
    schema = ()
    labels = Counter()
    detailed = Counter()
    duplicates = 0
    cross_events = Counter()
    cross_vectors = Counter()
    with path.open("rb") as stream:
        for line in stream:
            if line.startswith(b"#fields"):
                schema = tuple(line.decode("ascii").split()[1:])
                if len(schema) != len(set(schema)) or schema[-2] != "label" or schema[-1] not in ("detailed-label", "det_label"):
                    raise ValueError(f"Unexpected schema in {path.name}")
                event_fields = tuple(schema.index(name) for name in EVENT)
                feature_fields = tuple(schema.index(name) for name in FEATURES)
            if line.startswith(b"#") or not line.strip():
                continue
            row = line.split(maxsplit=len(schema) - 1)
            if not schema or len(row) != len(schema):
                raise ValueError(f"Unexpected row size in {path.name}")
            label, detail = map(bytes.decode, row[-2:])
            label = label.casefold().capitalize()
            if label not in ("Benign", "Malicious"):
                raise ValueError(f"Unknown binary label in {path.name}")
            labels[label] += 1
            detailed[detail.strip()] += 1
            event = hashlib.sha256(b"\0".join(row[i] for i in event_fields)).digest()
            existing = event_owners.get(event)
            if existing is None:
                event_owners[event] = path.name
            elif existing == path.name:
                duplicates += 1
            else:
                cross_events[existing] += 1
            vector = hashlib.sha256(b"\0".join(row[i] for i in feature_fields)).digest()
            first = vector_owners.setdefault(vector, path.name)
            if first != path.name:
                cross_vectors[first] += 1
    if not labels:
        raise ValueError(f"No flow records in {path.name}")
    return {
        "schema": schema, "labels": labels, "detailed_labels": detailed,
        "cross_capture_event_rows_by_first_seen_capture": cross_events,
        "cross_capture_feature_rows_by_first_seen_capture": cross_vectors,
        "within_capture_exact_event_duplicate_rows": duplicates,
    }


def report(directory):
    events, vectors, captures = {}, {}, {}
    for path in sorted(directory.glob("*.conn.log.labeled")):
        capture = path.name.removesuffix(".conn.log.labeled")
        readme = directory / f"{capture}.README.md"
        captures[capture] = scan(path, events, vectors)
        captures[capture].update(
            original_scenario=capture, bytes=path.stat().st_size, sha256=sha(path),
            url=f"{ROOT_URL}{capture}/bro/conn.log.labeled",
            readme_sha256=sha(readme), readme_bytes=readme.stat().st_size,
            readme_url=f"{ROOT_URL}{capture}/README.md",
        )
    if not captures:
        raise ValueError("Missing flow files")
    return {
        "release": "1.0.0", "doi": "10.5281/zenodo.4743746", "licence": "CC BY 4.0",
        "event_identity_fields": EVENT, "candidate_features": FEATURES, "captures": captures,
        "unique_exact_events": len(events), "unique_model_feature_vectors": len(vectors),
    }


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
