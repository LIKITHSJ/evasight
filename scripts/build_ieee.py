"""Lay out paper/evasight_paper.md in the IEEE conference format (US Letter, two columns).

python scripts/build_ieee.py    writes paper/evasight_paper_ieee.docx, and the PDF if Microsoft Word is installed

The wording and numbers come from evasight_paper.md. Only the layout, the figure and table numbering style, and the
order and style of the references change. IEEE numbers references by first citation, so their numbers differ.
"""

import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).parent))
import build_paper as source

PAPER = source.ROOT / "paper"
OUT = PAPER / "evasight_paper_ieee.docx"
COLUMN, FULL = 5040, 10440  # 3.5 and 7.25 inches in twentieths of a point
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
SMALL = {"a", "an", "and", "as", "at", "for", "from", "in", "of", "on", "or", "the", "to", "with"}
WIDE = {1: (1500, 1500, 2640, 1000, 1000, 1200, 1600), 3: (2300, 1900, 2080, 2080, 2080),
        4: (1250, 1250, 1000, 1200, 1900, 1920, 1920)}
NARROW = {2: (1190, 670, 900, 880, 1400)}
# Keyed by the number in evasight_paper.md. main() checks that DOI, arXiv and web identifiers agree with it.
REFERENCES = {
    1: "F. Pierazzi, F. Pendlebury, J. Cortellazzi, and L. Cavallaro, “Intriguing properties of adversarial ML attacks in the problem space,” in *Proc. IEEE Symp. Secur. Privacy (SP)*, 2020, pp. 1332–1349, doi: 10.1109/SP40000.2020.00073.",
    2: "S. M. Lundberg and S.-I. Lee, “A unified approach to interpreting model predictions,” in *Proc. Adv. Neural Inf. Process. Syst.*, vol. 30, 2017, arXiv:1705.07874.",
    3: "M. T. Ribeiro, S. Singh, and C. Guestrin, “‘Why should I trust you?’ Explaining the predictions of any classifier,” in *Proc. ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining*, 2016, pp. 1135–1144, doi: 10.1145/2939672.2939778.",
    4: "L. Liu, G. Engelen, T. Lynar, D. Essam, and W. Joosen, “Error prevalence in NIDS datasets: A case study on CIC-IDS-2017 and CSE-CIC-IDS-2018,” in *Proc. IEEE Conf. Commun. Netw. Secur. (CNS)*, 2022, pp. 254–262, doi: 10.1109/CNS56114.2022.9947235.",
    5: "N. Moustafa and J. Slay, “UNSW-NB15: A comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set),” in *Proc. Mil. Commun. Inf. Syst. Conf. (MilCIS)*, 2015, pp. 1–6, doi: 10.1109/MilCIS.2015.7348942.",
    6: "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in *Proc. ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining*, 2016, pp. 785–794, doi: 10.1145/2939672.2939785.",
    7: "G. Fidel, R. Bitton, and A. Shabtai, “When explainability meets adversarial learning: Detecting adversarial examples using SHAP signatures,” in *Proc. Int. Joint Conf. Neural Netw. (IJCNN)*, 2020, pp. 1–8, doi: 10.1109/IJCNN48605.2020.9207637.",
    8: "E. M. Maseno, Y. Sun, and Z. Wang, “Detecting adversarial evasion in deep learning intrusion detection systems using explainable AI,” *Int. J. Inf. Secur.*, vol. 25, no. 4, 2026, Art. no. 125, doi: 10.1007/s10207-026-01299-x.",
    9: "J. Gopal and S. Chandanala, “SHAP stability of intrusion detectors under constraint-satisfying versus unconstrained feature-space adversarial perturbations,” manuscript under review, 2026. Code and results, release v2.0. [Online]. Available: https://github.com/SnigChan21/realistic-attacks-shap-ids",
    10: "C. Amisi Fataki and P. Kasengedia Motumbe, “How reliable are SHAP and LIME explanations for network intrusion detection? Stability, faithfulness and manipulability,” 2026, *arXiv:2612.24426*.",
    11: "M. Sarhan, S. Layeghy, and M. Portmann, “Feature analysis for machine learning-based IoT intrusion detection,” 2021, *arXiv:2108.12732*.",
    12: "S. M. Lundberg *et al.*, “From local explanations to global understanding with explainable AI for trees,” *Nature Mach. Intell.*, vol. 2, pp. 56–67, 2020, doi: 10.1038/s42256-019-0138-9.",
    13: "I. Homoliak, K. Malinka, and P. Hanacek, “ASNM datasets: A collection of network attacks for testing of adversarial classifiers and intrusion detectors,” *IEEE Access*, vol. 8, pp. 112427–112453, 2020, doi: 10.1109/ACCESS.2020.3001768.",
    14: "A. Venturi, G. Apruzzese, M. Andreolini, M. Colajanni, and M. Marchetti, “DReLAB - Deep REinforcement Learning Adversarial Botnet: A benchmark dataset for adversarial attacks against botnet intrusion detection systems,” *Data Brief*, vol. 34, 2021, Art. no. 106631, doi: 10.1016/j.dib.2020.106631.",
}
IDENTIFIER = r"10\.\d{4,}/[\w.()-]*\w|arXiv:\d+\.\d+|https://\S*\w"


