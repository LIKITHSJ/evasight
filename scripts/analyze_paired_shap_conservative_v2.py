"""Phase 5 exploratory analysis v1 using saved corrected Phase 4 explanations."""

import argparse
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts/mlp_full_explanations"
SOURCE = ARTIFACTS / "cic2017_mlp_attack_pilot_conservative_sensitivity_v2_paired_shap"
OUTPUT = ARTIFACTS / "cic2017_phase5_exploratory_analysis_v1"
HASHES = {
    "cic2017_mlp_paired_shap_conservative_sensitivity_v2.npz":
        "C585C158F57413833052DEF0DA7FB400BE31F31E82ED21D5C92ED9B947807BA8",
    "paired_shap_by_observation.csv":
        "8B66A0009E7566233E2491BA41392EBDAAA8DF911FF105BADEE79C5B66BD58CE",
    "paired_shap_metadata.json":
        "A258E091FE9F3FE56A994835E5DD4D23A847AAC892A13254AB7B6A3091473992",
    "paired_shap_paired_metrics_by_observation.csv":
        "E80F6549FD58959EA8BBC3E2BF731321299E5BDCF236C7ADBB911314FED4314E",
    "paired_shap_summary.csv":
        "38193349EBE5D47E1AF6D08487C1ABC12320BAC7FCF08050664F7FEC75967A9C",
}
ARCHIVE = "cic2017_mlp_paired_shap_conservative_sensitivity_v2.npz"
BACKGROUND = ARTIFACTS / "cic2017_shap_background_sensitivity_corrected.npz"
BACKGROUND_SHA = "C7FAE9558FEF172DC372D7AA9DBA2A9002AB604B4C545B5F66A71E9B01439244"
EPSILONS = (0.10, 0.25, 0.50, 1.00)
GROUPS = ("unchanged", "changed_non_evaded", "evaded")
COLORS = ("#64748b", "#087e8b", "#aa3f61")
METRICS = (
    "maad", "absolute_l1", "relative_l1", "spearman", "top20_jaccard",
)
STORED = {
    "maad": "mean_absolute_attribution_difference",
    "relative_l1": "relative_l1_attribution_difference",
    "spearman": "spearman_absolute_attribution_rank",
    "top20_jaccard": "top20_absolute_attribution_jaccard",
}
LABELS = ("MAAD", "Absolute L1", "Relative L1", "Spearman", "Top-20 Jaccard")
ATOL = 1e-12
RTOL = 1e-9
FLOOR = 1e-12
NEAR_ZERO = 1e-8


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest().upper()


def verify_inputs():
    for name, expected in HASHES.items():
        if digest(SOURCE / name) != expected:
            raise ValueError(f"Untrusted input: {name}")
    if digest(BACKGROUND) != BACKGROUND_SHA:
        raise ValueError("Untrusted feature-order reference")


def require_columns(frame, columns, keys):
    missing = set(columns) - set(frame)
    if missing:
        raise ValueError(f"Missing fields: {sorted(missing)}")
    if frame[keys].isna().any().any() or frame.duplicated(keys).any():
        raise ValueError(f"Missing or duplicate identifiers: {keys}")


def align(actual, expected, label):
    if not np.array_equal(actual, expected):
        raise ValueError(f"Alignment mismatch: {label}")


def group_labels(changed, evaded):
    changed, evaded = np.asarray(changed), np.asarray(evaded)
    if changed.shape != evaded.shape or changed.dtype != bool or evaded.dtype != bool:
        raise ValueError("Expected aligned Boolean group flags")
    if np.any(evaded & ~changed):
        raise ValueError("Invalid group: unchanged observation crossed")
    return np.select([evaded, changed], [GROUPS[2], GROUPS[1]], default=GROUPS[0])


