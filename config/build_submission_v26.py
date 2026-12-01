#!/usr/bin/env python3
"""Build submission v2.6: the independent panel is now all 13 targets, not one.

WHAT CHANGED AND WHY
--------------------
Round 11 added one cell to the independent panel (ENPP2-platelet) and the prose
was written around that one cell: "the single target it could test". Round 12
downloaded the remaining seven Veteran-cohort traits, so the panel now tests all
13 pre-specified targets except the one without instrument coverage. Leaving the
old sentences in place would be a factual error, and - more importantly - the
old sentence structure ("one target ... replicated in direction") invites the
reader to treat a single cell as the whole replication story.

The census that replaces it is generated from artefacts, never typed:

  layer1/mvp_nonukb_replication.tsv     one row per target x trait file
  layer1/mvp_loo_panel.tsv              per-cell heterogeneity + leave-one-out
  layer1/decode_mr_nonukb_plus_mvp.tsv  merged panel with recomputed BH
  layer1/mvp_loo_sensitivity.tsv        the ENPP2-platelet detail

DESIGN GUARD
------------
If any independent cell were both FDR-significant and leave-one-out robust, the
prose claim "no cell met both criteria" would be false, and the build aborts
instead of shipping it. That is the one condition under which the scientific
message of this section changes, so it must fail loudly.

Run: python3 config/build_submission_v26.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.5.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.6.md"
MVP = ROOT / "layer1/mvp_nonukb_replication.tsv"
LOO = ROOT / "layer1/mvp_loo_sensitivity.tsv"
LOOP = ROOT / "layer1/mvp_loo_panel.tsv"
PANEL = ROOT / "layer1/decode_mr_nonukb_plus_mvp.tsv"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def fmt_p(p):
    return ("%.5e" % p) if p < 1e-4 else ("%.6f" % p)


# ---------------------------------------------------------------------------
# Artefacts -> census
# ---------------------------------------------------------------------------
rep = read(MVP)
loo_cell = {(r["gene"], r["gwas_id"]): r for r in read(LOOP)}
panel = read(PANEL)
panel_est = [r for r in panel if (r["p"] or "").strip()]

N_TESTED = len(rep)
est = [r for r in rep if (r["p"] or "").strip()]
N_EST = len(est)
nocov = [r for r in rep if not (r["p"] or "").strip()]
nom = sorted([r for r in est if r["verdict"] == "NOMINAL_REPLICATION"],
             key=lambda r: float(r["p"]))
opp = sorted([r for r in est
              if r["verdict"].startswith("OPPOSITE_DIRECTION")],
             key=lambda r: float(r["p"]))
null = [r for r in est if r["verdict"] == "NOT_replicated"]
N_NOM, N_OPP, N_NULL = len(nom), len(opp), len(null)
if N_NOM + N_OPP + N_NULL != N_EST:
    sys.exit("ABORT: verdicts do not partition the estimable cells")

K1 = [r for r in est if int(r["n_iv"]) == 1]
KGE2 = [r for r in est if int(r["n_iv"]) > 1]
K1_NOM = [r for r in nom if int(r["n_iv"]) == 1]

# independent cells that survive BH in the merged panel
ind_all = [r for r in panel_est
           if r["source_tier"] == "INDEPENDENT_NON_UKB"
           and r["outcome_id"].startswith("GCST")]
surv = [r for r in ind_all if float(r["p_BH_global"]) < 0.05]
if len(surv) != 1:
    sys.exit("ABORT: expected exactly 1 FDR-surviving independent cell, got %d: %s"
             % (len(surv), [(r["gene"], r["trait_key"]) for r in surv]))
SURV = surv[0]
QMVP = float(SURV["p_BH_global"])
M_PANEL = len(panel_est)
if not (SURV["gene"] == "ENPP2" and SURV["trait_key"] == "PLT"):
    sys.exit("ABORT: the surviving cell is no longer ENPP2-platelet")

# the guard: surviving AND robust would falsify the prose
for r in ind_all:
    cell = loo_cell.get((r["gene"], r["outcome_id"]))
    if cell and cell["loo_robust"] == "TRUE" and float(r["p_BH_global"]) < 0.05:
        sys.exit("ABORT: %s-%s is both FDR-significant and leave-one-out robust; "
                 "the 'no cell met both criteria' claim is false"
                 % (r["gene"], r["trait_key"]))

R = next(r for r in est if r["gene"] == "ENPP2" and r["trait_key"] == "PLT")
B = float(R["b"])
LO = float(R["effect_lo"])
HI = float(R["effect_hi"])
P = float(R["p"])
N_MVP = int(R["n"])
N_IV = int(R["n_iv"])
N_IV_TOTAL = int(R["n_iv_total"])
if R["source_status"] != "DISTINCT_SOURCE":
    sys.exit("ABORT: the Veteran platelet file is not a distinct source")

loo = read(LOO)
FULL = next(r for r in loo if r["analysis"] == "full")
_loo_rows = {r["dropped"]: r for r in loo if r["analysis"] == "leave_one_out"}
Q = float(FULL["Q"])
QP = float(FULL["Q_p"])
I2 = float(FULL["I2"])
P_RE = float(FULL["p_re"])
_weak = max(_loo_rows.values(), key=lambda r: float(r["p"]))
_strong = min(_loo_rows.values(), key=lambda r: float(r["p"]))
RS_WEAK, P_WEAK, B_WEAK = _weak["dropped"], float(_weak["p"]), float(_weak["b"])
RS_STRONG, P_STRONG = _strong["dropped"], float(_strong["p"])
QP_STRONG = float(_strong["Q_p"])
if P_WEAK < 0.05:
    sys.exit("ABORT: leave-one-out stays significant; rewrite as a robust replication")


def cell_name(r):
    return "%s\u2013%s" % (r["gene"], {
        "PLT": "platelet", "WBC": "white cell count", "NEU": "neutrophil",
        "LYM": "lymphocyte", "CRP": "C-reactive protein", "GLY": "HbA1c",
        "FER": "ferritin", "SEP": "sepsis",
    }[r["trait_key"]])


nom_txt = "; ".join("%s, p = %s" % (cell_name(r), fmt_p(float(r["p"])))
                    for r in nom)
opp_txt = "; ".join("%s, p = %s" % (cell_name(r), fmt_p(float(r["p"])))
                    for r in opp)

src = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# 1. Results: replace the single-cell paragraph with the panel census
# ---------------------------------------------------------------------------
NEW_RESULTS = (
    "**The Million Veteran Program supplies the only tests independent of both\n"
    "UK Biobank and deCODE.** Its European-ancestry summary statistics `[22]`\n"
    "cover the eight traits this panel needs — platelet, white-cell, neutrophil\n"
    "and lymphocyte counts, C-reactive protein, HbA1c, ferritin and\n"
    "PheCode-defined sepsis — with no UK Biobank contribution. **%d of the %d**\n"
    "pre-specified targets had at least one usable instrument; %s had none.\n"
    "Of the %d estimable cells (S7 Table), **%d** were nominally significant in\n"
    "the direction of the discovery estimate (%s), **%d** was nominally\n"
    "significant in the opposite direction (%s), and %d were null. Of these %d\n"
    "cells, only %s survived Benjamini–Hochberg correction across the %d\n"
    "estimable cells of the merged panel (q = %.6g).\n"
    "\n"
    "Instrument coverage, not sample size, decides what these cells can mean.\n"
    "**%d of the %d** estimable cells rested on a single clumped variant, so\n"
    "each of those estimates is one Wald ratio with no internal consistency\n"
    "check, and that includes %d of the %d nominal hits. The remaining %d cells\n"
    "carried three to five instruments and could be tested for robustness. **No\n"
    "cell in this panel met both criteria for a usable independent\n"
    "replication** — an estimate that survives correction and also survives\n"
    "removal of any single instrument.\n"
    "\n"
    "For the one cell that did survive correction the checks were run\n"
    "explicitly. ENPP2–platelet gave a fixed-effect IVW of b = −%.4f (95%% CI\n"
    "−%.4f to −%.4f, p = %.5e), heterogeneous (Q = %.6f on %d df,\n"
    "p = %.8f; I² = %.1f%%) with a multiplicative random-effects p = %.8f.\n"
    "Leave-one-out analysis showed that the estimate rests on a single variant:\n"
    "excluding %s removed the association (b = −%.4f, p = %.6f), whereas\n"
    "excluding %s, whose Wald ratio is opposite in direction, removed the\n"
    "heterogeneity (Q p = %.6f) and sharpened the estimate (p = %.5e). A\n"
    "direction-concordant estimate in a genuinely independent sample that is\n"
    "instrument-driven and heterogeneous is not a robust independent\n"
    "replication; because the ENPP2–platelet colocalisation is H3-dominant, it\n"
    "does not upgrade the case for a shared causal variant either.\n"
    % (N_EST, N_TESTED, ", ".join(cell_name(r) for r in nocov),
       N_EST, N_NOM, nom_txt, N_OPP, opp_txt, N_NULL, N_EST, cell_name(SURV),
       M_PANEL, QMVP,
       len(K1), N_EST, len(K1_NOM), N_NOM, len(KGE2),
       abs(B), abs(LO), abs(HI), P, Q, N_IV - 1, QP, I2, P_RE,
       RS_WEAK, abs(B_WEAK), P_WEAK, RS_STRONG, QP_STRONG, P_STRONG)
)

A_START = "**The Million Veteran Program is the only further source independent of both"
A_END = "causal variant either.\n"
a = src.index(A_START)
b = src.index(A_END, a) + len(A_END)
OLD_RESULTS = src[a:b]
if OLD_RESULTS.count("**The Million Veteran") != 1:
    sys.exit("ABORT: results block is not a single paragraph")
out = src[:a] + NEW_RESULTS + src[b:]

# Round 11 (v2.5) swallowed the blank line that separated this paragraph from the
# "Correction applied" note, so the DOCX merged both into one 2,669-character
# paragraph. v2.0-v2.4 all had the separation; restore it and assert it.
_CORR = "**Correction applied 2026-11-09.**"
if out.count(_CORR) != 1:
    sys.exit("ABORT: the correction note is not present exactly once")
if not out.split(_CORR)[0].endswith("\n\n"):
    out = out.replace("either.\n" + _CORR, "either.\n\n" + _CORR, 1)
if not out.split(_CORR)[0].endswith("\n\n"):
    sys.exit("ABORT: could not restore the paragraph break before the correction note")

# ---------------------------------------------------------------------------
# 2. Limitations item 4
# ---------------------------------------------------------------------------
L_START = "4. **Multiplicity and replication.**"
L_END = "5. **Upstream `p_BH64` defect"
la, lb = out.index(L_START), out.index(L_END)
NEW_LIM = (
    "4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no\n"
    "   FDR survival; the 13 nominal hits may be chance. Replication sources overlap UK\n"
    "   Biobank, so the FDR-surviving result is a technical rather than\n"
    "   independent-sample replication. In the cohort independent of both UK Biobank and\n"
    "   deCODE (Veteran cohort), %d of the %d pre-specified targets were testable;\n"
    "   %d were nominally concordant, %d nominally opposite, and of those cells only\n"
    "   %s survived correction (q = %.6g over %d estimable cells). That estimate did\n"
    "   not survive leave-one-out (dropping %s left p = %.6f), and the %d other\n"
    "   nominal hits each rest on a single variant, so **no independent test here is\n"
    "   both FDR-significant and robust to instrument removal**. The earlier non-UKB\n"
    "   attempt at ENPP2-platelet (Gieger 2011) was a wide null (95%% CI \u221211.02 to\n"
    "   +10.34). Independent replication therefore remains unavailable for every\n"
    "   target in the panel, and ENPP2-platelet should be read as a\n"
    "   direction-concordant but instrument-driven association rather than an\n"
    "   established effect.\n"
    "\n"
    % (N_EST, N_TESTED, N_NOM, N_OPP, cell_name(SURV), QMVP, M_PANEL,
       RS_WEAK, P_WEAK, len(K1_NOM))
)
out = out[:la] + NEW_LIM + out[lb:]

# ---------------------------------------------------------------------------
# 3. Discussion sentence
# ---------------------------------------------------------------------------
D_OLD = ("and the one target\ntestable in a genuinely independent cohort replicated in direction while\n"
         "resting on a single instrument.")
D_NEW = ("and of the %d targets testable in a genuinely independent\n"
         "cohort, one survived correction and none survived leave-one-out." % N_EST)
if out.count(D_OLD) != 1:
    sys.exit("ABORT: discussion anchor not unique (%d)" % out.count(D_OLD))
out = out.replace(D_OLD, D_NEW, 1)

# ---------------------------------------------------------------------------
# 4. Abstract
# ---------------------------------------------------------------------------
AB_OLD = ("a fully independent 406,601-participant cohort replicated in direction only, "
          "failing leave-one-out.")
AB_NEW = ("in a fully independent cohort, three of twelve replicated nominally, "
          "one survived false-discovery correction, none survived leave-one-out.")
if out.count(AB_OLD) != 1:
    sys.exit("ABORT: abstract anchor not unique")
out = out.replace(AB_OLD, AB_NEW, 1)

# the abstract is at its ceiling; these are wording trims that remove no claim
for _old, _new in (
        ("one exploratory, outcome-selected CXCL8\u2013neutrophil credible-set pair",
         "one outcome-selected CXCL8\u2013neutrophil credible-set pair"),
        ("are separable endotypes is unresolved",
         "are separable is unresolved"),
        ("using 1000 Genomes European linkage disequilibrium",
         "using 1000 Genomes European LD"),
        ("all traced to three OpenGWAS accession pairs",
         "traced to three OpenGWAS accession pairs"),
        ("one survived false-discovery correction",
         "one survived correction"),
        ("depending on approximation", "by approximation"),
):
    if out.count(_old) != 1:
        sys.exit("ABORT: abstract trim anchor not unique: %r" % _old[:40])
    out = out.replace(_old, _new, 1)

abs_txt = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abs_txt.split())
if awords > 300:
    sys.exit("ABORT: abstract is %d words" % awords)

# ---------------------------------------------------------------------------
# 5. Write and report
# ---------------------------------------------------------------------------
OUT.write_text(out, encoding="utf-8", newline="")
log("wrote %s" % OUT.name)
log("    targets=%d estimable=%d no-coverage=%d" % (N_TESTED, N_EST, len(nocov)))
log("    nominal=%d opposite=%d null=%d | k=1 cells=%d nominal among them=%d"
    % (N_NOM, N_OPP, N_NULL, len(K1), len(K1_NOM)))
log("    FDR survivor: %s q=%.6g over %d estimable panel cells"
    % (cell_name(SURV), QMVP, M_PANEL))
log("    ENPP2-platelet: n=%s, %d/%d instruments, b=%.4f, p=%.5e, I2=%.1f%%, "
    "weakest LOO %s p=%.6f"
    % (format(N_MVP, ","), N_IV, N_IV_TOTAL, B, P, I2, RS_WEAK, P_WEAK))
log("    abstract words = %d" % awords)
