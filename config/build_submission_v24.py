"""Build submission copy v2.4 from v2.3 (Round 10: quantify the only independent test).

Round 9 removed the ATS abstract and left the M.Sc. thesis as the sole human
BALF source. That fixed the citation problem but exposed a second one, visible
only when the replication table is read cell by cell:

`draft/manuscript/submission/supplementary/S7_Table.tsv` has 34 rows in four
source tiers. Exactly ONE row is `INDEPENDENT_NON_UKB` with an estimable
effect -- ENPP2-PLT against Gieger 2011 (`ieu-a-1008`), 3 of 5 instruments
available, n = 66,867, p = 0.949776. The other two `INDEPENDENT_NON_UKB` rows
(HMOX1-FER, TLR2-FER against `ieu-a-1050`) have zero instrument coverage and
produce no estimate at all. Every remaining tier either contains UK Biobank
(`UKB_CONTAINING_DISTINCT`), is cross-ancestry with 15 of 20 rows uninterpretable
for coverage (`CROSS_ANCESTRY_EAS`), or is an unverified source claim.

The single estimable independent test is also extremely imprecise: the stored
beta is -0.34327415 with SE 5.44978548, so the 95% CI runs from -11.024854 to
+10.338305 on that study's platelet scale. Calling that "the attempt was null"
is literally true but invites a reader to hear "we looked and it was not there".
It is a wide null and cannot distinguish no effect from a large one.

v2.4 therefore keeps every number and every claim but states the precision and
the n = 1 structure inside Limitations item 4, and labels the result as an
absence of evidence rather than a failed replication. All values are read from
the S7 artefact at build time, never typed.

Run: python3 config/build_submission_v24.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.3.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.4.md"
S7 = SUB / "supplementary/S7_Table.tsv"

# ---------------------------------------------------------------------------
# Read the only estimable independent non-UKB cell from the artefact.
# ---------------------------------------------------------------------------
with open(S7, encoding="utf-8", newline="") as _fh:
    _s7 = [r for r in csv.DictReader(_fh, delimiter="\t")
           if r["source_tier"] == "INDEPENDENT_NON_UKB"]

_est = [r for r in _s7 if (r["p"] or "").strip()]
if len(_est) != 1:
    sys.exit("ABORT: expected exactly 1 estimable INDEPENDENT_NON_UKB cell, got %d"
             % len(_est))
_cell = _est[0]
_blank = [r for r in _s7 if not (r["p"] or "").strip()]
if len(_blank) != 2 or any(r["verdict"] != "NO_INSTRUMENT_COVERAGE" for r in _blank):
    sys.exit("ABORT: unexpected independent non-UKB cells without an estimate: %s"
             % [(r["gene"], r["outcome_id"], r["verdict"]) for r in _blank])

LO = float(_cell["effect_lo"])
HI = float(_cell["effect_hi"])
N_IV = int(_cell["n_iv"])
N_IV_TOTAL = int(_cell["n_iv_total"])
N = int(_cell["n"])
P = float(_cell["p"])

lo_s = ("%+.2f" % LO).replace("-", "\u2212")   # typographic minus, as elsewhere in the file
hi_s = "%+.2f" % HI                            # +10.34

# ---------------------------------------------------------------------------
# The one prose change.
# ---------------------------------------------------------------------------
OLD = ("4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no FDR survival; the 13 nominal hits may be chance.\n"
       "   Replication sources overlap UK Biobank, so the FDR-surviving result is a\n"
       "   technical rather than independent-sample replication; the genuinely\n"
       "   non-UK-Biobank attempt was null.\n")

NEW = ("4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no FDR survival; the 13 nominal hits may be chance.\n"
       "   Replication sources overlap UK Biobank, so the FDR-surviving result is a\n"
       "   technical rather than independent-sample replication. Only one\n"
       "   independent non-UK-Biobank test could be estimated at all, and it was\n"
       "   null as a wide null rather than as evidence of no effect: it rests on\n"
       "   one cohort (Gieger 2011), one outcome (platelet count) and %d of %d\n"
       "   instruments (n = %s), and its 95%% CI spans %s to %s on that study's\n"
       "   platelet scale. The other two independently tiered targets had no\n"
       "   usable instrument coverage and yielded no estimate. The absence of\n"
       "   independent replication is therefore an absence of evidence, not a\n"
       "   failed replication.\n" % (N_IV, N_IV_TOTAL, format(N, ","), lo_s, hi_s))

src = SRC.read_text(encoding="utf-8")
if src.count(OLD) != 1:
    sys.exit("ABORT: Limitations item 4 anchor occurs %d times (expected 1)"
             % src.count(OLD))
out = src.replace(OLD, NEW, 1)

# ---------------------------------------------------------------------------
# Assertions: nothing else may move.
# ---------------------------------------------------------------------------
heads = re.findall(r"^## (.+)$", out, flags=re.M)
expected_heads = ["Abstract", "Abbreviations", "1. Introduction",
                  "2. Materials and Methods", "3. Results", "4. Discussion",
                  "5. Limitations", "6. Data availability", "7. References",
                  "Supporting Information"]
if heads != expected_heads:
    sys.exit("ABORT: heading sequence mismatch: %s" % heads)

for token in ("conference abstract", "meeting abstract", "[abstract]"):
    if token in out:
        sys.exit("ABORT: stale abstract framing survives: %r" % token)

# Inside Limitations the old unqualified sentence must be gone and the
# quantified version present. The abstract keeps "attempt was null" -- it is
# true there and the abstract is at its word ceiling.
lim = out.split("## 5. Limitations", 1)[1].split("## 6. Data availability", 1)[0]
lim_flat = " ".join(lim.split())  # prose wraps; compare on normalised whitespace
if "non-UK-Biobank attempt was null." in lim:
    sys.exit("ABORT: unqualified 'attempt was null' sentence survives in Limitations")
for needle in ("one cohort (Gieger 2011)", "one outcome (platelet count)",
               "%d of %d" % (N_IV, N_IV_TOTAL), lo_s, hi_s,
               "absence of evidence, not a", "no usable instrument coverage"):
    if needle not in lim_flat:
        sys.exit("ABORT: quantified disclosure missing from Limitations: %r" % needle)
if "%.6f" % P not in out:
    sys.exit("ABORT: Gieger p value no longer reported in the body")

# Nothing else in the document may differ: putting the old item back must
# reproduce v2.3 byte for byte.
if out.replace(NEW, OLD, 1) != src:
    sys.exit("ABORT: build changed more than Limitations item 4")
_dline = (len(NEW.rstrip("\n").split("\n")) - len(OLD.rstrip("\n").split("\n")))

# Abstract, reference list and tables must be byte-identical to v2.3.
def _block(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]

for _s, _e in (("## Abstract\n", "## Abbreviations"),
               ("## 7. References", "## Supporting Information")):
    if _block(src, _s, _e) != _block(out, _s, _e):
        sys.exit("ABORT: %s block changed; Round 10 must not touch it" % _s.strip("# \n"))

refsec = _block(out, "## 7. References", "## Supporting Information")
rnums = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec)]
if rnums != list(range(1, 23)):
    sys.exit("ABORT: reference numbering is not 1..22: %s" % rnums)

abstract = _block(out, "## Abstract\n", "## Abbreviations")
awords = len(abstract.split())
if awords > 300:
    sys.exit("ABORT: abstract %d words" % awords)

for n in range(1, 6):
    if out.count("**Table %d." % n) != 1:
        sys.exit("ABORT: Table %d caption count != 1" % n)

OUT.write_text(out, encoding="utf-8")
print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    single independent cell: %s / %s, %d of %d instruments, n = %s"
      % (_cell["gene"], _cell["outcome_label"], N_IV, N_IV_TOTAL, format(N, ",")))
print("    CI written as %s to %s (p = %.6f)" % (lo_s, hi_s, P))
print("    net lines added = %d; abstract words = %d; references = 1..22"
      % (_dline, awords))