def metrics(clean, transformed, k=20):
    clean, transformed = np.asarray(clean), np.asarray(transformed)
    if (clean.ndim != 1 or clean.shape != transformed.shape or not 0 < k <= clean.size
            or not np.isfinite(clean).all() or not np.isfinite(transformed).all()):
        raise ValueError("Expected finite, aligned attribution vectors")
    a, b = np.abs(clean), np.abs(transformed)
    norm = a.sum()
    distance = np.abs(transformed - clean).sum()
    undefined = np.ptp(a) == 0 or np.ptp(b) == 0
    original, stable, ties = [], [], []
    for vector in (a, b):
        ordered = np.argsort(vector)
        original.append(set(ordered[-k:]))
        stable.append(set(np.lexsort((np.arange(vector.size), -vector))[:k]))
        ties.append(k < vector.size and vector[ordered[-k]] == vector[ordered[-k - 1]])
    return {
        "maad": distance / clean.size,
        "absolute_l1": distance,
        "relative_l1": distance / max(norm, FLOOR),
        "spearman": np.nan if undefined else spearmanr(a, b).statistic,
        "top20_jaccard": len(original[0] & original[1]) / len(original[0] | original[1]),
        "clean_attribution_l1": norm,
        "denominator_floor": norm < FLOOR,
        "near_zero_clean_norm": norm < NEAR_ZERO,
        "spearman_undefined": undefined,
        "clean_cutoff_tie": ties[0],
        "transformed_cutoff_tie": ties[1],
        "jaccard_tiebreak_sensitivity": len(stable[0] & stable[1]) / len(stable[0] | stable[1]),
    }


