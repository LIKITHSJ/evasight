import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_paper_agrees_with_the_saved_evidence():
    done = subprocess.run([sys.executable, "-B", "scripts/build_paper.py", "--check"], cwd=ROOT,
                          check=False, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_a_changed_number_is_caught():
    sys.path.insert(0, str(ROOT))
    from scripts import build_paper

    data, text = build_paper.load(), build_paper.PAPER.read_text(encoding="utf-8")
    assert build_paper.fill(text, build_paper.tables(data)) == text
    data["gain1"]["xgb_unsw"]["benign"]["+instability"] = (0.95, 0.2, 0.04, 0.01, 0.07)
    assert build_paper.fill(text, build_paper.tables(data)) != text
    try:
        list(build_paper.claims(data))
    except AssertionError:
        return
    raise AssertionError("a clear gain must contradict the paper")
