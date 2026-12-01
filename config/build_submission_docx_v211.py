"""Build a PLOS-production-clean DOCX from submission copy v2.11.

v2.10 is v2.9 plus one line: the PLOS-required short title on the title page
(see config/build_submission_v210.py, which refuses to write unless the output
is the input plus exactly one line). Nothing else in the manuscript moves, so
every content assertion below is inherited from v2.9 unchanged; the short title
is added to the required list and checked for uniqueness.

Differences from the v2.0 DOCX builder:
* Markdown pipe tables are converted into real Word tables, not flattened into
  paragraphs. PLOS ONE requires main tables to be embedded in the manuscript.
* The reference list is checked in PLOS numeric style (``1.`` rather than
  ``[1].``), while in-text citations remain bracketed.
* Content verification checks five embedded tables, item-level Supporting
  Information captions, the full MD5 and the absence of internal markers.

Run: python3 config/build_submission_docx_v29.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "cxcl8-model-dependent-colocalization_submission_v2.11.md"
OUT = SUB / "cxcl8-model-dependent-colocalization_submission_v2.11.docx"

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
doc.core_properties.subject = "PLOS ONE submission copy v2.11"


def add_runs(paragraph, text: str) -> None:
    pattern = r"(\*\*.+?\*\*|`.+?`|\*[^*]+?\*)"
    for part in re.split(pattern, text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            # Backticks nested inside a bold span survive the bold branch of the
            # split regex, so strip them explicitly: the submitted Word file must
            # not contain literal backticks (a Table 1 title once did).
            paragraph.add_run(part[2:-2].replace("`", "")).bold = True
        elif part.startswith("`") and part.endswith("`"):
            # Manuscript prose, not code: render inline code spans in the body
            # font rather than a monospace face.
            paragraph.add_run(part[1:-1])
        elif part.startswith("*") and part.endswith("*"):
            paragraph.add_run(part[1:-1].replace("`", "")).italic = True
        else:
            paragraph.add_run(part.replace("`", ""))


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


# A short bold lead-in label ("**Author.**", "**Affiliation.**") starts a
# new paragraph; longer bold spans inside prose must not.
LABEL_RE = re.compile(r"^\*\*[A-Za-z][A-Za-z /()'\-]{0,20}\.\*\*\s")

i = 0
buf: list[str] = []
kind: str | None = None


def flush() -> None:
    """Emit the buffered Markdown lines as ONE Word paragraph.

    The Markdown source is hard-wrapped at ~80 characters. Emitting one Word
    paragraph per source line produced a manuscript whose body prose was split
    into ~73-character paragraphs, which is not a submittable file. Consecutive
    continuation lines are therefore joined; a line ending in a hyphen joins
    without a space so that words broken across lines (e.g. "seven-" + "step")
    are restored.
    """
    global buf, kind
    if buf:
        text = ""
        for part in (x.strip() for x in buf):
            if not text:
                text = part
            elif text.endswith("-") and not text.endswith("--"):
                text += part
            else:
                text += " " + part
        p = doc.add_paragraph()
        if kind == "quote":
            p.paragraph_format.left_indent = Pt(18)
        add_runs(p, text)
    buf = []
    kind = None


while i < len(lines):
    line = lines[i]
    stripped = line.strip()
    if not stripped:
        flush()
        i += 1
        continue
    if stripped.startswith("|") and i + 1 < len(lines) and \
            re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
        flush()
        block = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip().startswith("|"):
            block.append(lines[i].strip())
            i += 1
        add_md_table(block)
        continue
    if stripped == "---":
        flush()
        i += 1
        continue
    if stripped.startswith("# ") or stripped.startswith("## ") or \
            stripped.startswith("### "):
        flush()
        p = doc.add_paragraph()
        if stripped.startswith("### "):
            p.style = doc.styles["Heading 2"]
            add_runs(p, stripped[4:])
        elif stripped.startswith("## "):
            p.style = doc.styles["Heading 1"]
            add_runs(p, stripped[3:])
        else:
            p.style = doc.styles["Title"]
            add_runs(p, stripped[2:])
        i += 1
        continue
    if stripped.startswith("> "):
        if kind != "quote":
            flush()
            kind = "quote"
        buf.append(stripped[2:])
        i += 1
        continue
    if re.match(r"^\d+\.\s", stripped) or re.match(r"^[-*]\s", stripped) \
            or LABEL_RE.match(stripped):
        flush()
        kind = "plain"
        buf = [stripped]
        i += 1
        continue
    if kind == "quote":
        flush()
    if kind is None:
        kind = "plain"
    buf.append(stripped)
    i += 1
flush()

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
    "10.5281/zenodo.24671639",
    "superseded",
    "rs72652916",
    "0.968144991843966",
    "0.999823889391707",
    "0.265927977839335",
    "0.105479024",
    "1.6555584×10⁻⁵",
    "GCST90700332",
    "GSE143780",
    "GCST90476296",
    "GCST90479342",
    "5.82004e-06",
    "same-analyte",
    # v2.9 rewrites that must survive conversion
    "The study did not address that question",
    "it is disclosed because it conditions the SuSiE fit",
    "Prior robustness therefore did not survive the change of model",
    "No institutional review was sought for secondary analysis",
    # v2.10: the short title PLOS ONE requires on the title page
    "Model dependence of CXCL8 cis-pQTL colocalization with neutrophil count",
    # v2.11: this copy must cite the deposit that actually holds it
    "10.5281/zenodo.24720145",
    "36,804,102",
    "0913f0475dec6d5fa7a71483b264a933",
    "v0.9.0-zenodo-archive-v2.10",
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
if refs != list(range(1, 24)):
    raise SystemExit("ABORT: DOCX references not 1..23 in PLOS style: %s" % refs)
if re.search(r"(?m)^\[\d+\]\.", text):
    raise SystemExit("ABORT: bracketed reference-list numbers survive in DOCX")

for marker in ("[A14]", "JIF", "APC ", "G2 = No-Go", "NOT SUBMITTABLE",
               "copyedit", "re-registered", "at the cited tag",
               "fd2e500c…", "13.0000",
               # claims that became false when 0.8.1 was published
               "That frozen version predates the Veteran-cohort panel",
               "v0.8.0-editorial-v2.7", "32,021,604",
               # v2.9: sentences this pass replaced must not reappear
               "we do not treat them as validation",
               "Crucially, the CXCL8 pair",
               "Numeric self-consistency is not correctness",
               "Instrument coverage, not sample size",
               "this is reported, not hidden",
               "is the main substantive reason for the paper"):
    if marker in text:
        raise SystemExit("ABORT: internal or stale marker in DOCX: %s" % marker)

# PLOS checks the title page for this field; a real editor should not have to.
if text.count("Short title.") != 1:
    raise SystemExit("ABORT: expected exactly one 'Short title.' label, found %d"
                     % text.count("Short title."))

print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    paragraphs = %d, tables = %d, references = 1..23"
      % (len(check.paragraphs), len(check.tables)))
