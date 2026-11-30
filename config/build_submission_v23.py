"""Build submission copy v2.3 from v2.2 (Round 9: drop the conference abstract).

The only human evidence for ENPP2/PSME2 in bronchoalveolar lavage after
one-lung ventilation was an ATS 2026 meeting abstract. A reviewer can attack
that citation on its face, and Crossref/PubMed re-checks found no full journal
article reporting the same nested case-control study:

* Crossref, author=Chernet + bibliographic query: 29 records, of which the only
  topical match is the abstract itself (10.1093/ajrccm/aamag162.4663, ATS
  supplement, title prefix A103-03); Crossref files it as "journal-article"
  only because the supplement carries a DOI.
* PubMed, Chernet D[Author]: 2 records -- the 2026 porcine lipidomics paper
  (IJMS, PMID 42352953) and an unrelated 2022 microPublication.
* PubMed, one-lung ventilation AND proteomic*, 2024-2027: 8 records, none a
  human BALF proteomics study of postoperative respiratory failure.
* The same group's only full peer-reviewed paper on this model is the porcine
  *lipidomic* study, which cannot support a human BALF protein claim.

The verifiable formal document is therefore the M.Sc. thesis (MSpace handle
1993/39952, full text retrievable, methods and data included). It is already in
the list; the abstract is removed and the thesis becomes the sole human BALF
source, cited as reference 5.

Renumbering after removal: thesis 6->5; old 7..22 -> 6..21; Liu 23->22.
The prose is rewritten so nothing is attributed to "a conference abstract" and
no claim of peer review is implied.

Run: python3 config/build_submission_v23.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.2.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.3.md"
REFS_TSV = ROOT / "draft/manuscript/references_verified_final_v3.tsv"

src = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# Prose: the abstract and its companion-thesis framing must both go.
# ---------------------------------------------------------------------------
SPAN_FIXES: list[tuple[str, str]] = [
    ("A 2026 conference abstract `[5]` and its\n"
     "companion thesis (reference 6) reported increased ENPP2 and PSME2 in bronchoalveolar\n"
     "lavage fluid after OLV in patients who developed postoperative respiratory\n"
     "failure.",
     "A 2026 M.Sc. thesis `[5]`\n"
     "reported increased ENPP2 and PSME2 in bronchoalveolar lavage fluid after OLV in\n"
     "patients who developed postoperative respiratory failure."),

    ("The same two genes appear in the 2026 human OLV bronchoalveolar-lavage proteomics report [5] and in the companion M.Sc. thesis reporting the same\n"
     "nested case-control study [6].",
     "The same two genes appear in the 2026 M.Sc. thesis reporting that nested\n"
     "case-control study `[5]`."),
]

out = src
for i, (old, new) in enumerate(SPAN_FIXES, 1):
    n = out.count(old)
    if n != 1:
        sys.exit("ABORT: span fix %d anchor occurs %d times (expected 1): %.80s"
                 % (i, n, old[:80]))
    out = out.replace(old, new, 1)

# Brion moves 16 -> 15 with the renumbering below; the textual form is explicit.
if out.count("(mRnd, reference 16)") != 1:
    sys.exit("ABORT: Brion textual reference not found exactly once")
out = out.replace("(mRnd, reference 16)", "(mRnd, reference 15)", 1)

body, sep, tail = out.partition("## 7. References")
if not sep:
    sys.exit("ABORT: references heading missing")

RENUM = {n: n - 1 for n in range(6, 24)}  # 6->5 ... 23->22
body = re.sub(r"\[(\d+)\]",
              lambda m: "[%d]" % RENUM.get(int(m.group(1)), int(m.group(1))),
              body)

# ---------------------------------------------------------------------------
# Reference list from the 22-row verified table.
# ---------------------------------------------------------------------------
if not REFS_TSV.exists():
    sys.exit("ABORT: v3 verified reference table missing")
with open(REFS_TSV, encoding="utf-8", newline="") as _fh:
    _rows = list(csv.DictReader(_fh, delimiter="\t"))
if [int(r["n"]) for r in _rows] != list(range(1, 23)):
    sys.exit("ABORT: v3 reference table is not 1..22")
_ref_block = "\n".join("%d. %s" % (int(r["n"]), r["citation"].strip()) for r in _rows)

out = (body + "## 7. References\n\n"
       + "References are numbered in order of first appearance.\n\n"
       + _ref_block + "\n\n---\n\n## Supporting Information"
       + tail.split("## Supporting Information", 1)[1])

# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------
heads = re.findall(r"^## (.+)$", out, flags=re.M)
expected_heads = ["Abstract", "Abbreviations", "1. Introduction",
                  "2. Materials and Methods", "3. Results", "4. Discussion",
                  "5. Limitations", "6. Data availability", "7. References",
                  "Supporting Information"]
if heads != expected_heads:
    sys.exit("ABORT: heading sequence mismatch: %s" % heads)

for token in ("conference abstract", "meeting abstract", "[abstract]",
              "companion thesis", "proteomics report"):
    if token in out:
        sys.exit("ABORT: stale abstract framing survives: %r" % token)

refsec = out.split("## 7. References", 1)[1].split("## Supporting Information", 1)[0]
rnums = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec)]
if rnums != list(range(1, 23)):
    sys.exit("ABORT: reference numbering is not 1..22: %s" % rnums)
if "M.Sc. Thesis, University of Manitoba" not in refsec:
    sys.exit("ABORT: thesis entry missing")
if "hdl.handle.net/1993/39952" not in refsec:
    sys.exit("ABORT: thesis handle missing")
if "10.1038/nature10659" not in refsec:
    sys.exit("ABORT: Gieger 2011 entry missing")

body2 = out.split("## 7. References", 1)[0]
cited = sorted({int(m) for m in re.findall(r"\[(\d+)\]", body2)})
uncited = [n for n in range(1, 23) if n not in cited]
if uncited:
    sys.exit("ABORT: references never cited: %s" % uncited)
if any(not 1 <= n <= 22 for n in cited):
    sys.exit("ABORT: citation outside 1..22: %s" % cited)

first_at = {}
for n in range(1, 23):
    m = re.search(r"\[%d\]|reference %d\b" % (n, n), body2)
    if m:
        first_at[n] = m.start()
order = sorted(first_at, key=first_at.get)
if order != list(range(1, 23)):
    sys.exit("ABORT: first-appearance order is %s" % order)

# The thesis must be the FIRST citation in the introduction block that names
# any OLV proteomics evidence, and it must not be described as peer-reviewed.
intro = out.split("## 1. Introduction", 1)[1].split("## 2. Materials", 1)[0]
if "M.Sc. thesis `[5]`" not in intro:
    sys.exit("ABORT: introduction does not attribute the BALF finding to the thesis")
if "peer-reviewed" in intro:
    sys.exit("ABORT: introduction must not imply peer review of the thesis")

abstract = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abstract.split())
if awords > 300:
    sys.exit("ABORT: abstract %d words" % awords)
for n in range(1, 6):
    if out.count("**Table %d." % n) != 1:
        sys.exit("ABORT: Table %d caption count != 1" % n)
tpos = [out.index("Table %d" % n) for n in range(1, 6)]
if tpos != sorted(tpos):
    sys.exit("ABORT: table citations not ascending")

OUT.write_text(out, encoding="utf-8")
print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    references = 1..22 (abstract removed, thesis = 5)")
print("    abstract words = %d" % awords)