def build_dataset():
    obs = pd.read_csv(SOURCE / "paired_shap_by_observation.csv")
    paired = pd.read_csv(SOURCE / "paired_shap_paired_metrics_by_observation.csv")
    meta = json.loads((SOURCE / "paired_shap_metadata.json").read_text(encoding="utf-8"))
    obs_keys = ["condition", "test_row_index"]
    pair_keys = ["epsilon", "test_row_index"]
    require_columns(obs, obs_keys + [
        "epsilon", "attack_category", "changed", "evaded", "raw_probability",
        "calibrated_probability",
    ], obs_keys)
    require_columns(paired, pair_keys + list(STORED.values()) + [
        "attack_category", "changed", "evaded", "clean_completeness_residual",
        "adversarial_completeness_residual", "adversarial_total_attribution_seed_se",
    ], pair_keys)
    if len(paired) != 96 or len(obs) != 120:
        raise ValueError("Expected 96 paired and 120 condition records")

    records, seed_records = [], []
    with (
        np.load(SOURCE / ARCHIVE, allow_pickle=False) as z,
        np.load(BACKGROUND, allow_pickle=False) as background,
    ):
        ids, features, seeds = (z[k] for k in (
            "test_row_indices", "feature_names", "explanation_random_seeds",
        ))
        align(ids, meta["test_row_indices"], "metadata observation IDs")
        align(seeds, np.arange(42, 52), "seed order")
        align(features, background["feature_names"], "verified background feature order")
        if len(set(ids)) != 24 or len(set(features)) != 79:
            raise ValueError("Unexpected feature or observation dimensions")
        clean = z["clean_shap_values_by_seed"]
        clean_mean = clean.mean(axis=0)
        np.testing.assert_allclose(clean_mean, z["clean_mean_shap_values"], rtol=RTOL, atol=ATOL)
        baseline = obs.loc[obs.condition.eq("clean")]
        align(baseline.test_row_index, ids, "clean CSV")
        align(baseline.attack_category, z["attack_categories"], "clean categories")
        clean_raw = z["clean_raw_probabilities"]
        clean_cal = z["clean_calibrated_probabilities"]
        np.testing.assert_allclose(baseline.raw_probability, clean_raw, atol=ATOL, rtol=RTOL)
        np.testing.assert_allclose(baseline.calibrated_probability, clean_cal, atol=ATOL, rtol=RTOL)
        if np.any(clean_cal < 0.5):
            raise ValueError("Pilot contains initially missed observations")

        for eps, expected in zip(EPSILONS, [(24, 0, 0), (22, 2, 0), (21, 1, 2), (13, 7, 4)]):
            tag = f"eps_{eps:.2f}"
            comparisons = paired.loc[paired.epsilon.eq(eps)]
            condition = obs.loc[obs.condition.eq(tag)]
            raw, cal, changed, evaded = (z[f"{tag}_{key}"] for key in (
                "raw_probabilities", "calibrated_probabilities", "changed", "evaded",
            ))
            for frame in (comparisons, condition):
                align(frame.test_row_index, ids, tag)
                align(frame.attack_category, z["attack_categories"], f"{tag} categories")
                align(frame.changed, changed, f"{tag} changed flags")
                align(frame.evaded, evaded, f"{tag} evaded flags")
            align(condition.epsilon, np.repeat(eps, len(ids)), "condition budget")
            align(changed, np.any(z[f"{tag}_scaled_inputs"] != z["clean_scaled_inputs"], axis=1),
                  "changed inputs")
            align(evaded, cal < 0.5, "threshold crossings")
            groups = group_labels(changed, evaded)
            align([sum(groups == group) for group in GROUPS], expected, "group counts")
            np.testing.assert_allclose(condition.raw_probability, raw, atol=ATOL, rtol=RTOL)
            np.testing.assert_allclose(condition.calibrated_probability, cal, atol=ATOL, rtol=RTOL)
            transformed = z[f"{tag}_shap_values_by_seed"]
            transformed_mean = transformed.mean(axis=0)
            np.testing.assert_allclose(transformed_mean, z[f"{tag}_mean_shap_values"],
                                       atol=ATOL, rtol=RTOL)
            align(transformed[:, ~changed], clean[:, ~changed], "unchanged seed attributions")
            seed_maad = np.abs(transformed - clean).mean(axis=2)
            clean_feature_sd = clean.std(axis=0, ddof=1)
            transformed_feature_sd = transformed.std(axis=0, ddof=1)
            difference_feature_sd = (transformed - clean).std(axis=0, ddof=1)

            for i, stored in enumerate(comparisons.itertuples(index=False)):
                derived = metrics(clean_mean[i], transformed_mean[i])
                for key, column in STORED.items():
                    np.testing.assert_allclose(derived[key], getattr(stored, column),
                                               atol=ATOL, rtol=RTOL, equal_nan=True)
                np.testing.assert_allclose(derived["absolute_l1"], 79 * derived["maad"],
                                           atol=ATOL, rtol=RTOL)
                if not changed[i]:
                    align([derived["maad"], derived["relative_l1"], derived["top20_jaccard"]],
                          [0., 0., 1.], "unchanged metrics")
                clean_residual = clean_raw[i] - z["background_expected_raw_probability"] - (
                    clean_mean[i].sum()
                )
                residual = raw[i] - z["background_expected_raw_probability"] - (
                    transformed_mean[i].sum()
                )
                signed_sd = transformed[:, i].sum(axis=1).std(ddof=1)
                np.testing.assert_allclose(
                    [clean_residual, residual, signed_sd / np.sqrt(len(seeds))],
                    [stored.clean_completeness_residual, stored.adversarial_completeness_residual,
                     stored.adversarial_total_attribution_seed_se], atol=ATOL, rtol=RTOL,
                )
                records.append({
                    "test_row_index": ids[i], "attack_category": stored.attack_category,
                    "epsilon": eps, "changed": changed[i], "evaded": evaded[i],
                    "group": groups[i], "clean_raw_probability": clean_raw[i],
                    "transformed_raw_probability": raw[i], "clean_calibrated_probability": clean_cal[i],
                    "transformed_calibrated_probability": cal[i],
                    "clean_threshold_margin": clean_cal[i] - 0.5, **derived,
                    **{f"recorded_{key}": getattr(stored, column) for key, column in STORED.items()},
                    "clean_completeness_residual": clean_residual,
                    "transformed_completeness_residual": residual,
                    "clean_signed_sum_seed_sd": clean[:, i].sum(axis=1).std(ddof=1),
                    "transformed_signed_sum_seed_sd": signed_sd,
                    "transformed_signed_sum_seed_se": signed_sd / np.sqrt(len(seeds)),
                    "clean_mean_feature_seed_sd": clean_feature_sd[i].mean(),
                    "transformed_mean_feature_seed_sd": transformed_feature_sd[i].mean(),
                    "difference_mean_feature_seed_sd": difference_feature_sd[i].mean(),
                    "difference_max_feature_seed_sd": difference_feature_sd[i].max(),
                    "matched_seed_maad_mean": seed_maad[:, i].mean(),
                    "matched_seed_maad_sd": seed_maad[:, i].std(ddof=1),
                    "matched_seed_maad_min": seed_maad[:, i].min(),
                    "matched_seed_maad_max": seed_maad[:, i].max(),
                })
                seed_records.extend({
                    "epsilon": eps, "test_row_index": ids[i], "group": groups[i],
                    "seed": seed, "matched_seed_maad": value,
                } for seed, value in zip(seeds, seed_maad[:, i]))
    return pd.DataFrame(records), pd.DataFrame(seed_records)


