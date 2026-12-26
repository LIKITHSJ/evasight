"""Run the qualified empirical LIME variant on one guarded original."""

from time import perf_counter

from .phase8_model import INPUTS, ROOT
from .phase10c_followup import fit_lime, members, neighborhood, reference
from .phase10c_release import ALGORITHM, QUALIFICATION_DIGEST, qualified_lime


def explain_lime(bundle, frame, position, raw_probability):
    started = perf_counter()
    config = qualified_lime(ROOT)
    if bundle.features != config["features"]:
        raise ValueError("Model feature order differs from Phase 10C qualification")
    data, ids = reference(bundle)
    reference_digest = members(ids)
    if reference_digest != config["reference_sha256"]:
        raise ValueError("Training reference differs from Phase 10C qualification")
    seed = config["seeds"][0]
    local = neighborhood(bundle, data, ids, bundle.scale(frame)[0], seed)
    description = fit_lime(local, config["selected"], seed, position)
    if abs(description["explained_probability"] - raw_probability) > 1e-7:
        raise ValueError("LIME target differs from the bound raw probability")
    description.update(
        method="lime", state="qualified" if description["quality_pass"] else "unreliable",
        output="raw_probability", algorithm=ALGORITHM, qualification_sha256=QUALIFICATION_DIGEST,
        features=bundle.features, values=[float(frame.iloc[0][key]) for key in bundle.features],
        background={"count": len(ids), "train_sha256": INPUTS["train"][1], "reference_sha256": reference_digest},
        compute_seconds=perf_counter() - started,
    )
    return description
