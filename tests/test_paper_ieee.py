"""The IEEE layout must keep every number and reference of the checked paper."""

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
pytest.importorskip("matplotlib")
import build_ieee


def test_ieee_layout_keeps_the_numbers_and_references():
    text = (ROOT / "paper/evasight_paper.md").read_text(encoding="utf-8")
    xml = build_ieee.body(text)
    shown = re.sub(r"<[^>]+>", " ", xml).replace("−", "-")
    main = re.sub(r"<!--.*?-->|\[\d+\]|figures/\S+|\d(?:\.\d+)?e-\d+", " ", text.split("## References")[0])
    main = re.sub(r"(?m)^#+ [\d.]+ |^\d\. |\b(?:Table|Figure|Section) [\d.]+", " ", main)
    numbers = set(re.findall(r"\d[\d.,]*\d|\d", main))
    assert len(numbers) > 150
    assert not {n for n in numbers if n not in shown}
    assert xml.count('w:val="Reference"') == 12
    assert xml.count("<w:tbl>") == 5 and xml.count("<w:drawing>") == 2
    assert "**" not in shown
