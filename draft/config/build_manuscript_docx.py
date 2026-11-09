#!/usr/bin/env python3
"""Build a content-equivalent DOCX from the sealed A-route manuscript v1.0.

Why a script rather than the interactive editor: every release artefact in this
project must be byte-reproducible and hashable into MANIFEST. A GUI editor
session cannot be replayed. This is a CONTENT-EQUIVALENT conversion, not a
journal-typeset file: the target journal is TBD and no journal-specific format
has been verified live.

Verification is content-level, not a file-size check: the generated DOCX is
re-opened and its text is asserted to contain every [A##] tag, every [R##]
citation, all numbered references, the author block and key numeric literals
from the source Markdown.

Usage: python3 draft/config/build_manuscript_docx.py
"""
import csv
import io
import re
import zipfile
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[2]
MS = ROOT / "draft" / "manuscript"
SUB = MS / "submission"
SLUG = "shared-cxcl8-genetic-signals-model-dependent"
SRC = MS / (SLUG + "_v1.0.md")
OUT = SUB / (SLUG + "_v1.0.docx")
CHECK = SUB / "docx_content_check.tsv"

assert SRC.exists(), "run build_submission_package.py first"
lines = SRC.read_text(encoding="utf-8").splitlines()

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(11)
doc.core_properties.title = (
    "Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in "
    "Perioperative Acute Lung Injury: A Hypothesis-Generating Multi-Layer "
    "Analysis")
doc.core_properties.author = "Yongxin Yang, B.M."
doc.core_properties.subject = "Journal-neutral content-equivalent manuscript v1.0"