def run(text, props=""):
    return f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>' if text else ""


def inline(text, props=""):
    """Markdown emphasis and code. IEEE body text uses italics, not bold, for emphasis."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|\*.+?\*|`.+?`)", text):
        if part.startswith("`"):
            out.append(run(part.strip("`"), '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="17"/>' + props))
        elif part.startswith("*"):
            out.append(run(part.strip("*"), props + "<w:i/>"))
        else:
            out.append(run(part, props))
    return "".join(out)


def par(style, content, extra=""):
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/>{extra}</w:pPr>{content}</w:p>'


def title_case(text):
    words = text.split()
    return " ".join(w if i and w in SMALL else "-".join(x[0].upper() + x[1:] for x in w.split("-")) for i, w in enumerate(words))


def polish(text, order):
    """Curly quotes, minus signs, and IEEE forms of citations and cross-references."""
    text = re.sub(r"\[(\d+)\]", lambda m: f"[{order.index(int(m[1])) + 1}]", text)
    text = re.sub(r"Section (\d+)\.(\d+)", lambda m: f"Section\u00a0{ROMAN[int(m[1])]}-{chr(64 + int(m[2]))}", text)
    text = re.sub(r"\bTable (\d)", lambda m: f"Table\u00a0{ROMAN[int(m[1])]}", text)
    text = re.sub(r"\bFigure (\d)", "Fig.\u00a0\\1", text)
    text = re.sub(r"(?<![\w.])-(?=\d)", "−", text)
    text = re.sub(r"(\d(?:\.\d+)?)e-(\d+)", lambda m: f"{m[1]} × 10^{m[2]}^", text)
    return re.sub(r'(^|[\s(])"', r"\1“", text).replace('"', "”").replace("'", "’")


def exponents(xml):
    return re.sub(r"10\^(\d+)\^", r'10</w:t></w:r><w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>−\1</w:t></w:r>'
                  r'<w:r><w:t xml:space="preserve">', xml)


def cell(content, width, borders="", span=1, align="center", style="TableText"):
    merged = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
    return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{merged}<w:tcBorders>{borders}</w:tcBorders><w:vAlign w:val="center"/></w:tcPr>'
            + "".join(par(style, c, f'<w:jc w:val="{align}"/>') for c in content) + "</w:tc>")


def table(number, caption, rows, note):
    wide = number in WIDE
    widths = WIDE[number] if wide else NARROW[number]
    total = sum(widths)
    assert total == (FULL if wide else COLUMN) and len(widths) == len(rows[0])
    line = '<w:{} w:val="single" w:sz="{}" w:space="0" w:color="auto"/>'
    body = f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{cell([run(f"Table {ROMAN[number]}. {caption}", "<w:smallCaps/>")], total, span=len(widths), style="TableHead")}</w:tr>'
    for i, row in enumerate(rows):
        edges = (line.format("top", 8) if i == 0 else "") + (line.format("bottom", 4 if i == 0 else 8) if i in (0, len(rows) - 1) else "")
        cells = []
        for j, value in enumerate(row):
            parts = value.replace(" (", "\n(").split("\n") if not wide and i and j == len(row) - 1 else [value]
            cells.append(cell([run(p, "<w:b/>" if i == 0 else "") for p in parts], widths[j], edges, align="left" if j == 0 else "center"))
        body += f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(cells)}</w:tr>'
    if note:
        body += f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{cell([run(note)], total, span=len(widths), align="left")}</w:tr>'
    place = ('<w:tblpPr w:leftFromText="0" w:rightFromText="0" w:topFromText="0" w:bottomFromText="200" w:vertAnchor="margin" '
             'w:horzAnchor="margin" w:tblpXSpec="center" w:tblpYSpec="top"/><w:tblOverlap w:val="never"/>') if wide else ""
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    xml = (f'<w:tbl><w:tblPr>{place}<w:tblW w:w="{total}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="40" w:type="dxa"/>'
           f'<w:right w:w="40" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{body}</w:tbl>')
    return xml if wide else par("Gap", "") + xml + par("Gap", "")


def picture(number, name, alt):
    data = (PAPER / f"figures/{name}").read_bytes()
    width, height = (int.from_bytes(data[k:k + 4], "big") for k in (16, 20))
    x = int(3.45 * 914400)
    y = x * height // width
    a = "http://schemas.openxmlformats.org/drawingml/2006"
    return (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{x}" cy="{y}"/><wp:docPr id="{number}" name="Figure {number}" '
            f'descr="{escape(alt)}"/><a:graphic xmlns:a="{a}/main"><a:graphicData uri="{a}/picture"><pic:pic xmlns:pic="{a}/picture"><pic:nvPicPr>'
            f'<pic:cNvPr id="{number}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId{number + 10}"/><a:stretch><a:fillRect/></a:stretch>'
            f'</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{x}" cy="{y}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')


def section(columns, wrap):
    xml = ('<w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1080" w:right="900" w:bottom="1440" w:left="900" '
           f'w:header="720" w:footer="720" w:gutter="0"/><w:cols w:num="{columns}" w:space="360"/></w:sectPr>')
    return f'<w:p><w:pPr><w:pStyle w:val="Gap"/>{xml}</w:pPr></w:p>' if wrap else xml


def authors():
    block = ["[Author name]", "*[Department]*", "*[College or organisation]*", "[City, Country]", "[Email or ORCID]"]
    cells = "".join(cell([inline(line) for line in block], FULL // 2, style="Author") for _ in range(2))
    blank = par("Gap", "")
    return f'<w:tbl><w:tblPr><w:tblW w:w="{FULL}" w:type="dxa"/><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>{f"""<w:gridCol w:w="{FULL // 2}"/>""" * 2}</w:tblGrid><w:tr>{cells}</w:tr></w:tbl>{blank}'


def body(text):
    main, listed = text.split("## References")
    order = []
    for n in re.findall(r"\[(\d+)\]", main):
        if int(n) not in order:
            order.append(int(n))
    entries = dict(re.findall(r"^\[(\d+)\] (.+)$", listed, re.MULTILINE))
    assert sorted(order) == sorted(map(int, entries)) == sorted(REFERENCES), "a reference is missing or never cited"
    for n, entry in entries.items():
        assert re.findall(IDENTIFIER, entry) == re.findall(IDENTIFIER, REFERENCES[int(n)]), f"reference {n}"
    blocks = [b for b in re.split(r"\n\s*\n", polish(re.sub(r"<!--.*?-->", "\n\n", main), order)) if b.strip()]
    out, pending, part = [], None, None
    for block in blocks:
        block = re.sub(r"[ \n]+", " ", block).strip() if not re.match(r"\||\d\. |- ", block) else block.strip()
        if block.startswith("# "):
            out += [par("PaperTitle", run(block[2:])), authors(), section(1, True)]
        elif block.startswith("**Authors") or block == "## Abstract":
            part = "abstract"
        elif block.startswith("**Keywords:**"):
            out.append(par("Keywords", run("Keywords—", "<w:i/>") + run(block.split("** ")[1])))
        elif match := re.match(r"## (?:(\d+)\. )?(.+)", block):
            part = "body"
            out.append(par("Heading1", run((f"{ROMAN[int(match[1])]}. " if match[1] else "") + title_case(match[2]), "<w:smallCaps/>")))
        elif match := re.match(r"### \d+\.(\d+) (.+)", block):
            out.append(par("Heading2", run(f"{chr(64 + int(match[1]))}. {title_case(match[2])}")))
        elif part == "abstract":
            out.append(par("Abstract", run("Abstract—", "<w:i/>") + run(block)))
        elif match := re.match(r"\*\*Table\u00a0(\w+)\. (.+)\*\*$", block):
            caption, _, note = match[2].partition(". ")
            pending = [ROMAN.index(match[1]), caption.rstrip("."), None, note]
        elif block.startswith("|"):
            rows = [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines()]
            pending[2] = [rows[0], *([row[0].replace(", seed ", ", seed\u00a0"), *row[1:]] for row in rows[2:])]
            if pending[0] == 1:
                continue
            out.append(table(*pending))
        elif pending and pending[0] == 1 and block.startswith("*False"):
            out.append(table(*pending[:3], block.strip("*")))
        elif match := re.match(r"!\[(.+)\]\(figures/(fig(\d)\w+)\.png\)", block):
            out.append(par("Figure", picture(int(match[3]), f"{match[2]}_ieee.png", match[1])))
        elif match := re.match(r"\*\*(Fig\.\u00a0\d\.) (.+)\*\*$", block):
            out.append(par("FigureCaption", run(f"{match[1]} {match[2]}")))
        elif re.match(r"\d\. |- ", block):
            items = re.split(r"\n(?=\d\. |- )", block)
            for item in items:
                mark, _, rest = re.sub(r"[ \n]+", " ", item).partition(" ")
                out.append(par("Item", run("•" if mark == "-" else mark.replace(".", ")")) + "<w:r><w:tab/></w:r>" + inline(rest),
                               '<w:spacing w:after="100" w:line="228" w:lineRule="auto"/>' if item is items[-1] else ""))
        else:
            out.append(par("BodyText", inline(block), "<w:keepNext/>" if block.endswith(":") else ""))
    out.append(par("Heading1", run("References", "<w:smallCaps/>")))
    out += [par("Reference", run(f"[{i}]") + "<w:r><w:tab/></w:r>" + inline(REFERENCES[n]), '<w:suppressAutoHyphens/><w:jc w:val="left"/>' if "https" in REFERENCES[n] else "") for i, n in enumerate(order, 1)]
    return exponents("".join(out)) + section(2, True) + section(2, False)


def styles():
    font = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
    xml = (f'<w:docDefaults><w:rPrDefault><w:rPr>{font}<w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="en-GB"/></w:rPr></w:rPrDefault>'
           '<w:pPrDefault/></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>')
    tab = '<w:tabs><w:tab w:val="left" w:pos="{0}"/></w:tabs>'
    for key, name, ppr, rpr in (
        ("PaperTitle", "paper title", '<w:suppressAutoHyphens/><w:spacing w:before="0" w:after="200"/><w:jc w:val="center"/>', '<w:sz w:val="48"/>'),
        ("Author", "author", '<w:jc w:val="center"/>', '<w:sz w:val="20"/>'),
        ("Abstract", "abstract", '<w:spacing w:after="120"/><w:ind w:firstLine="274"/><w:jc w:val="both"/>', '<w:b/><w:sz w:val="18"/>'),
        ("Keywords", "key words", '<w:spacing w:after="120"/><w:ind w:firstLine="274"/><w:jc w:val="both"/>', '<w:b/><w:i/><w:sz w:val="18"/>'),
        ("Heading1", "heading 1", '<w:keepNext/><w:spacing w:before="160" w:after="80"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/>', ""),
        ("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="120" w:after="60"/><w:outlineLvl w:val="1"/>', "<w:i/>"),
        ("BodyText", "Body Text", '<w:widowControl/><w:spacing w:after="80" w:line="228" w:lineRule="auto"/><w:ind w:firstLine="288"/><w:jc w:val="both"/>', ""),
        ("Item", "list item", tab.format(576) + '<w:spacing w:after="40" w:line="228" w:lineRule="auto"/><w:ind w:left="576" w:hanging="288"/><w:jc w:val="both"/>', ""),
        ("Figure", "figure", '<w:keepNext/><w:spacing w:before="80" w:after="40"/><w:jc w:val="center"/>', ""),
        ("FigureCaption", "figure caption", '<w:keepLines/><w:spacing w:before="40" w:after="160"/><w:jc w:val="both"/>', '<w:sz w:val="16"/>'),
        ("TableHead", "table head", '<w:keepNext/><w:suppressAutoHyphens/><w:spacing w:after="80"/><w:jc w:val="center"/>', '<w:sz w:val="16"/>'),
        ("TableText", "table text", '<w:suppressAutoHyphens/><w:spacing w:before="10" w:after="10"/>', '<w:sz w:val="16"/>'),
        ("Gap", "gap", '<w:spacing w:line="120" w:lineRule="exact"/>', '<w:sz w:val="8"/>'),
        ("Reference", "references", tab.format(360) + '<w:spacing w:after="50" w:line="180" w:lineRule="exact"/><w:ind w:left="360" w:hanging="360"/><w:jc w:val="both"/>', '<w:sz w:val="16"/>')):
        xml += f'<w:style w:type="paragraph" w:styleId="{key}"><w:name w:val="{name}"/><w:basedOn w:val="Normal"/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>'
    return xml


def write(document, title):
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    rel, kind = "http://schemas.openxmlformats.org/officeDocument/2006/relationships", "application/vnd.openxmlformats-officedocument.wordprocessingml"
    package = "http://schemas.openxmlformats.org/package/2006"
    figures = {1: "fig1_gain_ieee.png", 2: "fig2_pilot_ieee.png"}
    links = f'<Relationship Id="rId1" Type="{rel}/styles" Target="styles.xml"/><Relationship Id="rId2" Type="{rel}/settings" Target="settings.xml"/>' + "".join(
        f'<Relationship Id="rId{n + 10}" Type="{rel}/image" Target="media/{name}"/>' for n, name in figures.items())
    files = {
        "[Content_Types].xml": f'<Types xmlns="{package}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        f'<Default Extension="png" ContentType="image/png"/><Override PartName="/word/document.xml" ContentType="{kind}.document.main+xml"/>'
        f'<Override PartName="/word/styles.xml" ContentType="{kind}.styles+xml"/><Override PartName="/word/settings.xml" ContentType="{kind}.settings+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        "_rels/.rels": f'<Relationships xmlns="{package}/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="word/document.xml"/>'
        f'<Relationship Id="rId2" Type="{package}/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        "docProps/core.xml": f'<cp:coreProperties xmlns:cp="{package}/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title></cp:coreProperties>',
        "word/_rels/document.xml.rels": f'<Relationships xmlns="{package}/relationships">{links}</Relationships>',
        "word/styles.xml": f"<w:styles {w}>{styles()}</w:styles>",
        "word/settings.xml": f'<w:settings {w}><w:autoHyphenation/><w:hyphenationZone w:val="280"/><w:compat><w:compatSetting w:name="compatibilityMode" '
        'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>',
        "word/document.xml": f'<w:document {w} xmlns:r="{rel}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"><w:body>{document}</w:body></w:document>',
    }
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), head + content, zipfile.ZIP_DEFLATED)
        for name in figures.values():
            archive.write(PAPER / "figures" / name, f"word/media/{name}")


def to_pdf():
    """Let Word make the PDF in its own hidden window, from a copy, so an open document is not touched."""
    script = ("$ErrorActionPreference='Stop'; $w=New-Object -ComObject Word.Application; try { $w.Visible=$false; $w.DisplayAlerts=0; "
              "$d=$w.Documents.Open($env:PAPER_IN,$false,$true); $d.ExportAsFixedFormat($env:PAPER_OUT,17); 'Pages: '+$d.ComputeStatistics(2); $d.Close($false) } finally { $w.Quit() }")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        copy = Path(folder) / "paper.docx"
        copy.write_bytes(OUT.read_bytes())
        done = subprocess.run(["powershell", "-NoProfile", "-Command", script], env={**os.environ, "PAPER_IN": str(copy), "PAPER_OUT": str(OUT.with_suffix(".pdf"))},
                              capture_output=True, text=True, timeout=150, check=False)
    print(done.stdout.strip() or f"No PDF was made: {done.stderr.strip()[:400]}")


def main():
    data, groups = source.load(), source.pilot()
    text = source.PAPER.read_text(encoding="utf-8")
    if groups:
        source.figures(data, groups, ieee=True)
    write(body(text), text.splitlines()[0][2:])
    if sys.platform == "win32":
        to_pdf()
    print("Wrote", OUT.name)


if __name__ == "__main__":
    main()
