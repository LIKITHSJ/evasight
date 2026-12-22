"""Release gate for the independently reproducible Phase 10B SHAP result."""

import hashlib
import json

from .phase8_model import INPUTS

FREEZE_DIGEST = "e8e64b235638892f0fe832ea0108b05fa3bceb13750745be7853cf97cf0f92b1"
QUALIFICATION_DIGEST = "8cb81e9e7f851298dfcdebe7d8e70884d2e52419dd5954834805c44fe05393c7"
RECORDED_FREEZE_DIGEST = "6f8166f40010302f37467078b6dcdf53be141495352c8ac08a95d2fbeefeb9e8"


def verified_record(path, digest):
    content = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError("Phase 10B release evidence digest mismatch")
    return json.loads(content)


def qualified_shap(root):
    evidence = root / "docs/audit"
    frozen = verified_record(evidence / "phase10b_freeze.json", FREEZE_DIGEST)
    result = verified_record(evidence / "phase10b_qualification.json", QUALIFICATION_DIGEST)
    source = (root / "application/phase10b_shap.py").read_bytes().replace(b"\r\n", b"\n")
    if (
        result["state"] != "qualified"
        or result["freeze_sha256"] != RECORDED_FREEZE_DIGEST
        or (result["algorithm"], result["setting"]) != (frozen["algorithm"], frozen["setting"])
        or any(INPUTS[key][1] != value for key, value in frozen["inputs"].items())
        or hashlib.sha256(source).hexdigest() != frozen["source_sha256"]["phase10b_shap.py"]
    ):
        raise ValueError("Phase 10B release evidence does not bind the active implementation")
    return frozen
