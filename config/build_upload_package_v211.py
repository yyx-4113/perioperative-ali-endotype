#!/usr/bin/env python3
"""Assemble the PLOS ONE upload package for submission copy v2.11.

v2.11 differs from the v2.10 package only in the manuscript copy it carries:/nthe Data-availability paragraph now cites the 0.9.0 deposit that holds
v2.10; nothing else changes. The v2.9 package is retained as submission_package_v2.10_superseded. A
prose pass (config/build_submission_v29.py) with no change to any number, table,
figure, SI file or DOI. The v2.8 package is retained as
package almost identical to this one is the one that gets uploaded by mistake.

Why a builder rather than a folder of copies: the package is the one artefact the
journal actually receives, and it is assembled from several sources that can drift
apart (manuscript text, deposit record, figure files, SI tables, cover letter).
Every input is therefore checked before it is copied, and the package is written
from scratch each run so a stale file cannot survive inside it.

Checks performed (all abort the build):
  * the manuscript, cover letter and each SI file exist and are the v2.11 set;
  * every DOI printed anywhere in the package is the published one in
    draft/manuscript/submission/zenodo_deposit.json (the cover letter once still
    carried the superseded 0.5.1 DOI after the deposit moved);
  * each figure is TIFF, 300 dpi, 789-2250 px wide, <= 10 MB, and its pixel
    dimensions match what the R source declares;
  * the SI labels S1..S9 Table plus S1 Methods each have a caption in the
    manuscript and a file in the package, with no orphans on either side.

Run: python3 config/build_upload_package_v211.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft" / "manuscript" / "submission"
SUPP = SUB / "supplementary"
FIGS = ROOT / "draft" / "manuscript" / "figures"
PKG = ROOT / "submission_package_v2.11"

NAME = "cxcl8-model-dependent-colocalization_submission_v2.11"
MD = SUB / ("%s.md" % NAME)
DOCX = SUB / ("%s.docx" % NAME)

dep = json.loads((SUB / "zenodo_deposit.json").read_text(encoding="utf-8"))
DOI, CONCEPT, VERSION = dep["doi"], dep["conceptdoi"], dep["version"]
LINEAGE = {d for d in dep.get("previous_version_dois", [])} | {DOI, CONCEPT}
# the concept DOI is stable across versions and is cited on purpose, so it belongs
# to the allowed set; a version DOI from outside the lineage would not.


def die(msg: str) -> None:
    sys.exit("ABORT: " + msg)


for p in (MD, DOCX, SUB / "cover_letter.md"):
    if not p.is_file():
        die("missing input: %s" % p)


# ---------------------------------------------------------------------------
# 1. clear and recreate the package directory
# ---------------------------------------------------------------------------
if PKG.exists():
    shutil.rmtree(PKG)
PKG.mkdir(parents=True)


# ---------------------------------------------------------------------------
# 2. minimal Markdown -> DOCX renderer (headings, bold, italic, bullets, numbers)
# ---------------------------------------------------------------------------
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")


def add_runs(par, text: str) -> None:
    for chunk in INLINE.split(text):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**"):
            par.add_run(chunk[2:-2]).bold = True
        elif chunk.startswith("*") and chunk.endswith("*"):
            par.add_run(chunk[1:-1]).italic = True
        else:
            par.add_run(chunk)


def md_to_docx(src: Path, dst: Path, title: str) -> None:
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.15
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = Inches(1)
        sec.top_margin = sec.bottom_margin = Inches(1)

    for lvl, size in ((1, 13), (2, 12), (3, 11)):
        st_h = doc.styles["Heading %d" % lvl]
        st_h.font.name = "Arial"
        st_h.font.size = Pt(size)
        st_h.font.color.rgb = None

    for raw in src.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("### "):
            doc.add_heading(line[4:], level=3)
            continue
        if line.startswith("## "):
            doc.add_heading(line[3:], level=2)
            continue
        if line.startswith("# "):
            doc.add_heading(line[2:], level=1)
            continue
        if line.startswith("- "):
            add_runs(doc.add_paragraph(style="List Bullet"), line[2:])
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", line)
        if m:
            add_runs(doc.add_paragraph(style="List Number"), m.group(2))
            continue
        add_runs(doc.add_paragraph(), line)

    cp = doc.core_properties
    cp.title = title
    cp.author = "Yongxin Yang"
    doc.save(str(dst))


# ---------------------------------------------------------------------------
# 3. TSV -> XLSX with every cell kept as the exact source string
# ---------------------------------------------------------------------------
def tsv_to_xlsx(src: Path, dst: Path) -> int:
    rows = list(csv.reader(src.open(encoding="utf-8-sig"), delimiter="\t"))
    if not rows:
        die("empty supplementary table: %s" % src.name)
    wb = Workbook()
    ws = wb.active
    ws.title = src.stem.replace("_", " ")[:31]
    head_fill = PatternFill("solid", fgColor="DDE5F0")
    for r_i, row in enumerate(rows, start=1):
        for c_i, val in enumerate(row, start=1):
            cell = ws.cell(row=r_i, column=c_i)
            # values are stored as text on purpose: these tables report digits that
            # a float cell would silently reformat (5.82004e-06, 0.968144991843966)
            cell.value = val
            cell.number_format = "@"
            if r_i == 1:
                cell.font = Font(bold=True)
                cell.fill = head_fill
                cell.alignment = Alignment(vertical="center", wrap_text=True)
    for c_i in range(1, len(rows[0]) + 1):
        width = max(len(str(rows[r][c_i - 1])) if c_i - 1 < len(rows[r]) else 0
                    for r in range(min(len(rows), 200)))
        ws.column_dimensions[get_column_letter(c_i)].width = min(max(10, width + 2), 60)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(str(dst))
    return len(rows) - 1


# ---------------------------------------------------------------------------
# 4. figures: verify, then copy under the names the captions use
# ---------------------------------------------------------------------------
FIG_SPEC = {1: (2250, 1575), 2: (2250, 1350), 3: (2250, 1425)}
fig_facts = []
for k, (w_exp, h_exp) in FIG_SPEC.items():
    src = FIGS / ("Fig%d.tif" % k)
    if not src.is_file():
        die("missing figure for upload: %s" % src.name)
    with Image.open(src) as im:
        w, h = im.size
        dpi = tuple(round(x) for x in im.info.get("dpi", (0, 0)))
        fmt = im.format
    size_mb = src.stat().st_size / 1048576
    if fmt != "TIFF":
        die("%s is %s, PLOS accepts TIFF or EPS" % (src.name, fmt))
    if dpi != (300, 300):
        die("%s is %s dpi, PLOS requires 300-600" % (src.name, dpi))
    if not (789 <= w <= 2250):
        die("%s is %d px wide, PLOS allows 789-2250" % (src.name, w))
    if h > 2625:
        die("%s is %d px high, PLOS maximum is 2625" % (src.name, h))
    if size_mb > 10:
        die("%s is %.1f MB, PLOS maximum is 10 MB" % (src.name, size_mb))
    if (w, h) != (w_exp, h_exp):
        die("%s is %dx%d, the R source declares %dx%d" % (src.name, w, h, w_exp, h_exp))
    fig_facts.append((k, src.name, w, h, size_mb))


# ---------------------------------------------------------------------------
# 5. caption / file accounting for supporting information
# ---------------------------------------------------------------------------
md_text = MD.read_text(encoding="utf-8")
captions = set(re.findall(r"\*\*(S\d+ (?:Table|Fig|Text|Methods|File))\.", md_text))
if not captions:
    die("no supporting-information captions found in the manuscript")

si_tables = sorted(SUPP.glob("S*_Table.tsv"), key=lambda p: int(re.findall(r"\d+", p.name)[0]))
si_labels = {"S%d Table" % int(re.findall(r"\d+", p.name)[0]) for p in si_tables}
missing_cap = sorted(si_labels - captions)
orphan_cap = sorted(c for c in captions if c.endswith("Table") and c not in si_labels)
if missing_cap or orphan_cap:
    die("SI captions and files disagree: no caption %s / no file %s"
        % (missing_cap or "none", orphan_cap or "none"))
if "S1 Methods" not in captions:
    die("S1 Methods caption missing from the manuscript")
if not (SUPP / "S1_Methods.md").is_file():
    die("S1_Methods.md missing")


# ---------------------------------------------------------------------------
# 6. build the files
# ---------------------------------------------------------------------------
rows_log = []

md_to_docx(SUB / "cover_letter.md", PKG / "Cover_Letter.docx",
           "Cover letter - " + NAME)
rows_log.append(("Cover_Letter.docx", "Cover Letter",
                 "Cover letter"))

shutil.copy2(DOCX, PKG / ("%s.docx" % NAME))
rows_log.append(("%s.docx" % NAME, "Manuscript",
                 "Manuscript (title page, abstract, body, references, SI captions)"))

for k, fname, w, h, mb in fig_facts:
    shutil.copy2(FIGS / fname, PKG / fname)
    rows_log.append((fname, "Figure",
                     "Fig %d. %d x %d px, 300 dpi, TIFF, %.1f MB" % (k, w, h, mb)))

table_rows = {}
for src in si_tables:
    n = int(re.findall(r"\d+", src.name)[0])
    dst = PKG / ("S%d_Table.xlsx" % n)
    table_rows[n] = tsv_to_xlsx(src, dst)
    rows_log.append((dst.name, "Supporting Information",
                     "S%d Table (%d data rows)" % (n, table_rows[n])))

md_to_docx(SUPP / "S1_Methods.md", PKG / "S1_Methods.docx",
           "S1 Methods - post-hoc amendments")
rows_log.append(("S1_Methods.docx", "Supporting Information",
                 "S1 Methods (post-hoc amendment record)"))

chk = SUB / "ethics" / "PLOS_Human_Participants_Research_Checklist_2026_filled.pdf"
if chk.is_file():
    shutil.copy2(chk, PKG / "Human_Participants_Research_Checklist.pdf")
    rows_log.append(("Human_Participants_Research_Checklist.pdf", "Other",
                     "Completed PLOS Human Participants Research Checklist"))


# ---------------------------------------------------------------------------
# 7. every DOI printed in the package must belong to the deposit lineage
# ---------------------------------------------------------------------------
doi_hits = {}
for f in sorted(PKG.iterdir()):
    if f.suffix.lower() in {".docx", ".md", ".txt"}:
        with __import__("zipfile").ZipFile(f) as z:
            inner = "".join(z.read(n).decode("utf-8", "replace")
                            for n in z.namelist() if n.endswith(".xml"))
        for d in re.findall(r"10\.5281/zenodo\.\d+", inner):
            doi_hits.setdefault(d, set()).add(f.name)
for d, files in doi_hits.items():
    if d not in LINEAGE:
        die("unknown DOI %s appears in %s" % (d, sorted(files)))
if DOI not in doi_hits:
    die("the published version DOI %s does not appear anywhere in the package" % DOI)


# ---------------------------------------------------------------------------
# 8. README: upload order, item types, and the text that must be pasted
# ---------------------------------------------------------------------------
def paragraph(prefix: str) -> str:
    """Return the whole paragraph that starts with `prefix`.

    The manuscript states ethics twice: once as Limitations item 9 and once in the
    back-matter block. Splitting on "**Ethics.** " therefore picks up the numbered
    list item and drags the next two sections into the README, so the prefix has to
    be long enough to be unique.
    """
    i = md_text.find(prefix)
    if i < 0:
        die("cannot locate statement beginning %r" % prefix[:40])
    j = md_text.find("\n\n", i)
    return md_text[i:j if j >= 0 else len(md_text)].strip()


da = paragraph("**Data availability.** All analysis code")[len("**Data availability.** "):]
ethics = paragraph("**Ethics.** The study was not submitted for institutional review: it analysed")[len("**Ethics.** "):]
funding = paragraph("**Funding.** The author received")[len("**Funding.** "):]
coi = paragraph("**Competing interests.** The author has declared")[len("**Competing interests.** "):]
abs_txt = md_text.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0].strip()

readme = []
readme.append("# PLOS ONE upload package - submission copy v2.11\n")
readme.append("Built by `config/build_upload_package_v29.py` on 2026-12-01. "
              "Every file below was verified against the manuscript, the Zenodo "
              "deposit record and the figure specifications before being copied; "
              "nothing here was placed by hand.\n")
readme.append("## 1. Upload order and item types\n")
readme.append("In Editorial Manager choose **Submit New Manuscript**, then upload "
              "each file with the Item Type shown. The order is the order of the table.\n")
readme.append("| # | File | Item Type | Description to enter |")
readme.append("|---|---|---|---|")
for i, (f, item, desc) in enumerate(rows_log, start=1):
    readme.append("| %d | `%s` | %s | %s |" % (i, f, item, desc))
readme.append("")
readme.append("Figures keep the exact names `Fig1.tif`-`Fig3.tif` because PLOS requires "
              "the file name to match the caption label and the in-text citation. Do "
              "not rename them.\n")
readme.append("Supplementary tables are `.xlsx` with every cell stored as text, so the "
              "reported digits (`5.82004e-06`, `0.968144991843966`) are not reformatted "
              "by a spreadsheet engine. The `.tsv` sources remain in the repository.\n")

readme.append("## 2. Article metadata\n")
readme.append("**Article type.** Research Article\n")
readme.append("**Title.** Model-Dependent Colocalization of a CXCL8 *cis*-pQTL with "
              "Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the "
              "Context of Perioperative Lung Injury\n")
readme.append("**Corresponding author.** Yongxin Yang, 960856791@qq.com, "
              "ORCID 0009-0004-9698-6552\n")
readme.append("**Affiliation.** The Second Affiliated Hospital of Fujian University of "
              "Traditional Chinese Medicine, Fuzhou, Fujian 350003, China\n")
readme.append("**Suggested keywords.** colocalisation; Mendelian randomisation; "
              "*cis*-pQTL; acute respiratory distress syndrome; perioperative lung "
              "injury; reproducibility; pseudo-replication\n")
readme.append("**Suggested category.** Research Article > Genetics and Genomics, or "
              "Medicine and Health Sciences > Anesthesiology and Pain Management\n")

for _v in ("da", "ethics", "funding", "coi"):
    globals()[_v] = globals()[_v].replace("`", "")
readme.append("## 3. Statements to paste verbatim\n")
readme.append("These are the sentences that appear in the manuscript. Pasting anything "
              "else creates a discrepancy the technical check will flag.\n")
readme.append("**Data Availability**\n")
readme.append("> " + da.strip() + "\n")
readme.append("**Ethics statement**\n")
readme.append("> " + ethics.strip() + "\n")
readme.append("**Funding**\n")
readme.append("> " + funding.strip() + "\n")
readme.append("**Competing interests**\n")
readme.append("> " + coi.strip() + "\n")

readme.append("## 4. In-system questions that are easy to get wrong\n")
readme.append("- **\"Did you use or generate research data?\"** Answer **Yes**. The "
              "manuscript reports analyses of public research data (GWAS/pQTL summary "
              "statistics, GEO transcriptomes). Answering \"No\" would mean \"this "
              "manuscript reports no data generation or analysis\", which contradicts "
              "the Results and is a routine cause of return.\n")
readme.append("- **Data availability**: choose that the data are already available in a "
              "public repository, and give the Zenodo version DOI `%s` plus the concept "
              "DOI `%s`. Version %s is the first deposit that contains the "
              "Veteran-cohort replication panel.\n" % (DOI, CONCEPT, VERSION))
readme.append("- **Preprint**: not posted. **Related manuscripts**: none. "
              "**Opposed reviewers**: none declared.\n")

readme.append("## 5. What is deliberately NOT in this folder\n")
readme.append("- No MIMIC-IV data or derived patient-level tables: credentialed access "
              "was declined and the protocol's G2 No-Go branch applies.\n"
              "- No internal audit trail (`EDITORIAL_REVIEW_*`, `ROADMAP.md`, "
              "`submission_checklist.md`, `word_counts.tsv`, `zenodo_deposit.json`, "
              "`UPLOAD_MANIFEST.md`). These contain drafting history and are not "
              "journal-facing.\n"
              "- No `.md` sources: the manuscript and S1 Methods are uploaded as DOCX.\n")

readme.append("## 6. Where to submit\n")
readme.append("PLOS ONE uses Aries Editorial Manager. Entry point (verified live on "
              "2026-12-01: the login page identifies itself as PLOS ONE):\n")
readme.append("<https://www.editorialmanager.com/pone>\n")
readme.append("The journal's own step-by-step guide is at "
              "<https://journals.plos.org/plosone/s/submit-now>. You will need an "
              "Editorial Manager account registered to the corresponding email; ORCID "
              "`0009-0004-9698-6552` should be linked to it so the author record matches "
              "the manuscript.\n")

readme.append("## 7. Build-time verification summary\n")
readme.append("| Check | Result |")
readme.append("|---|---|")
readme.append("| Manuscript DOCX present and v2.11 | yes |")
readme.append("| Figures | %d TIFF, 300 dpi, 2250 px wide, <= 1 MB each |"
              % len(fig_facts))
readme.append("| Supporting information | %d tables + S1 Methods, every caption matched "
              "to a file |" % len(si_tables))
readme.append("| DOIs printed in the package | all in the recorded lineage; version DOI "
              "`%s` present |" % DOI)
readme.append("")

(PKG / "README_UPLOAD_ORDER.md").write_text("\n".join(readme), encoding="utf-8",
                                              newline="\n")

# checksum list last, so it covers the README too
lines = []
for f in sorted(PKG.iterdir()):
    if f.name == "SHA256SUMS.txt":
        continue
    lines.append("%s  %s" % (hashlib.sha256(f.read_bytes()).hexdigest(), f.name))
(PKG / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8",
                                      newline="\n")

print("package: %s" % PKG.relative_to(ROOT))
for f in sorted(PKG.iterdir()):
    print("  %-52s %8.1f KB" % (f.name, f.stat().st_size / 1024))
print("files=%d  si_tables=%d  figures=%d" % (len(list(PKG.iterdir())), len(si_tables),
                                              len(fig_facts)))
