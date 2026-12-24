"""Phase 5 revision 2: unavailable contrasts and publication figures."""

import argparse
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

if __package__:
    from . import analyze_paired_shap_conservative_v2 as original
else:
    import analyze_paired_shap_conservative_v2 as original

DEFAULT_OUTPUT = original.ARTIFACTS / "cic2017_phase5_exploratory_analysis_v2"
GROUP_LABELS = ("Unchanged", "Changed, detected", "Crossed threshold")


def contrast(frame, metric):
    evaded, detected = (
        frame.loc[frame.group.eq(group), metric].dropna()
        for group in (original.GROUPS[2], original.GROUPS[1])
    )
    if not evaded.empty and not detected.empty:
        return original.contrast(frame, metric)
    return {
        "metric": metric, "n_evaded": len(evaded), "n_changed_non_evaded": len(detected),
        "evaded_median": evaded.median() if len(evaded) else np.nan,
        "changed_non_evaded_median": detected.median() if len(detected) else np.nan,
        "median_difference": np.nan, "pairs": 0, "greater": 0, "smaller": 0, "ties": 0,
        "cliffs_delta": np.nan,
    }


def output_path(path):
    resolved = path.resolve()
    protected = (original.ROOT / "data", original.ROOT / "artifacts", original.ROOT / ".git")
    if (any(resolved.is_relative_to(p.resolve()) for p in protected)
            and resolved.parent != original.ARTIFACTS.resolve()):
        raise ValueError("Output must be outside research inputs or a direct analysis sibling")
    if resolved.exists():
        raise FileExistsError(f"Refusing to overwrite {resolved}")
    return resolved


def publication_figures(primary, output):
    plt.switch_backend("Agg")
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    legend = [
        Line2D([], [], color=color, marker="o", linestyle="none", label=label)
        for color, label in zip(original.COLORS, GROUP_LABELS)
    ]
    groups = {g: (label, color) for g, label, color in
              zip(original.GROUPS, GROUP_LABELS, original.COLORS)}
    fig, ax = plt.subplots(figsize=(6.8, 4.7), layout="constrained")
    # The 13 unchanged rows all have zero MAAD and zero matched-seed ranges.
    changed = primary.loc[primary.changed].sort_values(["group", "test_row_index"])
    for y, row in enumerate(changed.itertuples(index=False)):
        _, color = groups[row.group]
        ax.hlines(y, row.matched_seed_maad_min, row.matched_seed_maad_max, color=color, lw=1)
        ax.vlines(
            [row.matched_seed_maad_min, row.matched_seed_maad_max], y - .15, y + .15,
            color=color, lw=.8,
        )
        ax.scatter(row.maad, y, color=color, marker="D", s=11, zorder=3)
    ax.set(
        yticks=range(len(changed)), yticklabels=changed.test_row_index, ylabel="Test row ID",
        xlabel="MAAD (raw-probability attribution units)",
        title="Matched-seed ranges for 11 changed flows at ε = 1.00",
    )
    ax.invert_yaxis()
    ax.axhline(6.5, color="#ddd", lw=.8)
    ax.legend(handles=legend[1:], frameon=False, loc="lower right")
    fig.savefig(output / "05_matched_seed_variability.pdf",
                metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.8, 3.6), layout="constrained")
    for (margin, maad), frame in primary.groupby(["clean_threshold_margin", "maad"]):
        color = groups[frame.group.iloc[0]][1]
        ax.scatter(margin, maad, color=color, s=23)
        if len(frame) > 1:
            ax.annotate(f"×{len(frame)}", (margin, maad), xytext=(4, 5),
                        textcoords="offset points", fontsize=8)
    ax.set(xlabel="Clean calibrated probability minus 0.5",
           ylabel="MAAD (raw-probability attribution units)", title="Pilot flows at ε = 1.00")
    ax.legend(handles=legend, frameon=False)
    fig.savefig(output / "06_margin_context.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    output = output_path(args.output_dir)
    original.verify_inputs()
    data, seeds = original.build_dataset()
    primary = data.loc[data.epsilon.eq(1.0)]
    tables = {
        "observations": data,
        "descriptives": original.descriptions(data),
        "effects": pd.DataFrame(contrast(primary, metric) for metric in original.METRICS),
        "leave_one_out": pd.DataFrame({
            "removed_test_row_index": row.test_row_index, "removed_group": row.group,
            **contrast(primary.loc[primary.test_row_index.ne(row.test_row_index)], "maad"),
        } for row in primary.loc[primary.changed].itertuples(index=False)),
        "matched_seed_maad": seeds,
        "matched_seed_effects": pd.DataFrame({
            "seed": seed, **contrast(frame, "matched_seed_maad"),
        } for seed, frame in seeds.loc[seeds.epsilon.eq(1.0)].groupby("seed")),
    }
    original_manifest = original.OUTPUT / "manifest.json"
    recorded = json.loads(original_manifest.read_text(encoding="utf-8"))
    if original.digest(Path(original.__file__)) != recorded["script_sha256"]:
        raise ValueError("Original analysis source does not match the v1 manifest")
    output.mkdir(parents=True, exist_ok=False)
    for name, frame in tables.items():
        file = f"{name}.csv"
        path = output / file
        frame.to_csv(path, index=False, na_rep="NA", lineterminator="\n")
        if original.digest(path) != recorded["output_sha256"][file]:
            raise ValueError(f"Revision 2 changed the v1 numerical output: {file}")
    publication_figures(primary, output)
    manifest = {
        "analysis_version": 2, "script_sha256": original.digest(Path(__file__)),
        "original_script_sha256": recorded["script_sha256"],
        "original_manifest_sha256": original.digest(original_manifest),
        "inputs": recorded["inputs"], "feature_order_reference": recorded["feature_order_reference"],
        "comparison_tolerances": recorded["comparison_tolerances"],
        "python": sys.version, "arguments": sys.argv,
        "packages": {p: version(p) for p in ("numpy", "pandas", "scipy", "matplotlib")},
        "output_sha256": {p.name: original.digest(p) for p in sorted(output.iterdir())},
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Six CSVs match v1 byte for byte. Wrote {output}")


if __name__ == "__main__":
    main()