def add_runs(paragraph, text):
    """Render **bold**, `code` and *italic* inline markers as runs."""
    pattern = r"(\*\*.+?\*\*|`.+?`|\*[^*]+?\*)"
    for part in re.split(pattern, text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        elif part.startswith("*") and part.endswith("*"):
            run = paragraph.add_run(part[1:-1])
            run.italic = True
        else:
            paragraph.add_run(part)


def plain(text):
    """Strip inline Markdown markers for the plain-text comparison."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    text = re.sub(r"\*([^*]+?)\*", r"\1", text)
    return text


def is_table_row(l):
    return l.lstrip().startswith("|")


def flush_paragraph(buf, quote=False):
    if not buf:
        return
    p = doc.add_paragraph(style="Quote" if quote else "Normal")
    add_runs(p, " ".join(x.strip() for x in buf))
    buf.clear()


def add_table(block):
    rows = []
    for l in block:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c or "") for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=0, cols=ncol)
    try:
        t.style = "Table Grid"
    except KeyError:
        pass
    for r in rows:
        cells = t.add_row().cells
        for i in range(ncol):
            add_runs(cells[i].paragraphs[0], r[i] if i < len(r) else "")


buf, quote_buf, table_buf = [], [], []
mode = None  # None | "quote" | "table" | "text"


def flush_all():
    global mode
    if mode == "quote":
        flush_paragraph(quote_buf, quote=True)
    elif mode == "table":
        add_table(table_buf)
        table_buf.clear()
    elif mode == "text":
        flush_paragraph(buf)
    mode = None


for raw in lines:
    l = raw.rstrip()
    if not l.strip():
        flush_all()
        continue
    if l.strip() == "---":
        flush_all()
        continue
    if re.match(r"^#{1,3} ", l):
        flush_all()
        level = len(l) - len(l.lstrip("#"))
        title = l.lstrip("#").strip()
        h = doc.add_heading(level=min(level, 3))
        add_runs(h, title)
        continue
    if l.lstrip().startswith(">"):
        if mode not in (None, "quote"):
            flush_all()
        mode = "quote"
        quote_buf.append(l.lstrip()[1:].strip())
        continue
    if is_table_row(l):
        if mode not in (None, "table"):
            flush_all()
        mode = "table"
        table_buf.append(l)
        continue
    if re.match(r"^\s*[-*] ", l):
        flush_all()
        p = doc.add_paragraph(style="List Bullet")
        add_runs(p, l.strip()[2:])
        continue
    if mode not in (None, "text"):
        flush_all()
    mode = "text"
    buf.append(l)
flush_all()

# Deterministic packaging: python-docx writes current-time ZIP entry stamps,
# which would change the MANIFEST hash on every rebuild. Re-pack with a fixed
# timestamp while preserving entry order, compression and attributes.
def save_deterministic(document, path):
    buf = io.BytesIO()
    document.save(buf)
    buf.seek(0)
    with zipfile.ZipFile(buf) as zin, \
         zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            zi = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = item.compress_type
            zi.external_attr = item.external_attr
            zi.internal_attr = item.internal_attr
            zi.create_system = item.create_system
            zout.writestr(zi, data)


save_deterministic(doc, OUT)

# --- content-level verification: re-open the DOCX ---------------------------
chk = Document(OUT)
parts = [p.text for p in chk.paragraphs]
for t in chk.tables:
    for row in t.rows:
        for cell in row.cells:
            parts.append(cell.text)
docx_text = "\n".join(parts)
md_text = SRC.read_text(encoding="utf-8")

audit_tags = set(re.findall(r"\[(A\d{2})\]", md_text))
ref_tags = set(re.findall(r"\b(R\d{2})\b", md_text))
ref_lines = [l.strip() for l in lines if re.match(r"^R\d{2}\. ", l.strip())]
missing_tags = sorted(a for a in audit_tags if "[%s]" % a not in docx_text)
missing_refs = sorted(r for r in ref_tags if r not in docx_text)
missing_reflines = [l for l in ref_lines if plain(l) not in docx_text]

key_literals = [
    "Yongxin Yang, B.M.", "0009-0004-9698-6552", "960856791@qq.com",
    "The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine",
    "0.968144991843966", "0.999823889391707", "1.6555584",
    "2,185", "0.265927977839335", "10,000", "21/21",
]
missing_literals = [x for x in key_literals if x not in docx_text]

# Expectations derived from the SOURCE MARKDOWN, never from a literal count.
md_headings = [plain(l.lstrip("#").strip()) for l in lines
              if re.match(r"^#{1,3} ", l)]
md_cells = []
for l in lines:
    if not l.lstrip().startswith("|"):
        continue
    cells = [c.strip() for c in l.strip().strip("|").split("|")]
    if all(re.fullmatch(r":?-{2,}:?", c or "") for c in cells):
        continue
    md_cells.extend(plain(c) for c in cells if len(c) > 12)
missing_headings = [h for h in md_headings if h not in docx_text]
missing_cells = sorted(set(c for c in md_cells if c not in docx_text))

# Only an ASSERTED metric with a number is a violation. The manuscript's
# sentence "No impact factor, JCR/CAS quartile, CiteScore or SCIE status is
# stated anywhere" is a rule/negation mention and must not trip this check.
metric_assertion = re.search(
    r"(?:impact factor|JIF|CiteScore)\s*(?:is|=|:|of)\s*\d|"
    r"JCR\s*Q[1-4]|CAS\s*Q[1-4]|IF\s*[:=]\s*\d|"
    r"SCI[E]?\s+(?:indexed|收录)\s*[:=]?\s*(?:yes|是)",
    docx_text, re.I)

checks = [
    ("docx_exists_and_nonempty", OUT.exists() and OUT.stat().st_size > 10000,
     "%d bytes" % OUT.stat().st_size),
    ("all_md_headings_present", not missing_headings,
     "%d headings, missing=%s" % (len(md_headings), missing_headings[:5])),
    ("all_md_table_cells_present", not missing_cells,
     "%d long cells, missing=%s" % (len(md_cells), missing_cells[:5])),
    ("all_audit_tags_present", not missing_tags,
     "%d tags, missing=%s" % (len(audit_tags), missing_tags[:5])),
    ("all_reference_ids_present", not missing_refs,
     "%d ids, missing=%s" % (len(ref_tags), missing_refs[:5])),
    ("all_numbered_references_present", not missing_reflines,
     "%d lines, missing=%d" % (len(ref_lines), len(missing_reflines))),
    ("author_block_and_key_numbers_present", not missing_literals,
     "%d literals, missing=%s" % (len(key_literals), missing_literals[:5])),
    ("no_asserted_journal_metric", metric_assertion is None,
     "absent" if metric_assertion is None else "present: " + metric_assertion.group(0)[:60]),
]
with open(CHECK, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["check", "status", "detail"])
    for name, ok, detail in checks:
        w.writerow([name, "PASS" if ok else "FAIL", detail])
    w.writerow(["docx_text_unit_count", "INFO", "%d paragraphs/cells" % len(parts)])

print("docx written :", OUT.name, OUT.stat().st_size, "bytes")
print("text units   :", len(parts), "paragraphs/cells")
for name, ok, detail in checks:
    print("  %-38s %s  %s" % (name, "PASS" if ok else "FAIL", detail))
if not all(ok for _, ok, _ in checks):
    raise SystemExit("DOCX content verification FAILED")
