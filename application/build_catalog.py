"""Build the compact application registry from this reviewed research workspace."""

import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = "artifacts/mlp_full_explanations/"
PHASE5 = RESEARCH + "cic2017_phase5_exploratory_analysis_v2/"
PHASE6_COMMIT = "49e9a94"
PHASE5_COMMIT = "3eaf3c899b1343379d0e14dbecc3ea776c1ec594"


def digest(path):
    with (ROOT / path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def evidence(path, dataset, model, experiment, source_commit, status, fields, limitation):
    return {
        "path": path, "sha256": digest(path), "dataset": dataset, "model": model,
        "experiment": experiment, "source_commit": source_commit, "evidence": status,
        "fields": fields, "limitation": limitation,
    }


def main():
    datasets = []
    for dataset_id, name, directory, note in [
        ("cic2017", "CIC-IDS2017 Improved", "cic_ids2017_improved",
         "Source day is available for unique matches. Attack category and day overlap structurally."),
        ("cic2018", "CSE-CIC-IDS2018 Improved", "cic_ids2018_improved",
         "Processed splits are present. Row-to-capture linkage remains unverified."),
        ("unsw", "UNSW-NB15", "unsw_nb15",
         "Official test boundary retained. Session and capture independence remain unverified."),
    ]:
        partitions = {}
        for split in ("train", "val", "test"):
            path = f"data/processed/{directory}/{split}.parquet"
            parquet = pq.ParquetFile(ROOT / path)
            categories = parquet.read(columns=["attack_cat"]).column(0).value_counts()
            partitions[split] = {
                "rows": parquet.metadata.num_rows, "sha256": digest(path),
                "categories": {row["values"]: row["counts"] for row in categories.to_pylist()},
            }
        datasets.append({
            "id": dataset_id, "name": name, "partitions": partitions, "limitation": note,
            "features": [column for column in parquet.schema.names if column not in {"label", "attack_cat"}],
            "evidence": "reported snapshot",
        })

    models = []
    for dataset, family, path in [
        ("cic2017", "MLP", "mlp_full_models/mlp_cic2017_improved.pt"),
        ("cic2018", "MLP", "mlp_cic2018_models/mlp_cic2018_improved.pt"),
        ("cic2018", "MLP rerun", "mlp_cic2018_rerun_20261128_models/mlp_cic2018_improved.pt"),
        ("unsw", "MLP", "mlp_unsw_models/mlp_unsw.pt"),
        ("cic2017", "XGBoost", "xgb_improved.json"),
        ("cic2018", "XGBoost", "xgb_cic2018_improved.json"),
        ("unsw", "XGBoost", "xgb_unsw.json"),
    ]:
        models.append({"dataset": dataset, "family": family, "checkpoint": Path(path).name,
                       "sha256": digest("artifacts/" + path), "calibration": "Isotonic artifact recorded",
                       "evidence": "reported snapshot"})

    exploratory = "Six model-development validation originals; no population inference."
    historical = "Retrospective selected pilot; capture, category and original margin differ by group."
    artifacts = {
        "diagnostics": evidence("artifacts/phase6_final/original_flow_diagnostics.json", "cic2017",
                                "MLP", "Phase 6 guarded study v1", PHASE6_COMMIT, "exploratory",
                                ["registry", "methods", "limits"], exploratory),
        "ledger": evidence("artifacts/phase6b_qualification/prior_use_exclusion_ledger.json", "cic2017",
                           "MLP", "Phase 6B qualification v1", PHASE6_COMMIT, "verified",
                           ["counts"], "Historical binding is partial."),
        "performance": evidence(RESEARCH + "cic2017_prediction_validation.json", "cic2017", "MLP",
                                "Full model prediction consistency", "c985b8aa1e7fe70fb64762e2122ddd5fb246c081",
                                "reported historical", ["recomputed_metrics", "checkpoint_sha256"],
                                "Published record covers the CIC-IDS2017 full MLP only."),
        "predictions": evidence(RESEARCH + "cic2017_full_test_predictions_safe.npz", "cic2017", "MLP",
                                "Full model prediction cache", "c985b8aa1e7fe70fb64762e2122ddd5fb246c081",
                                "reported historical", ["labels", "raw_probabilities", "calibrated_probabilities",
                                                        "attack_categories"], "Saved scores, not live inference."),
        "global": evidence(RESEARCH + "cic2017_full_model_global_importance.csv", "cic2017", "MLP",
                           "Full model explanation summary", "c985b8aa1e7fe70fb64762e2122ddd5fb246c081",
                           "reported historical", ["feature", "mean_absolute_shap"],
                           "Historical explanation cohort; scores are mean absolute weights."),
        "observations": evidence(PHASE5 + "observations.csv", "cic2017", "MLP", "Phase 5 revision 2",
                                 PHASE5_COMMIT, "exploratory",
                                 ["maad", "relative_l1", "spearman", "top20_jaccard", "clean_threshold_margin"],
                                 historical),
        "group-summary": evidence(PHASE5 + "descriptives.csv", "cic2017", "MLP", "Phase 5 revision 2",
                                  PHASE5_COMMIT, "exploratory", ["group", "metric", "median", "n"], historical),
    }
    assert artifacts["diagnostics"]["sha256"] == (
        "967d42824eaad5961773329da1f78ebbfedf375f0e9e28baaca695d954af1958"
    )
    manifest = json.loads((ROOT / (PHASE5 + "manifest.json")).read_text())
    for name in ("observations", "group-summary"):
        item = artifacts[name]
        assert item["sha256"] == manifest["output_sha256"][Path(item["path"]).name].lower()
    output = ROOT / "application/catalog.json"
    with output.open("x", encoding="utf-8") as stream:
        json.dump({"version": 1, "datasets": datasets, "models": models, "artifacts": artifacts},
                  stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
