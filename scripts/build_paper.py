"""Build paper/evasight_paper.md from the saved evidence.

python scripts/build_paper.py           write tables and figures, check the numbers in the text
python scripts/build_paper.py --check   change nothing, fail if a table or number disagrees
python scripts/build_paper.py --export  also write Word and PDF (needs pandoc and Edge or Chrome)
"""

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper/evasight_paper.md"
RESULTS = ROOT / "results/instability"
PILOT = ROOT / "artifacts/mlp_full_explanations/cic2017_phase5_exploratory_analysis_v2/observations.csv"
PILOT_SHA256 = "1c0da74fe0bf2f583d96fc6fa735ec419061a835eaf3778ee46171d84c5b19d4"
XGB, MLP = ("xgb_unsw", "xgb_unsw40_s1", "xgb_unsw40_s2"), ("mlp_unsw_s0", "mlp_unsw_s1", "mlp_unsw_s2")
CIC = ("xgb_improved", "xgb_cic2018_improved")
NAME = {tag: f"{kind}, seed {i}" for kind, tags in (("XGBoost", XGB), ("MLP", MLP)) for i, tag in enumerate(tags)}
SPLIT = {"xgb_improved": ("CIC-IDS2017", "1,270,642 / 267,435"), "xgb_cic2018_improved": ("CSE-CIC-IDS2018", "5,607,932 / 1,167,746")}
PAIRS = {"evaded vs benign": "benign", "missed (never attacked) vs benign": "control", "evaded vs missed": "missed"}


def parse_gains(path):
    """check_gain.py output -> {tag: {pair: {inputs: (auc, tpr, gain, low, high)}}} plus group counts."""
    found, tag, pair = {}, None, None
    number = r"([+-]?\d+\.\d+)"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("====="):
            tag = line.split()[1]
            found[tag] = {}
        elif match := re.match(r"(.+): (\d+) vs (\d+) flows, (\d+) and (\d+) distinct groups", line):
            pair = PAIRS[match[1]]
            found[tag][pair] = {"flows": int(match[2]), "groups": int(match[4])}
        elif match := re.match(rf"  (score\+jitter|\+instability|\+SHAP size|\+raw features)\s+AUC {number}  TPR@1%FPR {number}"
                               rf"(?:  gain {number} \[{number}, {number}\])?", line):
            found[tag][pair][match[1]] = tuple(float(x) if x else None for x in match.groups()[1:])
    return found


def load():
    data = {"gain05": parse_gains(RESULTS / "thr0.5/check_gain.txt"), "gain1": parse_gains(RESULTS / "fpr1/check_gain.txt"),
            "rerun": parse_gains(ROOT / "results/instability_replay/fpr1.txt"),
            "ties": parse_gains(ROOT / "results/instability_replay/tiesafe.txt")}
    data["detectors"] = json.loads((ROOT / "docs/audit/phase10j_detectors.json").read_text())
    data["shap"] = json.loads((ROOT / "docs/audit/phase10e_shap_qualification.json").read_text())["results"]
    for key, folder in (("run05", "thr0.5"), ("run1", "fpr1")):
        data[key] = {path.stem: json.loads(path.read_text()) for path in (RESULTS / folder).glob("*.json")}
    return data


def signed(value):
    """Three decimals, halves away from zero as in paper/06_instability.md, and no signed zero."""
    text = f"{Decimal(str(value)).quantize(Decimal('0.001'), ROUND_HALF_UP):+f}"
    return "0.000" if float(text) == 0 else text


def gain(row):
    value, low, high = row[2:]
    return f"{signed(value)} ({signed(low)} to {signed(high)})"


