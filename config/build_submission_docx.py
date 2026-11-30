"""Build a clean, submittable DOCX from the editorial-reviewed submission copy v2.0.

The pre-existing DOCX is the superseded journal-neutral v1.0 and contains a
`[PLACEHOLDER — NOT SUBMITTABLE]` data-availability statement. PLOS ONE accepts
DOC/DOCX/RTF but not Markdown as the manuscript body, so a clean DOCX must be
generated from the reviewed source. This script is deterministic and
re-runnable: every artefact in this project must be hashable into MANIFEST.

Verification is content-level: the DOCX is reopened and its paragraphs are
asserted to contain the title, author block, all section headings, every
reference 1..22, key numeric literals and no internal audit markers.

Run: python3 config/build_submission_docx.py
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.0.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.0.docx"

src = SRC.read_text(encoding="utf-8")

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(11)
doc.core_properties.title = (
    "Model-Dependent Colocalization of a CXCL8 cis-pQTL with Neutrophil Count: "
    "A Hypothesis-Generating Public-Data Re-analysis in the Context of "
    "Perioperative Lung Injury")
doc.core_properties.author = "Yongxin Yang"
doc.core_properties.subject = "PLOS ONE submission copy v2.0"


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
            run.font.size = Pt(9)
        elif part.startswith("*") and part.endswith("*"):
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


for line in src.splitlines():
    stripped = line.strip()
    if stripped == "---":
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
    elif stripped.startswith("| "):
        add_runs(doc.add_paragraph(), stripped.replace("|", " ").strip())
    elif stripped:
        add_runs(doc.add_paragraph(), stripped)
    else:
        doc.add_paragraph()

doc.save(OUT)

# ---- content verification -------------------------------------------------
check = Document(OUT)
text = "\n".join(p.text for p in check.paragraphs)
required = [
    "Model-Dependent Colocalization of a CXCL8",
    "Yongxin Yang",
    "0009-0004-9698-6552",
    "## Abstract" if False else "Abstract",
    "Abbreviations",
    "Materials and Methods",
    "Results",
    "Discussion",
    "Limitations",
    "Data availability",
    "10.5281/zenodo.24673454",
    "10.5281/zenodo.24671639",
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
refs = [int(m) for m in re.findall(r"^\[(\d+)\]", text, flags=re.M)]
if refs != list(range(1, 23)):
    raise SystemExit("ABORT: DOCX references not 1..22: %s" % refs)
for marker in ("[A14]", "JIF", "APC", "G2 = No-Go", "NOT SUBMITTABLE", "copyedit"):
    if marker in text:
        raise SystemExit("ABORT: internal marker in DOCX: %s" % marker)

print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    paragraphs = %d, references = 1..22, markers clean" % len(check.paragraphs))