def contrast(frame, metric):
    values = [frame.loc[frame.group.eq(group), metric].dropna().to_numpy()
              for group in (GROUPS[2], GROUPS[1])]
    evaded, detected = values
    differences = evaded[:, None] - detected[None, :]
    greater = int(np.count_nonzero(differences > 0))
    smaller = int(np.count_nonzero(differences < 0))
    return {
        "metric": metric, "n_evaded": len(evaded), "n_changed_non_evaded": len(detected),
        "evaded_median": np.median(evaded), "changed_non_evaded_median": np.median(detected),
        "median_difference": np.median(evaded) - np.median(detected),
        "pairs": differences.size, "greater": greater, "smaller": smaller,
        "ties": differences.size - greater - smaller,
        "cliffs_delta": (greater - smaller) / differences.size,
    }


def descriptions(data):
    rows = []
    for (eps, group), frame in data.groupby(["epsilon", "group"], sort=True):
        for metric in (*METRICS, "clean_threshold_margin", "transformed_completeness_residual",
                       "clean_attribution_l1", "matched_seed_maad_sd"):
            x = frame[metric].dropna()
            q1, q3 = x.quantile([0.25, 0.75])
            rows.append({
                "epsilon": eps, "group": group, "metric": metric,
                "n": len(frame), "n_defined": len(x), "mean": x.mean(), "median": x.median(),
                "sample_sd": x.std(ddof=1), "min": x.min(), "q1": q1, "q3": q3,
                "iqr": q3 - q1, "max": x.max(),
            })
    return pd.DataFrame(rows)


