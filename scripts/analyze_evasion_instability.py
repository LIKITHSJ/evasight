#!/usr/bin/env python3
"""Exploratory evaded-vs-non-evaded SHAP instability analysis.

Run from the Evasight repository root:
    python scripts/analyze_evasion_instability.py

The script reads the already-generated paired observation CSV. It does not
recompute SHAP values or modify source experiment artifacts.
"""

from __future__ import annotations

import argparse
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_INPUT = Path(
    "artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot/"
    "cic2017_mlp_paired_shap_by_observation.csv"
)
DEFAULT_OUTPUT = Path(
    "artifacts/mlp_full_explanations/cic2017_mlp_attack_pilot/"
    "evasion_vs_non_evasion_analysis"
)

# Every SHAP-derived value below is transformed so larger = more instability.
SHAP_METRICS = {
    "cosine_distance": ("1 - cosine_similarity", lambda d: 1.0 - d["cosine_similarity"]),
    "relative_l1_change": ("relative L1 attribution change", lambda d: d["relative_l1_change"]),
    "importance_rank_disruption": (
        "1 - absolute-importance Spearman",
        lambda d: 1.0 - d["absolute_importance_spearman"],
    ),
    "top_10_disagreement": ("1 - top-10 Jaccard", lambda d: 1.0 - d["top_10_jaccard"]),
    "top_20_disagreement": ("1 - top-20 Jaccard", lambda d: 1.0 - d["top_20_jaccard"]),
    "mean_absolute_attribution_change": (
        "mean absolute attribution change",
        lambda d: d["mean_absolute_attribution_change"],
    ),
    "sign_change_fraction": (
        "fraction of features changing SHAP sign",
        lambda d: d["fraction_of_features_with_sign_change"],
    ),
}

# Included as a model-output comparator, not as a SHAP instability metric.
OUTCOME_METRIC = {
    "calibrated_score_drop": (
        "clean minus adversarial calibrated attack probability",
        lambda d: d["calibrated_score_drop"],
    )
}

REQUIRED_COLUMNS = {
    "test_row_index",
    "attack_category",
    "epsilon",
    "adversarial_calibrated_probability",
    "evaded",
    "cosine_similarity",
    "absolute_importance_spearman",
    "top_10_jaccard",
    "top_20_jaccard",
    "mean_absolute_attribution_change",
    "relative_l1_change",
    "fraction_of_features_with_sign_change",
    "calibrated_score_drop",
}


def parse_bool_column(series: pd.Series, column_name: str) -> pd.Series:
    """Parse CSV booleans robustly; fail on ambiguous values."""
    mapping = {
        "true": True,
        "false": False,
        "1": True,
        "0": False,
        "yes": True,
        "no": False,
    }
    converted = series.astype(str).str.strip().str.lower().map(mapping)
    if converted.isna().any():
        bad = series[converted.isna()].astype(str).unique().tolist()
        raise ValueError(f"Could not parse boolean column {column_name!r}: {bad}")
    return converted.astype(bool)


def cliffs_delta(evaded: np.ndarray, not_evaded: np.ndarray) -> float:
    """Cliff's delta: P(evaded > not-evaded) - P(evaded < not-evaded)."""
    a = np.asarray(evaded, dtype=float)
    b = np.asarray(not_evaded, dtype=float)
    comparisons = a[:, None] - b[None, :]
    return float((np.sum(comparisons > 0) - np.sum(comparisons < 0)) / comparisons.size)


def exact_permutation_cliffs_p(
    values: np.ndarray,
    evaded_mask: np.ndarray,
    observed_delta: float,
) -> tuple[float, int]:
    """Two-sided exact permutation p-value for Cliff's delta.

    Enumerates every allocation of the observed evader count among the 24
    observations. The null assumes exchangeability of the group labels.
    """
    values = np.asarray(values, dtype=float)
    mask = np.asarray(evaded_mask, dtype=bool)
    n = len(values)
    n_evaded = int(mask.sum())
    if n_evaded == 0 or n_evaded == n:
        return float("nan"), 0

    indices = range(n)
    total = 0
    extreme = 0
    tolerance = 1e-12
    all_indices = set(indices)

    for selected_tuple in itertools.combinations(indices, n_evaded):
        selected = set(selected_tuple)
        other = list(all_indices - selected)
        selected_list = list(selected_tuple)
        delta = cliffs_delta(values[selected_list], values[other])
        total += 1
        if abs(delta) >= abs(observed_delta) - tolerance:
            extreme += 1

    return extreme / total, total


