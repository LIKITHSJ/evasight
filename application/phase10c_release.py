"""Evidence-bound release for Phase 10C anchor-weighted empirical LIME."""

import hashlib
import json

from .phase8_model import INPUTS

PREFIX = "docs/audit/phase10c_followup_v1"
FREEZE_DIGEST = "2e1f31262bd6670c9dee6b9202bf37e842e9ab9a43acb7394364843bac178678"
QUALIFICATION_DIGEST = "d8f53ca953838df4c3295ea11c8615bd6684302b7e9da5cdcc2c9c632b9ad0b8"
ALGORITHM = "anchor-weighted-empirical-lime"


def bound_bytes(path, digest):
    content = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError("Phase 10C evidence digest mismatch")
    return content


def qualified_lime(root):
    config = json.loads(bound_bytes(root / f"{PREFIX}_freeze.json", FREEZE_DIGEST))
    result = json.loads(bound_bytes(root / f"{PREFIX}_qualification.json", QUALIFICATION_DIGEST))
    selected = config["selected"]
    if (
        result["freeze_sha256"] != FREEZE_DIGEST
        or result["selected"] != selected
        or result["positions"] != config["positions"]
        or result["reference_sha256"] != config["reference_sha256"]
        or result["methods"][str(selected)]["summary"]["accepted"] is not True
        or config["inputs"] != {key: list(value) for key, value in INPUTS.items()}
    ):
        raise ValueError("Phase 10C release evidence does not bind the qualified configuration")
    for path, checksum in config["bindings"].items():
        bound_bytes(root / path, checksum)
    return config
