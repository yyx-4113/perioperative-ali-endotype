"""Build a PLOS-production-clean DOCX from submission copy v2.1.

Differences from the v2.0 DOCX builder:
* Markdown pipe tables are converted into real Word tables, not flattened into
  paragraphs. PLOS ONE requires main tables to be embedded in the manuscript.
* The reference list is checked in PLOS numeric style (``1.`` rather than
  ``[1].``), while in-text citations remain bracketed.
* Content verification checks five embedded tables, item-level Supporting
  Information captions, the full MD5 and the absence of internal markers.

Run: python3 config/build_submission_docx_v21.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.1.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.1.docx"

src = SRC.read_text(encoding="utf-8")
lines = src.splitlines()

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(11)
doc.core_properties.title = (
    "Model-Dependent Colocalization of a CXCL8 cis-pQTL with Neutrophil Count: "
    "A Hypothesis-Generating Public-Data Re-analysis in the Context of "
    "Perioperative Lung Injury")
doc.core_properties.author = "Yongxin Yang"
doc.core_properties.subject = "PLOS ONE submission copy v2.1"


def add_runs(paragraph, text: str) -> None:
    pattern = r"(\*\*.+?\*\*|`.+?`|\*[^*]+?\*)"
    for part in re.split(pattern, text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(8)
        elif part.startswith("*") and part.endswith("*"):
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def add_md_table(block: list[str]) -> None:
    header = split_row(block[0])
    body = [split_row(x) for x in block[2:]]
    table = doc.add_table(rows=1 + len(body), cols=len(header))
    table.style = "Table Grid"
    table.autofit = True
    for j, text in enumerate(header):
        cell = table.cell(0, j)
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(8)
    for i, row in enumerate(body, 1):
        for j, text in enumerate(row):
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            add_runs(p, text)
            for run in p.runs:
                run.font.size = Pt(8)
    # Repeat the header row if the table breaks across pages.
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tr_pr.append(table.rows[0]._tr.makeelement(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tblHeader", {}))


i = 0
while i < len(lines):
    line = lines[i]
    stripped = line.strip()
    if stripped.startswith("|") and i + 1 < len(lines) and \
            re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
        block = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip().startswith("|"):
            block.append(lines[i].strip())
            i += 1
        add_md_table(block)
        continue
    if stripped == "---":
        i += 1
        continue
    if stripped.startswith("# "):
        p = doc.add_paragraph()
        p.style = doc.styles["Title"]
        add_runs(p, stripped[2:])
    elif stripped.startswith("## "):
        p = doc.add_paragraph()
        p.style = doc.styles["Heading 1"]
        add_runs(p, stripped[3:])
    elif stripped.startswith("### "):
        p = doc.add_paragraph()
        p.style = doc.styles["Heading 2"]
        add_runs(p, stripped[4:])
    elif stripped.startswith("> "):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18)
        add_runs(p, stripped[2:])
    elif stripped:
        add_runs(doc.add_paragraph(), stripped)
    else:
        doc.add_paragraph()
    i += 1

doc.save(OUT)

# ---- content verification -------------------------------------------------
check = Document(OUT)
text = "\n".join(p.text for p in check.paragraphs)
required = [
    "Model-Dependent Colocalization of a CXCL8",
    "Yongxin Yang",
    "0009-0004-9698-6552",
    "Abstract",
    "Abbreviations",
    "Materials and Methods",
    "Results",
    "Discussion",
    "Limitations",
    "Data availability",
    "Supporting Information",
    "Table 1. Official",
    "Table 2. Replication",
    "Table 3. Two-arm",
    "Table 4. cis instruments",
    "Table 5. Correction families",
    "S1 Table. Full 112-test",
    "S9 Table. Release verification",
    "S1 Methods. Post-hoc amendment",
    "10.5281/zenodo.24673454",
    "10.5281/zenodo.24671639",
    "fd2e500c64b2d485a1cac43115e54513",
    "rs72652916",
    "0.968144991843966",
    "0.999823889391707",
    "0.265927977839335",
    "0.105479024",
    "1.6555584×10⁻⁵",
    "GCST90700332",
    "GSE143780",
]
missing = [r for r in required if r not in text]
if missing:
    raise SystemExit("ABORT: DOCX verification failed, missing: %s" % missing)

if len(check.tables) != 5:
    raise SystemExit("ABORT: expected 5 embedded Word tables, found %d"
                     % len(check.tables))
if len(check.tables[0].columns) < 9 or len(check.tables[3].columns) < 8:
    raise SystemExit("ABORT: a displayed table has too few columns; tables may "
                     "have been flattened")

refsec = text.split("7. References", 1)[1].split("Supporting Information", 1)[0]
refs = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec)]
if refs != list(range(1, 23)):
    raise SystemExit("ABORT: DOCX references not 1..22 in PLOS style: %s" % refs)
if re.search(r"(?m)^\[\d+\]\.", text):
    raise SystemExit("ABORT: bracketed reference-list numbers survive in DOCX")

for marker in ("[A14]", "JIF", "APC ", "G2 = No-Go", "NOT SUBMITTABLE",
               "copyedit", "re-registered", "at the cited tag",
               "fd2e500c…", "13.0000"):
    if marker in text:
        raise SystemExit("ABORT: internal or stale marker in DOCX: %s" % marker)

print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    paragraphs = %d, tables = %d, references = 1..22"
      % (len(check.paragraphs), len(check.tables)))
