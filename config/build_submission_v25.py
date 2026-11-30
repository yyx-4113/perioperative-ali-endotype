"""Build submission copy v2.5 from v2.4 (Round 11: add a genuinely independent cohort).

WHAT CHANGED IN THE SCIENCE
---------------------------
Round 10 could only say that the single estimable independent non-UK-Biobank
test was a wide null. Round 11 stops hedging and adds a second source that is
independent of BOTH the UK Biobank-shaped discovery data and the Icelandic
deCODE exposure data:

    Verma A et al. Science 2024;385(eadj1182), VA Million Veteran Program,
    GWAS Catalog GCST90476296, platelet count (maximum of repeated measures,
    inverse-normal transformed), 406,601 European-ancestry participants.

The file was fetched byte-exactly (611,797,086 bytes, md5
017d9cb9ffd59159e1a7cfe6357bcec3) and scanned locally; all five clumped ENPP2
instruments are present.

WHAT THE RESULT ACTUALLY IS (and why the wording is careful)
------------------------------------------------------------
Fixed-effect IVW: b = -0.0797, 95% CI -0.1107 to -0.0488, p = 4.47695e-07.
That number alone would be a headline. Three checks say it must not be one:

  * heterogeneity: Q = 14.608239 on 4 df (p = 0.00558669), I^2 = 72.6%, so the
    fixed-effect variance is anti-conservative; multiplicative random effects
    give p = 0.00826075;
  * leave-one-out: dropping rs7829390 (the one common variant, MAF 0.39)
    removes the association (b = -0.0423, p = 0.164193);
  * instrument-level direction: rs10109973 has an opposite-direction Wald
    ratio and is what generates most of the heterogeneity - dropping it gives
    Q p = 0.321431 and p = 5.09775e-09.

So the honest description is "direction-concordant replication in a genuinely
independent sample that is instrument-driven and heterogeneous, not a robust
independent replication". Because the ENPP2-platelet colocalisation is
H3-dominant, it also does not upgrade the shared-causal-variant claim.

Everything numeric below is read from the artefacts, never typed:
  layer1/mvp_nonukb_replication.tsv
  layer1/mvp_loo_sensitivity.tsv

Run: python3 config/build_submission_v25.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.4.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.5.md"
REFS = ROOT / "draft/manuscript/references_verified_final_v4.tsv"
MVP = ROOT / "layer1/mvp_nonukb_replication.tsv"
LOO = ROOT / "layer1/mvp_loo_sensitivity.tsv"
PANEL = ROOT / "layer1/decode_mr_nonukb_plus_mvp.tsv"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------------------
# Artefacts -> the exact numbers that go into the prose
# ---------------------------------------------------------------------------
with open(MVP, encoding="utf-8") as fh:
    _rows = [r for r in csv.DictReader(fh, delimiter="\t") if r["gene"] == "ENPP2"]
if len(_rows) != 1:
    sys.exit("ABORT: expected exactly 1 ENPP2 row in the MVP artefact")
R = _rows[0]
B = float(R["b"])
LO = float(R["effect_lo"])
HI = float(R["effect_hi"])
P = float(R["p"])
N_MVP = int(R["n"])
N_IV = int(R["n_iv"])
N_IV_TOTAL = int(R["n_iv_total"])
if R["source_tier"] != "INDEPENDENT_NON_UKB" or R["source_status"] != "DISTINCT_SOURCE":
    sys.exit("ABORT: MVP row is not an independent distinct source")
if N_IV != N_IV_TOTAL:
    sys.exit("ABORT: expected full instrument coverage, got %d/%d" % (N_IV, N_IV_TOTAL))

with open(PANEL, encoding="utf-8") as fh:
    _panel = list(csv.DictReader(fh, delimiter="\t"))
_est = [r for r in _panel if (r["p"] or "").strip()]
_mvp = [r for r in _panel if r["outcome_id"] == R["outcome_id"]
        and r["gene"] == "ENPP2" and r["trait_key"] == "PLT"]
if len(_mvp) != 1 or not _mvp[0]["p_BH_global"]:
    sys.exit("ABORT: MVP cell missing from the merged panel or has no q")
QMVP = float(_mvp[0]["p_BH_global"])
M_PANEL = len(_est)
if QMVP >= 0.05:
    sys.exit("ABORT: MVP cell no longer survives BH; the prose claims it does")

with open(LOO, encoding="utf-8") as fh:
    _loo = list(csv.DictReader(fh, delimiter="\t"))
FULL = next(r for r in _loo if r["analysis"] == "full")
RE = next(r for r in _loo if r["analysis"] == "random_effects")
_loo_rows = {r["dropped"]: r for r in _loo if r["analysis"] == "leave_one_out"}
Q = float(FULL["Q"])
QP = float(FULL["Q_p"])
I2 = float(FULL["I2"])
P_RE = float(FULL["p_re"])
SE_RE = float(FULL["se_re"])

# the instrument whose removal tells us the estimate is not robust, and the one
# whose removal shows where the heterogeneity comes from -- chosen from the
# artefact, not from memory: weakest LOO and best LOO respectively.
_weak = max(_loo_rows.values(), key=lambda r: float(r["p"]))
_strong = min(_loo_rows.values(), key=lambda r: float(r["p"]))
RS_WEAK, P_WEAK = _weak["dropped"], float(_weak["p"])
B_WEAK = float(_weak["b"])
RS_STRONG, P_STRONG = _strong["dropped"], float(_strong["p"])
QP_STRONG = float(_strong["Q_p"])
# If every leave-one-out fit stays significant, the "instrument-driven" wording
# would be wrong and the build must stop rather than ship a false caveat.
if P_WEAK < 0.05:
    sys.exit("ABORT: leave-one-out stays significant; rewrite as a robust replication")

REF_VERMA = "22"
REF_LIU_OLD = "22"
REF_LIU_NEW = "23"

src = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# 1. Results: a new paragraph for the independent cohort
# ---------------------------------------------------------------------------
NEW_RESULTS = (
    "**The Million Veteran Program is the only further source independent of both\n"
    "UK Biobank and deCODE.** Its European-ancestry platelet GWAS `[22]`\n"
    "(%s participants, no UK Biobank contribution) supplied **%d of %d** ENPP2\n"
    "instruments. The fixed-effect IVW was directionally concordant\n"
    "(b = \u2212%.4f, 95%% CI \u2212%.4f to \u2212%.4f, p = %.5e) and survives BH across\n"
    "the %d estimable cells of this panel (q = %.6g), but the instruments\n"
    "were heterogeneous (Q = %.6f on 4 df, p = %.8f; I\u00b2 = %.1f%%) and a\n"
    "multiplicative random-effects variance gave p = %.8f. Leave-one-out analysis\n"
    "showed that the estimate rests on a single variant: excluding %s removed the\n"
    "association (b = \u2212%.4f, p = %.6f), whereas excluding %s, whose Wald ratio is\n"
    "opposite in direction, removed the heterogeneity (Q p = %.6f) and sharpened\n"
    "the estimate (p = %.5e). This is a direction-concordant replication in a\n"
    "genuinely independent sample that is instrument-driven and heterogeneous,\n"
    "not a robust independent replication; because the ENPP2\u2013platelet\n"
    "colocalisation is H3-dominant, it does not upgrade the case for a shared\n"
    "causal variant either.\n"
    % (format(N_MVP, ","), N_IV, N_IV_TOTAL, abs(B), abs(LO), abs(HI), P,
       M_PANEL, QMVP,
       Q, QP, I2, P_RE, RS_WEAK, abs(B_WEAK), P_WEAK, RS_STRONG, QP_STRONG,
       P_STRONG)
)

ANCHOR_RESULTS = ("UK Biobank overlap therefore makes the nominal results "
                  "**technical/analytical replication, not independent-sample "
                  "replication**.\n\n")
n = src.count(ANCHOR_RESULTS)
if n != 1:
    sys.exit("ABORT: results anchor occurs %d times" % n)
out = src.replace(ANCHOR_RESULTS, ANCHOR_RESULTS + NEW_RESULTS, 1)

# ---------------------------------------------------------------------------
# 2. Results correction paragraph: the blanket "non-UKB result is null"
# ---------------------------------------------------------------------------
OLD_TAIL = ("The\nsingle survivor remains a UK Biobank-overlapping distinct-source *technical*\n"
            "replication, not independent-sample replication; the genuinely non-UKB result\n"
            "is null.\n")
NEW_TAIL = ("The\nsingle survivor remains a UK Biobank-overlapping distinct-source *technical*\n"
            "replication, not independent-sample replication; in the two genuinely\n"
            "non-UKB sources the Gieger 2011 test was a wide null and the Veteran\n"
            "cohort replicated in direction only (above).\n")
if out.count(OLD_TAIL) != 1:
    sys.exit("ABORT: correction-paragraph tail not unique")
out = out.replace(OLD_TAIL, NEW_TAIL, 1)

# ---------------------------------------------------------------------------
# 3. Discussion: the sentence that generalised from the null
# ---------------------------------------------------------------------------
OLD_DISC = ("The replication panel adds one distinct-source result that\n"
            "survives BH(64); because the cohorts overlap UK Biobank and the\n"
            "genuinely non-UKB attempt was null, it is a technical replication, not\n"
            "independent-sample replication.")
NEW_DISC = ("The replication panel adds one distinct-source result that\n"
            "survives BH(64); because the cohorts overlap UK Biobank it is a technical\n"
            "replication, not independent-sample replication, and the one target\n"
            "testable in a genuinely independent cohort replicated in direction while\n"
            "resting on a single instrument.")
if out.count(OLD_DISC) != 1:
    sys.exit("ABORT: discussion anchor not unique")
out = out.replace(OLD_DISC, NEW_DISC, 1)

# ---------------------------------------------------------------------------
# 4. Limitations item 4 -- replaces the Round 10 "absence of evidence" text
# ---------------------------------------------------------------------------
OLD_LIM = ("4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no FDR survival; the 13 nominal hits may be chance.\n"
           "   Replication sources overlap UK Biobank, so the FDR-surviving result is a\n"
           "   technical rather than independent-sample replication. Only one\n"
           "   independent non-UK-Biobank test could be estimated at all, and it was\n"
           "   null as a wide null rather than as evidence of no effect: it rests on\n"
           "   one cohort (Gieger 2011), one outcome (platelet count) and 3 of 5\n"
           "   instruments (n = 66,867), and its 95% CI spans \u221211.02 to +10.34 on that study's\n"
           "   platelet scale. The other two independently tiered targets had no\n"
           "   usable instrument coverage and yielded no estimate. The absence of\n"
           "   independent replication is therefore an absence of evidence, not a\n"
           "   failed replication.\n")
NEW_LIM = ("4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no FDR survival; the 13 nominal hits may be chance.\n"
           "   Replication sources overlap UK Biobank, so the FDR-surviving result is a\n"
           "   technical rather than independent-sample replication. One pre-specified\n"
           "   target, ENPP2\u2013platelet, could also be tested in a cohort independent of\n"
           "   both UK Biobank and deCODE (Veteran cohort, %s European-ancestry\n"
           "   participants, %d of %d instruments). It was directionally concordant\n"
           "   (p = %.5e fixed effect) but heterogeneous (I\u00b2 = %.1f%%) and did not\n"
           "   survive leave-one-out: dropping the single common instrument left\n"
           "   p = %.6f. The earlier non-UKB attempt at the same target (Gieger 2011)\n"
           "   was a wide null (95%% CI \u221211.02 to +10.34). Every other target remains\n"
           "   untested outside UK Biobank because the remaining distinct-source GWAS\n"
           "   have no usable instrument coverage, so independent replication is\n"
           "   available for one target, and that one is instrument-driven.\n"
           % (format(N_MVP, ","), N_IV, N_IV_TOTAL, P, I2, P_WEAK))
if out.count(OLD_LIM) != 1:
    sys.exit("ABORT: Limitations item 4 anchor not unique")
out = out.replace(OLD_LIM, NEW_LIM, 1)

# ---------------------------------------------------------------------------
# 5. Abstract: the clause that said the non-UKB attempt was simply null
# ---------------------------------------------------------------------------
OLD_ABS = ("one distinct-source \n"
           "technical replication survives but overlaps UK Biobank, and the genuinely non-UK-Biobank attempt was null.")
NEW_ABS = ("one distinct-source technical replication survives but overlaps UK Biobank; a\n"
           "fully independent %s-participant cohort replicated in direction only, failing\n"
           "leave-one-out." % format(N_MVP, ","))
if out.count(OLD_ABS) != 1:
    # the line break above may differ; fall back to a whitespace-tolerant probe
    m = re.search(r"one distinct-source\s+technical replication survives but overlaps UK Biobank, "
                  r"and the genuinely non-UK-Biobank attempt was null\.", out)
    if not m:
        sys.exit("ABORT: abstract clause not found")
    out = out[:m.start()] + re.sub(r"\s+", " ", NEW_ABS) + out[m.end():]
else:
    out = out.replace(OLD_ABS, NEW_ABS, 1)

# The replacement is longer than what it replaced; the abstract is at its
# ceiling, so three cosmetic trims pay for it without losing any claim.
for _old, _new in (
        ("was reformulated post hoc after all analyses were complete and is disclosed:",
         "was reformulated post hoc after all analyses and is disclosed:"),
        ("with binary-outcome power calculations and reporting guided by STROBE-MR",
         "with binary-outcome power calculations and STROBE-MR reporting"),
        ("whereas official multi-signal analysis identified",
         "whereas multi-signal analysis identified")):
    if out.count(_old) != 1:
        sys.exit("ABORT: abstract trim anchor not unique: %r" % _old[:40])
    out = out.replace(_old, _new, 1)

# ---------------------------------------------------------------------------
# 6. Supporting Information caption, data availability, cover letter
# ---------------------------------------------------------------------------
OLD_S7 = ("**S7 Table. All non-UK-Biobank replication attempts.** Every source, including the null Gieger 2011 platelet result.")
NEW_S7 = ("**S7 Table. All non-UK-Biobank replication attempts.** Every source, including the null Gieger 2011 platelet result and the instrument-driven Veteran-cohort replication.")
if out.count(OLD_S7) != 1:
    sys.exit("ABORT: S7 caption not unique")
out = out.replace(OLD_S7, NEW_S7, 1)

OLD_DA = "the Guillen-Guio 2025 ARDS GWAS (GWAS Catalog GCST90700332)"
NEW_DA = ("the Guillen-Guio 2025 ARDS GWAS (GWAS Catalog GCST90700332); the Million Veteran "
          "Program platelet GWAS (GWAS Catalog GCST90476296, md5 "
          "017d9cb9ffd59159e1a7cfe6357bcec3)")
if out.count(OLD_DA) != 1:
    sys.exit("ABORT: data-availability anchor not unique")
out = out.replace(OLD_DA, NEW_DA, 1)

# ---------------------------------------------------------------------------
# 7. References: rebuild from the 23-row verified table
# ---------------------------------------------------------------------------
with open(REFS, encoding="utf-8", newline="") as fh:
    _refs = list(csv.DictReader(fh, delimiter="\t"))
if [int(r["n"]) for r in _refs] != list(range(1, 24)):
    sys.exit("ABORT: v4 reference table is not 1..23")
_ref_block = "\n".join("%d. %s" % (int(r["n"]), r["citation"].strip()) for r in _refs)

body, sep, tail = out.partition("## 7. References")
if not sep:
    sys.exit("ABORT: references heading missing")
_si = tail.split("## Supporting Information", 1)
if len(_si) != 2:
    sys.exit("ABORT: Supporting Information heading missing")

# Liu moves 22 -> 23; the new source takes 22.
if body.count("inflammatory hub genes `[22]`") != 1:
    sys.exit("ABORT: Liu citation anchor not unique")
body = body.replace("inflammatory hub genes `[22]`", "inflammatory hub genes `[23]`", 1)

out = (body + "## 7. References\n\n"
       + "References are numbered in order of first appearance.\n\n"
       + _ref_block + "\n\n---\n\n## Supporting Information" + _si[1])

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

refsec = out.split("## 7. References", 1)[1].split("## Supporting Information", 1)[0]
rnums = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec)]
if rnums != list(range(1, 24)):
    sys.exit("ABORT: reference numbering is not 1..23: %s" % rnums)
for needle in ("10.1126/science.adj1182", "39024449", "10.1038/nature10659",
               "hdl.handle.net/1993/39952"):
    if needle not in refsec:
        sys.exit("ABORT: reference entry missing: %s" % needle)

body2 = out.split("## 7. References", 1)[0]
cited = sorted({int(m) for m in re.findall(r"\[(\d+)\]", body2)})
uncited = [n for n in range(1, 24) if n not in cited]
if uncited:
    sys.exit("ABORT: references never cited: %s" % uncited)
first_at = {}
for n in range(1, 24):
    m = re.search(r"\[%d\]|reference %d\b" % (n, n), body2)
    if m:
        first_at[n] = m.start()
order = sorted(first_at, key=first_at.get)
if order != list(range(1, 24)):
    sys.exit("ABORT: first-appearance order is %s" % order)

abstract = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abstract.split())
if awords > 300:
    sys.exit("ABORT: abstract %d words (limit 300)" % awords)

for n in range(1, 6):
    if out.count("**Table %d." % n) != 1:
        sys.exit("ABORT: Table %d caption count != 1" % n)

# The stale blanket claim must be gone everywhere.
for stale in ("the genuinely non-UK-Biobank attempt was null",
              "the genuinely non-UKB result\nis null",
              "absence of evidence, not a\n   failed replication"):
    if stale in out:
        sys.exit("ABORT: stale claim survives: %r" % stale[:50])

OUT.write_text(out, encoding="utf-8")
log("OK: wrote %s" % OUT.relative_to(ROOT))
log("    MVP: n=%s, %d/%d instruments, b=%.4f (%.4f to %.4f), p=%.5e"
    % (format(N_MVP, ","), N_IV, N_IV_TOTAL, B, LO, HI, P))
log("    heterogeneity I2=%.1f%%, random-effects p=%.6g; weakest LOO %s p=%.4g"
    % (I2, P_RE, RS_WEAK, P_WEAK))
log("    abstract words = %d; references = 1..23" % awords)