def holm_adjust(p_values: list[float]) -> list[float]:
    """Holm family-wise adjusted p-values, preserving original order."""
    p = np.asarray(p_values, dtype=float)
    adjusted = np.full(p.shape, np.nan, dtype=float)
    valid_indices = np.flatnonzero(np.isfinite(p))
    if len(valid_indices) == 0:
        return adjusted.tolist()

    order = valid_indices[np.argsort(p[valid_indices])]
    m = len(order)
    running_max = 0.0
    for rank, idx in enumerate(order):
        candidate = (m - rank) * p[idx]
        running_max = max(running_max, candidate)
        adjusted[idx] = min(1.0, running_max)
    return adjusted.tolist()


def descriptive(values: np.ndarray) -> dict[str, float | int]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if len(values) == 0:
        return {"n": 0, "mean": np.nan, "median": np.nan, "sd": np.nan, "q1": np.nan, "q3": np.nan}
    return {
        "n": len(values),
        "mean": float(np.mean(values)),
        "median": float(np.median(values)),
        "sd": float(np.std(values, ddof=1)) if len(values) > 1 else np.nan,
        "q1": float(np.percentile(values, 25)),
        "q3": float(np.percentile(values, 75)),
    }


def validate_input(df: pd.DataFrame) -> list[str]:
    warnings: list[str] = []
    missing = sorted(REQUIRED_COLUMNS - set(df.columns))
    if missing:
        raise ValueError(f"Input CSV is missing required columns: {missing}")

    df["evaded"] = parse_bool_column(df["evaded"], "evaded")
    if "changed" in df.columns:
        df["changed"] = parse_bool_column(df["changed"], "changed")

    numeric_columns = [
        "test_row_index", "epsilon", "adversarial_calibrated_probability",
        "cosine_similarity", "absolute_importance_spearman", "top_10_jaccard",
        "top_20_jaccard", "mean_absolute_attribution_change", "relative_l1_change",
        "fraction_of_features_with_sign_change", "calibrated_score_drop",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="raise")
        if not np.isfinite(df[column].to_numpy(dtype=float)).all():
            raise ValueError(f"Non-finite values found in required numeric column {column!r}")

    # The experiment defines evasion as calibrated attack probability < 0.5.
    reconstructed = df["adversarial_calibrated_probability"] < 0.5
    mismatch = reconstructed != df["evaded"]
    if mismatch.any():
        raise ValueError(
            f"{int(mismatch.sum())} rows disagree with evaded=(calibrated probability < 0.5). "
            "Check the threshold and input artifact before analysis."
        )

    counts = df.groupby("epsilon").size()
    if not (counts == 24).all():
        warnings.append(f"Expected 24 rows per epsilon; observed counts: {counts.to_dict()}")

    duplicate_mask = df.duplicated(["epsilon", "test_row_index"], keep=False)
    if duplicate_mask.any():
        raise ValueError("Duplicate test_row_index values exist within an epsilon cohort.")

    epsilons = sorted(df["epsilon"].unique().tolist())
    reference_ids = None
    reference_categories = None
    for eps in epsilons:
        subset = df[df["epsilon"] == eps].sort_values("test_row_index")
        ids = subset["test_row_index"].tolist()
        cats = subset["attack_category"].astype(str).tolist()
        if reference_ids is None:
            reference_ids, reference_categories = ids, cats
        elif ids != reference_ids or cats != reference_categories:
            raise ValueError(
                "The paired cohort IDs/categories differ between epsilon values. "
                "Cannot safely compare per-budget groups."
            )

    # Check that evasion remains cumulative across increasing budgets.
    pivot = df.pivot(index="test_row_index", columns="epsilon", values="evaded")
    pivot = pivot.reindex(sorted(pivot.columns), axis=1)
    non_monotonic = (pivot.astype(int).diff(axis=1).fillna(0) < 0).any(axis=1)
    if non_monotonic.any():
        warnings.append(
            f"Evasion is not monotonic for test rows: {pivot.index[non_monotonic].tolist()}"
        )

    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Paired per-observation CSV")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT, help="Directory for analysis outputs")
    args = parser.parse_args()

    input_path = args.input.resolve()
    output_dir = args.output_dir.resolve()
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Paired observation CSV not found: {input_path}\n"
            "Run this script from the repository root, or pass --input with the correct path."
        )

    print(f"Reading: {input_path}")
    df = pd.read_csv(input_path)
    warnings = validate_input(df)
    output_dir.mkdir(parents=True, exist_ok=True)

    group_rows: list[dict] = []
    test_rows: list[dict] = []
    category_rows: list[dict] = []
    metric_definitions = {**SHAP_METRICS, **OUTCOME_METRIC}

    epsilons = sorted(df["epsilon"].unique().tolist())
    print("\nEVASION COUNTS")
    for eps in epsilons:
        budget = df[df["epsilon"] == eps].copy()
        n_evaded = int(budget["evaded"].sum())
        n_non = int((~budget["evaded"]).sum())
        print(f"epsilon={eps:g}: evaded={n_evaded}, non-evaded={n_non}, total={len(budget)}")

        for category, cat_df in budget.groupby("attack_category", sort=True):
            category_rows.append({
                "epsilon": float(eps),
                "attack_category": str(category),
                "observations": len(cat_df),
                "evaded": int(cat_df["evaded"].sum()),
                "non_evaded": int((~cat_df["evaded"]).sum()),
                "evaded_test_row_indices": ";".join(
                    str(int(v)) for v in cat_df.loc[cat_df["evaded"], "test_row_index"].tolist()
                ),
            })

        for metric_name, (description, transform) in metric_definitions.items():
            budget[metric_name] = transform(budget)
            for group_value, group_label in [(True, "evaded"), (False, "non_evaded")]:
                vals = budget.loc[budget["evaded"] == group_value, metric_name].to_numpy(dtype=float)
                stats = descriptive(vals)
                group_rows.append({
                    "epsilon": float(eps),
                    "metric": metric_name,
                    "description": description,
                    "group": group_label,
                    **stats,
                })

            evaded_values = budget.loc[budget["evaded"], metric_name].to_numpy(dtype=float)
            non_values = budget.loc[~budget["evaded"], metric_name].to_numpy(dtype=float)
            if len(evaded_values) == 0 or len(non_values) == 0:
                test_rows.append({
                    "epsilon": float(eps),
                    "metric": metric_name,
                    "description": description,
                    "n_evaded": len(evaded_values),
                    "n_non_evaded": len(non_values),
                    "mean_evaded": float(np.mean(evaded_values)) if len(evaded_values) else np.nan,
                    "mean_non_evaded": float(np.mean(non_values)) if len(non_values) else np.nan,
                    "median_evaded": float(np.median(evaded_values)) if len(evaded_values) else np.nan,
                    "median_non_evaded": float(np.median(non_values)) if len(non_values) else np.nan,
                    "mean_difference_evaded_minus_non_evaded": np.nan,
                    "median_difference_evaded_minus_non_evaded": np.nan,
                    "cliffs_delta": np.nan,
                    "exact_permutation_p_two_sided": np.nan,
                    "permutations": 0,
                    "status": "not_testable_no_evaded_observations" if len(evaded_values) == 0 else "not_testable_no_non_evaded_observations",
                })
                continue

            values = budget[metric_name].to_numpy(dtype=float)
            evaded_mask = budget["evaded"].to_numpy(dtype=bool)
            delta = cliffs_delta(evaded_values, non_values)
            p_value, permutations = exact_permutation_cliffs_p(values, evaded_mask, delta)
            test_rows.append({
                "epsilon": float(eps),
                "metric": metric_name,
                "description": description,
                "n_evaded": len(evaded_values),
                "n_non_evaded": len(non_values),
                "mean_evaded": float(np.mean(evaded_values)),
                "mean_non_evaded": float(np.mean(non_values)),
                "median_evaded": float(np.median(evaded_values)),
                "median_non_evaded": float(np.median(non_values)),
                "mean_difference_evaded_minus_non_evaded": float(np.mean(evaded_values) - np.mean(non_values)),
                "median_difference_evaded_minus_non_evaded": float(np.median(evaded_values) - np.median(non_values)),
                "cliffs_delta": delta,
                "exact_permutation_p_two_sided": p_value,
                "permutations": permutations,
                "status": "tested_exploratory",
            })

    group_df = pd.DataFrame(group_rows)
    tests_df = pd.DataFrame(test_rows)

    # Adjust p-values across all testable metrics and all epsilon budgets.
    tests_df["holm_adjusted_p"] = holm_adjust(
        tests_df["exact_permutation_p_two_sided"].tolist()
    )
    tests_df["effect_direction"] = np.where(
        tests_df["cliffs_delta"] > 0,
        "evaded_higher",
        np.where(tests_df["cliffs_delta"] < 0, "evaded_lower", "no_pairwise_direction"),
    )

    group_path = output_dir / "evasion_instability_group_summary.csv"
    tests_path = output_dir / "evasion_instability_exact_tests.csv"
    categories_path = output_dir / "evasion_by_attack_category.csv"
    report_path = output_dir / "evasion_instability_report.md"

    group_df.to_csv(group_path, index=False)
    tests_df.to_csv(tests_path, index=False)
    pd.DataFrame(category_rows).to_csv(categories_path, index=False)

    lines = [
        "# Evasion-versus-non-evasion attribution-instability analysis",
        "",
        f"**Input:** `{input_path}`",
        f"**Rows:** {len(df)} across {len(epsilons)} epsilon budgets",
        "",
        "## Method",
        "",
        "For each epsilon independently, evaded observations are compared with non-evaded observations.",
        "SHAP metrics are oriented so larger values indicate greater instability: cosine distance, relative L1 change, rank disruption, top-k disagreement, mean absolute attribution change, and feature sign-change fraction.",
        "Calibrated score drop is reported separately as a model-output comparator.",
        "",
        "Effect size is Cliff's delta: positive values mean the evaded group tends to have larger values.",
        "Two-sided p-values come from exhaustive permutations of the evaded labels, preserving the observed group sizes.",
        "Holm correction is applied across all testable metric-by-epsilon comparisons.",
        "These are exploratory observational comparisons; the labels were produced by the attack search, not randomized.",
        "",
        "## Evasion counts",
        "",
        "| Epsilon | Evaded | Non-evaded |",
        "|---:|---:|---:|",
    ]
    for eps in epsilons:
        b = df[df["epsilon"] == eps]
        lines.append(f"| {eps:g} | {int(b['evaded'].sum())} | {int((~b['evaded']).sum())} |")

    lines += [
        "",
        "## Group comparisons",
        "",
        "| Epsilon | Metric | n evaded | n non-evaded | Median evaded | Median non-evaded | Cliff's delta | Exact p | Holm p |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in tests_df.iterrows():
        def fmt(value: float) -> str:
            return "—" if not np.isfinite(value) else f"{value:.4g}"
        lines.append(
            f"| {row['epsilon']:g} | {row['metric']} | {int(row['n_evaded'])} | "
            f"{int(row['n_non_evaded'])} | {fmt(row['median_evaded'])} | "
            f"{fmt(row['median_non_evaded'])} | {fmt(row['cliffs_delta'])} | "
            f"{fmt(row['exact_permutation_p_two_sided'])} | {fmt(row['holm_adjusted_p'])} |"
        )

    lines += [
        "",
        "## Interpretation safeguards",
        "",
        "- Epsilon 0.10 has no evaded observations, so no evaded-versus-non-evaded test is possible at that budget.",
        "- The number of evaders is very small at epsilon 0.25 and 0.50 (two each) and remains small at epsilon 1.00 (five). Effect sizes and p-values are therefore unstable and should be treated as pilot evidence only.",
        "- Budgets are cumulative versions of the same 24 observations. Results are reported separately; rows across epsilon must not be pooled as independent observations.",
        "- A positive association does not establish that SHAP instability predicts evasion. Predictive claims require a larger independent cohort and out-of-sample validation.",
        "",
        "## Warnings",
        "",
    ]
    if warnings:
        lines.extend([f"- {w}" for w in warnings])
    else:
        lines.append("- No structural validation warnings.")
    lines += [
        "",
        "## Output files",
        "",
        f"- `{group_path.name}`: group-wise descriptive statistics",
        f"- `{tests_path.name}`: effect sizes and exact permutation tests with Holm correction",
        f"- `{categories_path.name}`: evasion counts by attack category",
    ]
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\nANALYSIS COMPLETED")
    print(f"Group summaries: {group_path}")
    print(f"Exact tests:     {tests_path}")
    print(f"Category counts: {categories_path}")
    print(f"Report:          {report_path}")
    if warnings:
        print("\nWARNINGS:")
        for warning in warnings:
            print("-", warning)

    print("\nTOP EXPLORATORY SIGNALS (sorted by Holm-adjusted p-value)")
    display = tests_df[tests_df["status"] == "tested_exploratory"].sort_values("holm_adjusted_p")
    if display.empty:
        print("No epsilon had both evaded and non-evaded observations.")
    else:
        cols = ["epsilon", "metric", "n_evaded", "n_non_evaded", "cliffs_delta", "exact_permutation_p_two_sided", "holm_adjusted_p"]
        print(display[cols].to_string(index=False, float_format=lambda x: f"{x:.5g}"))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        raise SystemExit(f"ERROR: {exc}")