def table(header, rows):
    lines = [header, ["---"] + ["---:"] * (len(header) - 1), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def tables(d):
    rows = []
    for tag in (*CIC, *XGB, *MLP):
        m = d["detectors"][tag]
        dataset, split = SPLIT.get(tag, ("UNSW-NB15", "85,649 / 14,981"))
        rows.append([dataset, NAME.get(tag, "XGBoost"), f"{split} / {m['test_rows']:,}", str(m["features"]),
                     f"{m['roc_auc']:.4f}", f"{m['false_positive_rate']:.{3 if tag in CIC else 1}%}", f"{m['recall']:.{2 if tag in CIC else 1}%}"])
    out = {"detectors": table(["Dataset", "Detector", "Train / validation / test rows", "Features", "AUC", "FPR", "Recall"], rows)}
    rows = []
    for tag in XGB:
        p = d["run05"][tag]["primary_evaded_vs_benign"]
        low, high = p["gain_over_score_jitter_ci"]
        rows.append([NAME[tag], f"{p['n_pos']:,}", f"{p['auc']['score_jitter']:.3f}", f"{p['auc']['score_jitter_shap']:.3f}",
                     f"{p['gain_over_score_jitter']:+.3f} ({low:+.3f} to {high:+.3f})"])
    out["first"] = table(["Model", "Evaded flows", "AUC, margin and jitter", "AUC, with instability", "Gain (95% interval)"], rows)
    g = d["gain05"]
    out["grouped"] = table(["Comparison", "Added input", *(f"Seed {i}" for i in range(3))], [
        [label, added, *(gain(g[tag][pair][key]) for tag in XGB)] for label, added, pair, key in (
            ("Evaded vs benign", "instability", "benign", "+instability"),
            ("Missed vs benign (control)", "instability", "control", "+instability"),
            ("Evaded vs missed", "instability", "missed", "+instability"),
            ("Evaded vs benign", "size of SHAP values", "benign", "+SHAP size"),
            ("Evaded vs benign", "input features", "benign", "+raw features"))])
    g, rows = d["gain1"], []
    for tag in (*XGB, *MLP):
        c = d["run1"][tag]["counts"]
        rows.append([NAME[tag], f"{c['evaded']:,} ({c['evaded'] / c['detected']:.1%})", f"{g[tag]['benign']['groups']:,}",
                     f"{g[tag]['benign']['score+jitter'][0]:.3f}", *(gain(g[tag][pair]["+instability"]) for pair in ("benign", "missed", "control"))])
    out["main"] = table(["Model", "Evaded (share of detected)", "Groups of evaded flows", "AUC, margin and jitter", "Gain, evaded vs benign",
                         "Gain, evaded vs missed", "Gain, control"], rows)
    return out


def span(values, form):
    values = list(values)
    return format(min(values), form), format(max(values), form)


def claims(d):
    """Sentences the paper must contain, built from the evidence. Each also asserts what it says."""
    g05, g1, run05, run1, det = d["gain05"], d["gain1"], d["run05"], d["run1"], d["detectors"]
    unsw = (*XGB, *MLP)
    first = [run05[t]["primary_evaded_vs_benign"] for t in XGB]
    assert all(p["gain_over_score_jitter_ci"][0] > 0 for p in first)
    main = [g1[t]["benign"]["+instability"] for t in unsw]
    assert all(row[3] <= 0 <= row[4] for row in main), "main measure"
    assert all(row[3] <= 0 <= row[4] for row in (g1[t]["missed"]["+instability"] for t in unsw))
    assert sum(g05[t]["benign"]["+instability"][3] <= 0 for t in XGB) == 2
    assert sum(g05[t]["missed"]["+instability"][3] > 0 for t in unsw) == 3
    size = [g1[t]["benign"]["+SHAP size"] for t in XGB], [g1[t]["missed"]["+SHAP size"] for t in XGB]
    assert all(row[3] > 0 for rows in size for row in rows)
    assert all(g1[t]["benign"]["+SHAP size"][3] <= 0 for t in MLP)
    assert all(g05[t]["benign"]["score+jitter"][0] > 0.999 and g05[t]["benign"]["+instability"][3] <= 0 for t in CIC)
    assert all(row[2] <= 0 or row[3] <= 0 for row in (d["ties"][t]["benign"]["+instability"] for t in unsw))
    assert all(d["rerun"][t]["benign"]["+instability"][3] <= 0 for t in unsw)
    same = [t for t in unsw if d["rerun"][t]["benign"]["+instability"][2:] == g1[t]["benign"]["+instability"][2:]]
    assert len(same) == 4
    moved = [f"{signed(g1[t]['benign']['+instability'][2])} to {signed(d['rerun'][t]['benign']['+instability'][2])}" for t in unsw if t not in same]
    assert all(run05[t]["matched_vs_benign"]["shap_l1_rel"]["auc"] > 0.5 for t in CIC)
    assert all(f"{run05[t]['drift']['matched_on_margin_change']['auc']:.2f}" == "0.48" for t in XGB)

    low, high = span((p["gain_over_score_jitter"] for p in first), ".3f")
    yield f"AUC rose by {low} to {high} for three XGBoost models"
    yield "was {}, {} and {}, where 0.5".format(*(f"{run05[t]['matched_vs_benign']['shap_l1_rel']['auc']:.2f}" for t in XGB))
    yield f"The {run05[XGB[0]]['counts']['evaded']:,} evaded flows of seed 0 fall into only {g05[XGB[0]]['benign']['groups']} groups"
    yield "fell to {}, {} and {}, and two".format(*(f"{signed(g05[t]['benign']['+instability'][2])}" for t in XGB)).replace("+", "")
    low, high = span((run1[t]["test_fpr"] for t in unsw), ".1%")
    yield f"gives {low} to {high} on the test set"
    low, high = span((run1[t]["counts"]["evaded"] for t in unsw), ",")
    yield f"{low} to {high} per model"
    yield "(AUC {} to {}), so little".format(*span((g1[t]["benign"]["score+jitter"][0] for t in MLP), ".3f"))
    yield "(AUC {} to {}), but the intervals".format(*span((g1[t]["benign"]["score+jitter"][0] for t in XGB), ".2f"))
    raw = span((g1[t]["benign"]["+raw features"][1] for t in XGB), ".0%")
    base = span((g1[t]["benign"]["score+jitter"][1] for t in XGB), ".0%")
    yield "finds {} to {} of the flows that evade XGBoost, against {} to {}".format(*raw, *base)
    yield "The two MLP results rest on {} and {} groups".format(*(g05[t]["benign"]["groups"] for t in MLP[:2]))
    yield "where {} to {} times as many".format(*span((run1[t]["counts"]["evaded"] / run05[t]["counts"]["evaded"] for t in MLP), ".0f"))
    yield "gain against benign flows is {} to {} and against missed attacks {} to {}".format(
        *(signed(pick(r[2] for r in rows)) for rows in size for pick in (min, max)))
    yield "only {} and {} flows evade".format(*(run05[t]["counts"]["evaded"] for t in CIC))
    yield "correlation {} to {} at a threshold of 0.5".format(*span((r["drift"]["spearman_drift_margin_change"] for r in run05.values()), ".2f"))
    yield f"from {moved[0]} and from {moved[1]}"
    fprs = span((det[t]["false_positive_rate"] for t in unsw), ".0%")
    yield "detectors flag {} to {} of benign flows".format(*fprs)
    s = [d["shap"][k]["measured"] for k in ("cic2017-xgb-study", "cic2018-xgb-study", "unsw-xgb-study")]
    yield f"within {max(m['completeness_max'] for m in s):.1e}".replace("e-0", "e-") + ", and agree with a separate calculation within " + f"{max(m['independent_max'] for m in s):.1e}".replace("e-0", "e-")
    yield "for {:.1%} (CIC-IDS2017), {:.0%} (CSE-CIC-IDS2018) and {:.1%} (UNSW-NB15)".format(*(m["fidelity_share"] for m in s))


def pilot():
    if not PILOT.exists():
        return None
    if hashlib.sha256(PILOT.read_bytes()).hexdigest() != PILOT_SHA256:
        raise SystemExit("The pilot observations do not match their recorded SHA-256")
    rows = [r for r in csv.DictReader(PILOT.open(encoding="utf-8")) if float(r["epsilon"]) == 1.0]
    return {name: [(float(r["clean_threshold_margin"]), float(r["maad"])) for r in rows if r["group"] == name]
            for name in ("evaded", "changed_non_evaded", "unchanged")}


def pilot_claims(groups):
    from statistics import median
    evaded, others = groups["evaded"], groups["changed_non_evaded"]
    assert (len(evaded), len(others), len(groups["unchanged"])) == (4, 7, 13)
    assert min(y for _, y in evaded) > max(y for _, y in others)
    yield f"was {median(y for _, y in evaded):.4f} against {median(y for _, y in others):.4f}"
    yield f"each started {evaded[0][0]:.2f} above the threshold"
    yield "started {} to {} above it".format(*span((x for x, _ in others), ".2f"))


def figures(d, groups, ieee=False):
    """With ieee, draw at the width of one IEEE column in 8 pt Times New Roman."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "svg.hashsalt": "evasight", "font.family": "DejaVu Sans"})
    if ieee:
        plt.rcParams.update({"font.size": 8, "font.family": "Times New Roman"})
    blue, orange, grey = "#1f5fa8", "#c8560b", "#8a8a8a"
    fig, ax = plt.subplots(figsize=(3.45, 2.1) if ieee else (6.4, 3.1))
    for i, tag in enumerate((*XGB, *MLP)):
        p = d["run1"][tag]["primary_evaded_vs_benign"]
        naive = (p["gain_over_score_jitter"], *p["gain_over_score_jitter_ci"])
        grouped = d["gain1"][tag]["benign"]["+instability"][2:]
        for (value, low, high), shift, color, mark, label in ((naive, -0.15, orange, "s", "First analysis: flows treated as independent"),
                                                              (grouped, 0.15, blue, "o", "Main measure: near-copies grouped")):
            ax.errorbar(value, i + shift, xerr=[[value - low], [high - value]], color=color, marker=mark, ms=5,
                        capsize=2.5, lw=1.4, label=label if i == 0 else None)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(range(6), [NAME[t] for t in (*XGB, *MLP)])
    ax.invert_yaxis()
    ax.set_xlabel("Gain in AUC from adding explanation instability")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.4 if ieee else 0.45, 1.0), ncol=1 if ieee else 2, fontsize=8)
    save(fig, "fig1_gain" + "_ieee" * ieee)
    if groups is None:
        return
    fig, ax = plt.subplots(figsize=(3.45, 2.0) if ieee else (5.6, 3.1))
    for name, color, mark, label in (("unchanged", grey, "x", "Could not be changed (13)"),
                                     ("changed_non_evaded", blue, "o", "Changed, still detected (7)"),
                                     ("evaded", orange, "s", "Evaded (4)")):
        ax.scatter(*zip(*groups[name]), color=color, marker=mark, s=32, label=label, zorder=3)
    ax.set_xlabel("Starting score above the threshold of 0.5")
    ax.set_ylabel("Mean absolute change\nin SHAP values")
    ax.legend(frameon=False, fontsize=8)
    save(fig, "fig2_pilot" + "_ieee" * ieee)


def save(fig, name):
    fig.savefig(ROOT / f"paper/figures/{name}.png", dpi=300, bbox_inches="tight", metadata={"Software": None})


def fill(text, made):
    for name, body in made.items():
        pattern = rf"(<!-- table:{name} -->\n).*?(<!-- /table -->)"
        text, count = re.subn(pattern, lambda m, body=body: f"{m[1]}{body}\n\n{m[2]}", text, flags=re.DOTALL)
        assert count == 1, name
    return text


def export():
    pandoc = shutil.which("pandoc") or str(Path.home() / "anaconda3/Scripts/pandoc.exe")
    browsers = [shutil.which(n) for n in ("msedge", "google-chrome", "chromium")] + [
        "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    browser = next(b for b in browsers if b and Path(b).exists())
    folder, page = ROOT / "paper", ROOT / "paper/evasight_paper.html"
    title = PAPER.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
    subprocess.run([pandoc, PAPER.name, "-f", "gfm", "-t", "html5", "-s", "--self-contained", "--css", "paper.css",
                    "--metadata", f"pagetitle={title}", "--metadata", "lang=en", "-o", str(page)], cwd=folder, check=True)
    subprocess.run([pandoc, PAPER.name, "-f", "gfm", "-o", "evasight_paper.docx"], cwd=folder, check=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run([browser, "--headless", "--disable-gpu", f"--user-data-dir={profile}", "--no-pdf-header-footer",
                        f"--print-to-pdf={folder / 'evasight_paper.pdf'}", page.as_uri()], check=True, timeout=90, capture_output=True)
    page.unlink()


def main():
    data, groups = load(), pilot()
    old = PAPER.read_text(encoding="utf-8")
    text = fill(old, tables(data))
    needed = [*claims(data), *(pilot_claims(groups) if groups else ())]
    flat = " ".join(text.split())
    missing = [claim for claim in needed if claim not in flat]
    if missing:
        raise SystemExit("The text disagrees with the evidence. Expected:\n- " + "\n- ".join(missing))
    if "--check" in sys.argv:
        if text != old:
            raise SystemExit("A table is out of date. Run without --check.")
    else:
        PAPER.write_text(text, encoding="utf-8", newline="\n")
        figures(data, groups)
        if "--export" in sys.argv:
            export()
    print(f"4 tables and {len(needed)} statements agree with the evidence." + ("" if groups else " Pilot data absent, so its statements were not checked."))


if __name__ == "__main__":
    main()
