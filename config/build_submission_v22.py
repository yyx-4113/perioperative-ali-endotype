"""Build submission copy v2.2 from v2.1 (editorial review round 8).

Round 8 re-read the v2.1 manuscript against its own artifacts and against
PLOS production rules, and found six defects that survived seven rounds:

R8-1  Limitations item 5 lost the name of the repaired script: the sentence
      read "A rank/index misalignment in <blank> had scrambled the stored
      BH(64) column". The script is config/decode_mr_replication.py.
R8-2  Table 4's "OR (95% CI)" column carried only the CI; the point
      estimates from layer1/decode_mr_estimates.tsv were dropped, so a
      reader could not see the direction or magnitude of any null estimate.
R8-3  The genuinely non-UKB replication source (Gieger 2011 platelet GWAS,
      ieu-a-1008) was named in the Results without a reference entry.
R8-4  The reference list was not numbered in order of first appearance:
      the M.Sc. thesis (old ref 22) is cited in the Introduction, before
      old refs 16-21. Renumbered: thesis 22->6, old 6..20 -> 7..21,
      Gieger -> 22 (first cited in the Results), Liu 21->23.
R8-5  The declarations block had no Funding and no Competing interests
      statement; PLOS ONE requires both.
R8-6  Du 2021 was described as "1,637 cases" in Methods but as "1,250
      European cases" elsewhere; both are true (1,250 EUR + 387 AA), and
      the GWAS Catalog record (GCST012418) confirms no full summary
      statistics are downloadable, so both facts are now stated.

Every change is a span replacement with a uniqueness assertion, or a
single-pass regex renumbering of bracketed citations applied to the body
only. No estimate, threshold, region, test or correction family changes.

Run: python3 config/build_submission_v22.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.1.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.2.md"
TABLES = ROOT / "draft/manuscript/tables"
REFS_TSV = ROOT / "draft/manuscript/references_verified_final_v2.tsv"

src = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# R8-1 / R8-5 / R8-6: exact span replacements (each anchor must be unique).
# ---------------------------------------------------------------------------
SPAN_FIXES: list[tuple[str, str]] = [
    # R8-1: restore the script name lost from Limitations item 5.
    ("A rank/index misalignment in\n"
     "   had scrambled the stored BH(64) column",
     "A rank/index misalignment in\n"
     "   `config/decode_mr_replication.py` had scrambled the stored BH(64) column"),

    # R8-6: harmonise the Du 2021 denominators and state the registry fact.
    ("(Du 2021,\n`GCST012418`, 1,637 cases) has no publicly downloadable full summary statistics;",
     "(Du 2021,\n`GCST012418`, 1,637 total cases: 1,250 European and 387 African-American) is\n"
     "recorded in the GWAS Catalog as having no downloadable full summary statistics;"),

    # R8-5: PLOS declarations that were missing outright.
    ("**Registration.** This study was not prospectively registered. Two post hoc amendments (2026-11-07 estimator contract; 2026-11-08 primary question) are disclosed in Materials and Methods and Limitations.",
     "**Funding.** The author received no specific funding for this work.\n\n"
     "**Competing interests.** The author has declared that no competing interests exist.\n\n"
     "**Registration.** This study was not prospectively registered. Two post hoc amendments (2026-11-07 estimator contract; 2026-11-08 primary question) are disclosed in Materials and Methods and Limitations."),
]

out = src
for i, (old, new) in enumerate(SPAN_FIXES, 1):
    n = out.count(old)
    if n != 1:
        sys.exit("ABORT: span fix %d anchor occurs %d times (expected 1): %.100s"
                 % (i, n, old[:100]))
    out = out.replace(old, new, 1)

# ---------------------------------------------------------------------------
# R8-2: Table 4 must carry the OR point estimate, not just the interval.
# The old and new rows are both derived from the same TSV the v2.1 builder
# used, so the anchors match the built file byte for byte.
# ---------------------------------------------------------------------------
def read_tsv(name: str) -> list[dict[str, str]]:
    with open(TABLES / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

def read_layer1(name: str) -> list[dict[str, str]]:
    with open(ROOT / "layer1" / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))

def pp(value: str, digits: int = 6) -> str:
    return ("%." + str(digits) + "f") % float(value)

POWER_SENS = {r["protein_or_basis"]: r
              for r in read_layer1("power_approximation_sensitivity.tsv")
              if r["row_type"] == "protein"}

for r in read_tsv("table1_instruments_and_power.tsv"):
    if r["analysis_role"] == "POWER_PROJECTION":
        continue
    ci = "%s–%s" % (pp(r["OR_lo"], 3), pp(r["OR_hi"], 3))
    old_row = "| " + " | ".join([
        r["protein"], r["n_cis_leads_after_clumping"], r["n_iv_used"],
        r["method"].replace("_fixed", " (fixed)"), r["analysis_role"],
        r["R2_combined"], pp(r["min_detectable_OR_80pct_power"], 3),
        pp(POWER_SENS[r["protein"]]["mdor_logistic_delta"], 3), ci,
        pp(r["p"], 4)]) + " |"
    new_row = old_row.replace("| " + ci + " |",
                              "| %s (%s) |" % (pp(r["OR"], 3), ci))
    if new_row == old_row:
        sys.exit("ABORT: Table 4 row rewrite produced no change: %s" % old_row)
    n = out.count(old_row)
    if n != 1:
        sys.exit("ABORT: Table 4 row anchor occurs %d times: %s" % (n, old_row))
    out = out.replace(old_row, new_row, 1)

# ---------------------------------------------------------------------------
# R8-4: renumber in-text citations to order of first appearance, then R8-3:
# cite Gieger 2011 where it is named. re.sub scans the original text once,
# so a direct old->new mapping cannot double-substitute.
# ---------------------------------------------------------------------------
body, sep, tail = out.partition("## 7. References")
if not sep:
    sys.exit("ABORT: references heading missing")

for old, new in (("companion thesis (reference 22)", "companion thesis (reference 6)"),
                 ("(mRnd, reference 15)", "(mRnd, reference 16)")):
    if body.count(old) != 1:
        sys.exit("ABORT: textual citation anchor %r occurs %d times"
                 % (old, body.count(old)))
    body = body.replace(old, new, 1)

RENUM = {6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15,
         15: 16, 16: 17, 17: 18, 18: 19, 19: 20, 20: 21, 21: 23, 22: 6}
body = re.sub(r"\[(\d+)\]",
              lambda m: "[%d]" % RENUM.get(int(m.group(1)), int(m.group(1))),
              body)

gieger_anchor = "non-UKB cohort (Gieger 2011 platelet), ENPP2 gave"
if body.count(gieger_anchor) != 1:
    sys.exit("ABORT: Gieger mention not found exactly once")
body = body.replace(gieger_anchor,
                    "non-UKB cohort (Gieger 2011 platelet `[22]`), ENPP2 gave", 1)

# ---------------------------------------------------------------------------
# Rebuild the reference list from the renumbered 23-row verified table.
# ---------------------------------------------------------------------------
if not REFS_TSV.exists():
    sys.exit("ABORT: renumbered verified reference table missing: %s" % REFS_TSV)
with open(REFS_TSV, encoding="utf-8", newline="") as _fh:
    _rows = list(csv.DictReader(_fh, delimiter="\t"))
if [int(r["n"]) for r in _rows] != list(range(1, 24)):
    sys.exit("ABORT: renumbered verified reference table is not 1..23")
_ref_block = "\n".join("%d. %s" % (int(r["n"]), r["citation"].strip()) for r in _rows)

out = (body + "## 7. References\n\n"
       + "References are numbered in order of first appearance.\n\n"
       + _ref_block + "\n\n---\n\n## Supporting Information"
       + tail.split("## Supporting Information", 1)[1])

# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------
heads = re.findall(r"^## (.+)$", out, flags=re.M)
expected = ["Abstract", "Abbreviations", "1. Introduction",
            "2. Materials and Methods", "3. Results", "4. Discussion",
            "5. Limitations", "6. Data availability", "7. References",
            "Supporting Information"]
if heads != expected:
    sys.exit("ABORT: heading sequence mismatch\n got=%s\nwant=%s" % (heads, expected))

subsec = re.findall(r"^### (.+)$",
                    out.split("## 4. Discussion", 1)[1].split("## 5. Limitations", 1)[0],
                    flags=re.M)
want_sub = ["Principal interpretation",
            "Duplicate public sources can manufacture apparent replication",
            "Grading the evidence",
            "Relation to existing work",
            "A pipeline error that only recomputation caught",
            "What would change the conclusion",
            "Conclusion"]
if subsec != want_sub:
    sys.exit("ABORT: Discussion subsection order mismatch\n got=%s" % subsec)

for n in range(1, 6):
    if out.count("**Table %d." % n) != 1:
        sys.exit("ABORT: Table %d caption count != 1" % n)
table_pos = [out.index("Table %d" % n) for n in range(1, 6)]
if table_pos != sorted(table_pos):
    sys.exit("ABORT: Table first citations are not ascending: %s" % table_pos)

for n in range(1, 10):
    if out.count("**S%d Table." % n) != 1:
        sys.exit("ABORT: S%d Table caption count != 1" % n)
if out.count("**S1 Methods.") != 1:
    sys.exit("ABORT: S1 Methods caption count != 1")

abstract = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abstract.split())
if awords > 300 or re.search(r"\[\d+\]", abstract):
    sys.exit("ABORT: abstract has %d words / citations present" % awords)

refsec = out.split("## 7. References", 1)[1].split("## Supporting Information", 1)[0]
rnums = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec)]
if rnums != list(range(1, 24)):
    sys.exit("ABORT: reference numbering is not 1..23 contiguous: %s" % rnums)

body2 = out.split("## 7. References", 1)[0]
cited = sorted({int(m) for m in re.findall(r"\[(\d+)\]", body2)})
uncited = [n for n in range(1, 24) if n not in cited]
if uncited:
    sys.exit("ABORT: references listed but never cited in body: %s" % uncited)
stray = [n for n in cited if not 1 <= n <= 23]
if stray:
    sys.exit("ABORT: citation numbers outside 1..23: %s" % stray)

# First-appearance order must be 1..23 (Vancouver numbering). A textual
# "reference N" counts as an appearance on the same footing as "[N]".
first_at = {}
for n in range(1, 24):
    m = re.search(r"\[%d\]|reference %d\b" % (n, n), body2)
    if m:
        first_at[n] = m.start()
order = sorted(first_at, key=first_at.get)
if order != list(range(1, 24)):
    sys.exit("ABORT: first-appearance order is %s, expected 1..23" % order)

for token, why in [
    ("reference 22", "stale thesis number survives"),
    ("(mRnd, reference 15)", "stale Brion number survives"),
    ("misalignment in\n   had scrambled", "Limitations script name still missing"),
    ("config/decode_mr_replication.py", None),  # must be PRESENT (checked below)
]:
    if why and token in body2:
        sys.exit("ABORT: %s" % why)
if "config/decode_mr_replication.py" not in out:
    sys.exit("ABORT: repaired script name missing from Limitations")
if "10.1038/nature10659" not in refsec or "Gieger C, Radhakrishnan A" not in refsec:
    sys.exit("ABORT: Gieger 2011 reference entry missing")
if "`[22]`) , ENPP2" in body2 or "(Gieger 2011 platelet)," in body2:
    sys.exit("ABORT: Gieger citation insertion failed")
if "0.727 (0.286–1.848)" not in out or "3.179 (0.163–61.848)" not in out:
    sys.exit("ABORT: Table 4 still lacks OR point estimates")
if "**Funding.** The author received no specific funding for this work." not in out:
    sys.exit("ABORT: Funding statement missing")
if "**Competing interests.** The author has declared that no competing interests exist." not in out:
    sys.exit("ABORT: Competing interests statement missing")
if "1,637 total cases: 1,250 European and 387 African-American" not in out:
    sys.exit("ABORT: Du 2021 denominators not harmonised")

OUT.write_text(out, encoding="utf-8")
print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    abstract words = %d (PLOS limit 300)" % awords)
print("    references = 1..23 in first-appearance order")
print("    Table 4 rows = 8 with OR point estimates")
