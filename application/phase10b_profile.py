"""Process-isolated development-only resource measurement."""

import json

from .phase8_model import rows
from .phase10b_shap import DEVELOPMENT, measure

SETTINGS = {
    "gradient-4096": ("gradient", 4096),
    "deep-1": ("deep", 1),
    "deep-functional-1": ("deep-functional", 1),
    "permutation-4": ("permutation", 4),
    "permutation-16": ("permutation", 16),
}


def profile(bundle, candidate):
    algorithm, setting = SETTINGS[candidate]
    development = json.loads(DEVELOPMENT.read_bytes())
    positions = development["observations"]
    if algorithm == "deep-functional":
        positions = positions[:1]
    frame = rows("val", positions, bundle.features)
    reference = bundle.scale(rows("train", development["background"], bundle.features))
    result = measure(bundle, algorithm, setting, reference, frame, positions)
    original = development["methods"][candidate]["summary"]
    if any(result["summary"][key] != value for key, value in original.items() if key != "compute_seconds"):
        raise ValueError("Development result changed during resource profiling")
    return {"candidate": candidate, "summary": result["summary"]}