def figures(data, primary, output):
    plt.switch_backend("Agg")
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    names = ("Unchanged", "Changed, detected", "Crossed threshold")

    def save(fig, name):
        for ext in ("png", "pdf"):
            kwargs = {"metadata": {"CreationDate": None, "ModDate": None}} if ext == "pdf" else {}
            fig.savefig(output / f"{name}.{ext}", dpi=300, bbox_inches="tight", **kwargs)
        plt.close(fig)

    def points(ax, metric):
        for i, (group, color) in enumerate(zip(GROUPS, COLORS)):
            vals = primary.loc[primary.group.eq(group), metric].to_numpy()
            ax.scatter(i + np.linspace(-.14, .14, len(vals)), vals, color=color, s=23)
        ax.set_xticks(range(3), names, rotation=15, ha="right")

    fig, ax = plt.subplots(figsize=(7, 3.8), layout="constrained")
    bottom = np.zeros(len(EPSILONS))
    for group, color, name in zip(GROUPS, COLORS, names):
        counts = [int(sum(data.epsilon.eq(e) & data.group.eq(group))) for e in EPSILONS]
        ax.bar(range(4), counts, bottom=bottom, color=color, label=name)
        bottom += counts
    ax.set(xticks=range(4), xticklabels=[f"{e:.2f}" for e in EPSILONS],
           xlabel="Epsilon", ylabel="Selected observations")
    ax.legend(frameon=False, ncols=3, loc="upper center", bbox_to_anchor=(.5, 1.17))
    save(fig, "01_group_counts")

    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    points(ax, "maad")
    ax.set(title="Pilot observations at epsilon 1.00", ylabel="MAAD (raw-probability attribution units)")
    save(fig, "02_primary_maad")

    fig, ax = plt.subplots(figsize=(6, 4), layout="constrained")
    final_groups = primary.set_index("test_row_index").group
    for row_id, frame in data.groupby("test_row_index"):
        color = COLORS[GROUPS.index(final_groups.loc[row_id])]
        ax.plot(frame.epsilon, frame.maad, marker="o", ms=3, alpha=.58, color=color)
    ax.set(xlabel="Epsilon", ylabel="MAAD (raw-probability attribution units)", xticks=EPSILONS)
    for name, color in zip(names, COLORS):
        ax.plot([], [], color=color, label=name)
    ax.legend(title="Group at epsilon 1.00", frameon=False)
    save(fig, "03_maad_trajectories")

    fig, axes = plt.subplots(2, 2, figsize=(9, 7), layout="constrained")
    for ax, metric, label in zip(axes.flat, METRICS[1:], LABELS[1:]):
        points(ax, metric)
        ax.set_ylabel(label + (" (raw attribution units)" if metric == "absolute_l1" else ""))
    fig.suptitle("Secondary metrics at epsilon 1.00")
    save(fig, "04_secondary_metrics")

    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    ordered = primary.sort_values(["group", "test_row_index"])
    for i, row in enumerate(ordered.itertuples(index=False)):
        color = COLORS[GROUPS.index(row.group)]
        ax.vlines(i, row.matched_seed_maad_min, row.matched_seed_maad_max, color=color, alpha=.6)
        ax.scatter(i, row.maad, c=color, s=19)
    ax.set(xticks=range(len(ordered)), xticklabels=ordered.test_row_index,
           xlabel="Test row ID", ylabel="MAAD (raw-probability attribution units)",
           title="Matched-seed range and seed-averaged attribution MAAD at epsilon 1.00")
    ax.tick_params(axis="x", labelrotation=75)
    save(fig, "05_matched_seed_variability")

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    for group, color, name in zip(GROUPS, COLORS, names):
        subset = primary.loc[primary.group.eq(group)]
        ax.scatter(subset.clean_threshold_margin, subset.maad, color=color, label=name)
    ax.set(xlabel="Clean calibrated probability minus 0.5",
           ylabel="MAAD (raw-probability attribution units)")
    ax.legend(frameon=False)
    save(fig, "06_margin_context")


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    verify_inputs()
    data, seeds = build_dataset()
    primary = data.loc[data.epsilon.eq(1.0)]
    effects = pd.DataFrame(contrast(primary, metric) for metric in METRICS)
    loo = pd.DataFrame({
        "removed_test_row_index": row.test_row_index, "removed_group": row.group,
        **contrast(primary.loc[primary.test_row_index.ne(row.test_row_index)], "maad"),
    } for row in primary.loc[primary.changed].itertuples(index=False))
    seed_effects = pd.DataFrame({
        "seed": seed, **contrast(frame, "matched_seed_maad"),
    } for seed, frame in seeds.loc[seeds.epsilon.eq(1.0)].groupby("seed"))
    OUTPUT.mkdir(parents=True, exist_ok=False)
    tables = {
        "observations": data, "descriptives": descriptions(data), "effects": effects,
        "leave_one_out": loo, "matched_seed_maad": seeds, "matched_seed_effects": seed_effects,
    }
    for name, frame in tables.items():
        frame.to_csv(OUTPUT / f"{name}.csv", index=False, na_rep="NA", lineterminator="\n")
    figures(data, primary, OUTPUT)
    manifest = {
        "analysis_version": 1, "script_sha256": digest(Path(__file__)),
        "command": ".venv/Scripts/python.exe -B scripts/analyze_paired_shap_conservative_v2.py",
        "python": sys.version,
        "packages": {p: version(p) for p in ("numpy", "pandas", "scipy", "matplotlib")},
        "inputs": {str((SOURCE / k).relative_to(ROOT)): v for k, v in HASHES.items()},
        "feature_order_reference": {
            "path": str(BACKGROUND.relative_to(ROOT)),
            "sha256": BACKGROUND_SHA,
        },
        "comparison_tolerances": {"atol": ATOL, "rtol": RTOL},
        "output_sha256": {p.name: digest(p) for p in sorted(OUTPUT.iterdir())},
    }
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(effects.to_string(index=False))
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
