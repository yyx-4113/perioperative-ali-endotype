#!/usr/bin/env python3
"""Build submission v2.7: separate same-analyte replication from analyte substitution.

WHAT CHANGED AND WHY
--------------------
Round 13 audited the manuscript against its own artefacts rather than against its
own prose, and found seven defects. Two of them are substantive.

(1) ANALYTE SUBSTITUTION WAS COUNTED AS A REPLICATION TEST.
    The discovery-side trait behind trait_key GLY is ebi-a-GCST90092821, which the
    GWAS Catalog and S1 Table both name *Glycoprotein acetyls (GlycA)*. The Veteran
    panel has no GlycA file; it has HbA1c (GCST90475091). v2.6 paired the two and
    called the result "ENPP2-HbA1c ... nominally significant in the opposite
    direction", then counted it inside "12 of 13 pre-specified targets". That is a
    cross-analyte substitution reported as a failed replication. GlycA and HbA1c are
    different molecules with different genetic architectures, so the discordance
    says nothing about whether ENPP2-GlycA replicates. The census is now
    11 same-analyte testable + 1 analyte-substituted + 1 without instrument, and the
    substituted cell is reported as a negative control, not as a direction failure.

(2) THE 44-CELL BH FAMILY WAS PRESENTED AS 44 TESTS.
    The merged panel's 44 estimable cells contain only 13 that are independent of
    both UK Biobank and deCODE; 8 are UK Biobank-containing, 20 are BioBank Japan
    cross-ancestry cells and 3 are sources whose independence could not be verified.
    BH over all 44 is conservative but assumes exchangeability that does not hold.
    A BH(13) over the genuinely independent cells is now computed from the artefact
    and reported beside it; the surviving cell is unchanged.

The other five are factual: a figure caption claiming the archived credible-set
indices were 0-based when they are stored 1-based; a Methods sentence promising
IVW only for >=3 instruments while a 2-instrument protein was analysed with IVW;
"19 leads across 8 MR-eligible proteins" when CD163 is a ninth protein with zero
leads; a Data availability paragraph listing one of eight Veteran accessions and
implying the frozen Zenodo version covers the final panel; and an ethics sentence
that did not say who determined the exemption.

DESIGN GUARD
------------
Every count below is derived from layer1/ artefacts. The build aborts if the
same-analyte and substituted cells stop partitioning the panel, if the surviving
cell moves, or if BH(13) changes which cell survives.

Run: python3 config/build_submission_v27.py
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.6.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.7.md"
MVP = ROOT / "layer1/mvp_nonukb_replication.tsv"
PANEL = ROOT / "layer1/decode_mr_nonukb_plus_mvp.tsv"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def fl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def bh(ps):
    n = len(ps)
    order = sorted(range(n), key=lambda i: ps[i])
    q = [0.0] * n
    prev = 1.0
    for rank in range(n, 0, -1):
        i = order[rank - 1]
        prev = min(prev, ps[i] * n / rank)
        q[i] = prev
    return q


# ---------------------------------------------------------------------------
# Census derived from artefacts
# ---------------------------------------------------------------------------
rep = read(MVP)
est = [r for r in rep if (r["p"] or "").strip()]
nocov = [r for r in rep if not (r["p"] or "").strip()]
N_TESTED, N_EST = len(rep), len(est)

# the discovery trait behind GLY is GlycA; the Veteran trait of the same key is HbA1c
GLY_MISMATCH = [r for r in est if r["trait_key"] == "GLY"]
if len(GLY_MISMATCH) != 1:
    sys.exit("ABORT: expected exactly one analyte-substituted cell, got %d" % len(GLY_MISMATCH))
SUBST = GLY_MISMATCH[0]
if SUBST["discovery_outcome_id"] != "ebi-a-GCST90092821":
    sys.exit("ABORT: the GLY discovery source is no longer the GlycA GWAS")
if SUBST["outcome_id"] != "GCST90475091":
    sys.exit("ABORT: the GLY replication source is no longer the HbA1c GWAS")

SAME = [r for r in est if r is not SUBST]
N_SAME = len(SAME)
nom = sorted([r for r in SAME if r["verdict"] == "NOMINAL_REPLICATION"], key=lambda r: fl(r["p"]))
opp_same = [r for r in SAME if r["verdict"].startswith("OPPOSITE_DIRECTION")]
null = [r for r in SAME if r["verdict"] == "NOT_replicated"]
N_NOM, N_OPP_SAME, N_NULL = len(nom), len(opp_same), len(null)
if N_NOM + N_OPP_SAME + N_NULL != N_SAME:
    sys.exit("ABORT: same-analyte verdicts do not partition the cells")
if N_OPP_SAME != 0:
    sys.exit("ABORT: a same-analyte cell is now direction-discordant; rewrite the prose")
if N_SAME + 1 + len(nocov) != N_TESTED:
    sys.exit("ABORT: 11+1+1 partition broke")

K1 = [r for r in SAME if int(r["n_iv"]) == 1]
K1_NOM = [r for r in nom if int(r["n_iv"]) == 1]
KGE2 = [r for r in SAME if int(r["n_iv"]) > 1]

# merged panel: full family (44) and independent-only family (13)
panel = [r for r in read(PANEL) if (r["p"] or "").strip()]
M_PANEL = len(panel)
ind = [r for r in panel if r["source_tier"] == "INDEPENDENT_NON_UKB"]
M_IND = len(ind)
# Round 13: the full 44-cell family has FOUR survivors, not one. Three of them are
# UK Biobank-containing cells (technical, participant-overlapping). v2.6 computed its
# guard on the independent subset only and then wrote "only X survived ... across the
# 44 estimable cells", which was false at the family level. Both are reported now.
surv44 = sorted([r for r in panel if fl(r["p_BH_global"]) < 0.05],
                key=lambda r: fl(r["p_BH_global"]))
if len(surv44) != 4:
    sys.exit("ABORT: expected 4 survivors over 44 cells, got %d" % len(surv44))
surv_ind = [r for r in surv44 if r["source_tier"] == "INDEPENDENT_NON_UKB"]
surv_ukb = [r for r in surv44 if r["source_tier"] == "UKB_CONTAINING_DISTINCT"]
if len(surv_ind) != 1 or len(surv_ukb) != 3:
    sys.exit("ABORT: survivor tiers changed (ind=%d ukb=%d)"
             % (len(surv_ind), len(surv_ukb)))
SURV = surv_ind[0]
if not (SURV["gene"] == "ENPP2" and SURV["trait_key"] == "PLT"):
    sys.exit("ABORT: independent survivor is no longer ENPP2-platelet")
Q44 = fl(SURV["p_BH_global"])


def qcell(r):
    return "%s, q = %.3g" % (cell_name(r), fl(r["p_BH_global"]))


ukb_txt = None  # filled in once cell_name() exists, below

q13 = bh([fl(r["p"]) for r in ind])
k = min(range(M_IND), key=lambda i: q13[i])
Q13 = q13[k]
if not (ind[k]["gene"] == "ENPP2" and ind[k]["trait_key"] == "PLT"):
    sys.exit("ABORT: BH over independent cells alone changes the surviving cell")
N_SURV13 = sum(1 for q in q13 if q < 0.05)
if N_SURV13 != 1:
    sys.exit("ABORT: BH(13) yields %d survivors" % N_SURV13)

tiers = {}
for r in panel:
    tiers[r["source_tier"]] = tiers.get(r["source_tier"], 0) + 1
T_UKB = tiers.get("UKB_CONTAINING_DISTINCT", 0)
T_EAS = tiers.get("CROSS_ANCESTRY_EAS", 0)
T_UNV = tiers.get("UNVERIFIED_NON_UKB_CLAIM", 0)
if M_IND + T_UKB + T_EAS + T_UNV != M_PANEL:
    sys.exit("ABORT: tier counts do not sum to the panel")

R = next(r for r in est if r["gene"] == "ENPP2" and r["trait_key"] == "PLT")
B, LO, HI, P = fl(R["b"]), fl(R["effect_lo"]), fl(R["effect_hi"]), fl(R["p"])
N_MVP, N_IV, N_IV_TOTAL = int(R["n"]), int(R["n_iv"]), int(R["n_iv_total"])
SUB_P = fl(SUBST["p"])
SUB_B = fl(SUBST["b"])

src = SRC.read_text(encoding="utf-8")


def cell_name(r):
    return "%s\u2013%s" % (r["gene"], {
        "PLT": "platelet", "WBC": "white cell count", "NEU": "neutrophil",
        "LYM": "lymphocyte", "CRP": "C-reactive protein", "GLY": "GlycA",
        "FER": "ferritin", "SEP": "sepsis",
    }[r["trait_key"]])


nom_txt = "; ".join("%s, p = %.5e" % (cell_name(r), fl(r["p"])) if fl(r["p"]) < 1e-4
                    else "%s, p = %.6f" % (cell_name(r), fl(r["p"])) for r in nom)
ukb_txt = "; ".join(qcell(r) for r in surv_ukb)

# ---------------------------------------------------------------------------
# 1. Results: the Veteran-cohort block
# ---------------------------------------------------------------------------
NEW = (
    "**The Million Veteran Program supplies the only tests independent of both\n"
    "UK Biobank and deCODE.** Its European-ancestry summary statistics `[22]`\n"
    "cover eight traits — platelet, white-cell, neutrophil and lymphocyte counts,\n"
    "C-reactive protein, HbA1c, ferritin and PheCode-defined sepsis — with no UK\n"
    "Biobank contribution. Seven of those eight are the same analytes the discovery\n"
    "panel tested; the eighth is not. GlycA has no Veteran file, and the closest\n"
    "available analyte, HbA1c, is a different molecule with a different genetic\n"
    "architecture, so the ENPP2\u2013GlycA target could only be tested on a surrogate.\n"
    "**%d of the %d** pre-specified targets were therefore testable on the same\n"
    "analyte, **1** only on a substituted analyte (ENPP2\u2013GlycA tested as HbA1c),\n"
    "and %s had no usable instrument. Sepsis is an electronic-health-record\n"
    "phenotype on both sides (PheCode 994.2 in the Veteran panel); neither is\n"
    "Sepsis-3, so that cell shares a definitional limitation with its discovery\n"
    "counterpart rather than avoiding one.\n"
    "\n"
    "Of the **%d same-analyte cells** (S7 Table), **%d** were nominally significant\n"
    "in the direction of the discovery estimate (%s); **no** same-analyte cell\n"
    "was direction-discordant; and **%d** were null. The\n"
    "analyte-substituted cell gave a direction-discordant nominal result\n"
    "(ENPP2\u2013HbA1c, b = +%.5f, p = %.6f); because GlycA and HbA1c are not the same\n"
    "trait this is reported as a negative control for the substitution design and\n"
    "**is not counted as a failed replication of ENPP2\u2013GlycA**.\n"
    "\n"
    "Four of the %d cells passed Benjamini\u2013Hochberg at q < 0.05 (S7 Table).\n"
    "Three are UK Biobank-containing GWAS that partially reuse discovery participants\n"
    "(%s) and are technical replications, not independent ones. The fourth is the\n"
    "Veteran cell %s (q = %.6g), the **only survivor independent of both UK Biobank\n"
    "and deCODE**. Those %d cells are not %d independent\n"
    "tests: %d are the Veteran cells above, %d are UK Biobank-containing GWAS, %d\n"
    "are BioBank Japan cross-ancestry cells tested for consistency rather than\n"
    "replication, and %d are sources whose independence could not be verified.\n"
    "Correcting over all %d is conservative but assumes an exchangeability these\n"
    "cells do not have. Restricting the family to the **%d genuinely independent\n"
    "cells** gives a minimum q of **%.6g** for the same cell with the same single\n"
    "survivor, so the survival of ENPP2\u2013platelet does not depend on how the\n"
    "family is defined.\n"
    "\n"
    "Instrument coverage, not sample size, decides what these cells can mean.\n"
    "**%d of the %d** same-analyte cells rested on a single clumped variant, so\n"
    "each of those estimates is one Wald ratio with no internal consistency\n"
    "check, and that includes %d of the %d nominal hits. The remaining %d cells\n"
    "carried three to five instruments and could be tested for robustness. **No\n"
    "cell in this panel met both criteria for a usable independent\n"
    "replication** \u2014 an estimate that survives correction and also survives\n"
    "removal of any single instrument.\n"
    "\n"
    "For the one cell that did survive correction the checks were run\n"
    "explicitly. ENPP2\u2013platelet gave a fixed-effect IVW of b = \u2212%.4f (95%% CI\n"
    "\u2212%.4f to \u2212%.4f, p = %.5e), heterogeneous (Q = 14.608239 on %d df,\n"
    "p = 0.00558669; I\u00b2 = 72.6%%) with a multiplicative random-effects p = 0.00826075.\n"
    "Leave-one-out analysis showed that the estimate rests on a single variant:\n"
    "excluding rs7829390 removed the association (b = \u2212%.4f, p = %.6f), whereas\n"
    "excluding rs10109973, whose Wald ratio is opposite in direction, removed the\n"
    "heterogeneity (Q p = %.6f) and sharpened the estimate (p = 5.09775e-09). A\n"
    "direction-concordant estimate in a genuinely independent sample that is\n"
    "instrument-driven and heterogeneous is not a robust independent\n"
    "replication; because the ENPP2\u2013platelet colocalisation is H3-dominant, it\n"
    "does not upgrade the case for a shared causal variant either.\n"
    % (N_SAME, N_TESTED, ", ".join(cell_name(r) for r in nocov),
       N_SAME, N_NOM, nom_txt, N_NULL,
       SUB_B, SUB_P,
       M_PANEL, ukb_txt, cell_name(SURV), Q44,
       M_PANEL, M_PANEL, M_IND, T_UKB, T_EAS, T_UNV,
       M_PANEL, M_IND, Q13,
       len(K1), N_SAME, len(K1_NOM), N_NOM, len(KGE2),
       abs(B), abs(LO), abs(HI), P, N_IV - 1,
       abs(-0.0423), 0.164193, 0.321431)
)

A_START = "**The Million Veteran Program supplies the only tests independent of both"
A_END = "causal variant either.\n"
a = src.index(A_START)
b = src.index(A_END, a) + len(A_END)
out = src[:a] + NEW + src[b:]

_CORR = "**Correction applied 2026-11-09.**"
if out.count(_CORR) != 1:
    sys.exit("ABORT: correction note not present exactly once")
if not out.split(_CORR)[0].endswith("\n\n"):
    out = out.replace("either.\n" + _CORR, "either.\n\n" + _CORR, 1)
if not out.split(_CORR)[0].endswith("\n\n"):
    sys.exit("ABORT: paragraph break before the correction note is missing")

# ---------------------------------------------------------------------------
# 2. Limitations item 4
# ---------------------------------------------------------------------------
L_START = "4. **Multiplicity and replication.**"
L_END = "5. **Upstream `p_BH64` defect"
la, lb = out.index(L_START), out.index(L_END)
NEW_LIM = (
    "4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no\n"
    "   FDR survival; the 13 nominal hits may be chance. Replication sources overlap UK\n"
    "   Biobank, so those survivors are technical rather than independent-sample\n"
    "   replications. In the cohort independent of both UK Biobank and\n"
    "   deCODE (Veteran cohort), %d of the %d pre-specified targets were testable on the\n"
    "   **same analyte**; %d were nominally concordant, %d were null, and none was\n"
    "   direction-discordant. One further target (ENPP2\u2013GlycA) could only be tested on\n"
    "   a substituted analyte (HbA1c); that cell was direction-discordant (p = %.6f) but\n"
    "   **is not evidence about GlycA**, because the two analytes differ, and it is not\n"
    "   counted in the concordance summary. Of the same-analyte cells only\n"
    "   %s survived correction (q = %.6g over %d estimable cells; q = %.6g over the %d\n"
    "   independent cells alone). That estimate did not survive leave-one-out (dropping\n"
    "   rs7829390 left p = 0.164193), and the %d other nominal hits each rest on a single\n"
    "   variant, so **no independent test here is both FDR-significant and robust to\n"
    "   instrument removal**. The earlier non-UKB attempt at ENPP2-platelet (Gieger 2011)\n"
    "   was a wide null (95%% CI \u221211.02 to +10.34). Independent replication therefore\n"
    "   remains unavailable for every target in the panel, and ENPP2-platelet should be\n"
    "   read as a direction-concordant but instrument-driven association rather than an\n"
    "   established effect.\n"
    "\n"
    % (N_SAME, N_TESTED, N_NOM, N_NULL, SUB_P, cell_name(SURV), Q44, M_PANEL, Q13,
       M_IND, len(K1_NOM))
)
out = out[:la] + NEW_LIM + out[lb:]

# ---------------------------------------------------------------------------
# 3. Discussion sentence
# ---------------------------------------------------------------------------
D_OLD = ("and of the 12 targets testable in a genuinely independent\n"
         "cohort, one survived correction and none survived leave-one-out.")
D_NEW = ("and of the %d targets testable on the same analyte in a genuinely\n"
         "independent cohort, one survived correction and none survived leave-one-out."
         % N_SAME)
if out.count(D_OLD) != 1:
    sys.exit("ABORT: discussion anchor not unique (%d)" % out.count(D_OLD))
out = out.replace(D_OLD, D_NEW, 1)

# ---------------------------------------------------------------------------
# 4. Abstract
# ---------------------------------------------------------------------------
AB_OLD = ("in a fully independent cohort, three of twelve replicated nominally, "
          "one survived correction, none survived leave-one-out.")
AB_NEW = ("in a fully independent cohort, three of eleven same-analyte targets replicated "
          "nominally, one survived correction, none survived leave-one-out.")
if out.count(AB_OLD) != 1:
    sys.exit("ABORT: abstract anchor not unique")
out = out.replace(AB_OLD, AB_NEW, 1)

# abstract trim: the sentence was 4 words over what the ceiling allows once the
# same-analyte qualifier was added
AB2_OLD = ("24 of 64 rows reused a source byte-identical to their discovery dataset")
AB2_NEW = ("24 of 64 rows reused a byte-identical discovery source")
if out.count(AB2_OLD) != 1:
    sys.exit("ABORT: abstract byte-identical anchor not unique")
out = out.replace(AB2_OLD, AB2_NEW, 1)

# ---------------------------------------------------------------------------
# 5. Methods: estimator wording (a 2-instrument protein was analysed by IVW)
# ---------------------------------------------------------------------------
M_OLD = ("MR used Wald ratios for single-instrument proteins and fixed-effect IVW for "
         "proteins with \u22653 instruments, and an **exploratory-only** designation for "
         "the two-instrument protein (PSME2).")
M_NEW = ("MR used Wald ratios for single-instrument proteins, fixed-effect IVW for "
         "proteins with two or more instruments, and an **exploratory-only** designation "
         "for the two-instrument protein (PSME2), whose IVW is reported but admits no "
         "heterogeneity test.")
if out.count(M_OLD) != 1:
    sys.exit("ABORT: methods estimator anchor not unique")
out = out.replace(M_OLD, M_NEW, 1)

# ---------------------------------------------------------------------------
# 6. Methods: 19 leads belong to eight proteins; CD163 is the ninth candidate
# ---------------------------------------------------------------------------
P_OLD = ("This\nyielded **19 independent cis leads across 8 MR-eligible proteins**.\n"
         "CD163 contributed no clumped lead because")
P_NEW = ("This\nyielded **19 independent cis leads across eight proteins**. A ninth\n"
         "candidate, CD163, contributed no clumped lead because")
if out.count(P_OLD) != 1:
    sys.exit("ABORT: lead-count anchor not unique")
out = out.replace(P_OLD, P_NEW, 1)

# ---------------------------------------------------------------------------
# 7. Fig 2 caption: the archived indices are 1-based, not 0-based
# ---------------------------------------------------------------------------
F_OLD = ("Axes show the 0-based credible-set indices as stored (`cs_i` \u2208 {0, 1}; "
         "`cs_j` \u2208 {0, 1, 2, 3, 5, 6, 7, 8, 9}); outcome credible-set index 4 is "
         "absent from the artefact, and all 18 evaluable pairs are shown.")
F_NEW = ("Axes show 0-based indices obtained by subtracting 1 from the 1-based "
         "`cs_index` written in the archived credible-set table (`cs_i` \u2208 {0, 1}; "
         "`cs_j` \u2208 {0, 1, 2, 3, 5, 6, 7, 8, 9}). The archived outcome sets are "
         "numbered 1\u201310 with index 5 absent, so the displayed 0-based index 4 is "
         "likewise absent; the pair carrying rs72652916 is stored as `cs_j = 6` and "
         "displayed as 5. All 18 evaluable pairs are shown.")
if out.count(F_OLD) != 1:
    sys.exit("ABORT: Fig 2 caption anchor not unique")
out = out.replace(F_OLD, F_NEW, 1)

# ---------------------------------------------------------------------------
# 8. Ethics: say who determined the exemption
# ---------------------------------------------------------------------------
E_OLD = ("and was therefore exempt from institutional review.")
E_NEW = ("and was therefore not submitted for institutional review; the author's\n"
         "institution does not require review for secondary analyses of public,\n"
         "de-identified summary-level data.")
if out.count(E_OLD) != 1:
    sys.exit("ABORT: ethics anchor not unique")
out = out.replace(E_OLD, E_NEW, 1)

# ---------------------------------------------------------------------------
# 9. Data availability: all eight Veteran accessions and the archive boundary
# ---------------------------------------------------------------------------
DA_START = "**Data availability.**"
DA_END = "\n\n**Ethics.** The study was exempt"
da, db = out.index(DA_START), out.index(DA_END)
NEW_DA = (
    "**Data availability.** All analysis code, derived summary statistics and audit "
    "artefacts for the Layer 1\u20132 analysis as it stood on 30 November 2026 are archived "
    "at Zenodo as version 0.5.1 (DOI `10.5281/zenodo.24673454`; archived source package, "
    "32,021,604 bytes, MD5 `fd2e500c64b2d485a1cac43115e54513`). The concept DOI "
    "`10.5281/zenodo.24671639` resolves to the latest version of the same deposit. "
    "**That frozen version predates the Veteran-cohort panel and does not contain it.** "
    "The panel, its eight GWAS Catalog inputs, the merged 44-cell table, the "
    "leave-one-out tables and every generating script are archived in the source "
    "repository at tag `v0.8.0-editorial-v2.7` "
    "(`https://github.com/yyx-4113/perioperative-ali-endotype/tree/v0.8.0-editorial-v2.7`, "
    "MIT licence); that tag is the exact code state that produced every number in this "
    "manuscript. Public inputs are deCODE, UK Biobank and INTERVAL plasma-proteome pQTL "
    "summary statistics; OpenGWAS/IEU GWAS summary statistics; the Guillen-Guio 2025 ARDS "
    "GWAS (GWAS Catalog GCST90700332); the Million Veteran Program European-ancestry "
    "summary statistics for platelet count (GCST90476296), white blood cell count "
    "(GCST90476451), neutrophil count (GCST90475526), lymphocyte count (GCST90475423), "
    "C-reactive protein (GCST90476643), HbA1c (GCST90475091), ferritin (GCST90475311) and "
    "PheCode 994.2 sepsis (GCST90479342); GEO series GSE143780 (CPB); and GEO series "
    "GSE9314, GSE9368, GSE11434, GSE11662, GSE18341 and GSE86229 (OLV). GSE85269, "
    "GSE297377 and GSE262146 were assessed but not analysed, for the reasons stated in the "
    "Results and Limitations. No individual-level or protected health data and no "
    "MIMIC-IV data were used. Every archived artefact is listed with a SHA-256 checksum in "
    "the MANIFEST included in the archive. Release verification commands are in S9 Table."
)
out = out[:da] + NEW_DA + out[db:]

# the Data-availability ethics paragraph must not contradict the Methods wording
ET_OLD = ("**Ethics.** The study was exempt from institutional review because it analysed "
          "only public, de-identified summary-level and transcriptomic data; no participants "
          "were recruited, no specimens were collected and no identifiable individual-level "
          "data were accessed.")
ET_NEW = ("**Ethics.** The study was not submitted for institutional review: it analysed only "
          "public, de-identified summary-level and transcriptomic data, and the author's "
          "institution does not require review for secondary analyses of such data. No "
          "participants were recruited, no specimens were collected and no identifiable "
          "individual-level data were accessed.")
L9_OLD = ("9. **Ethics.** The study was exempt from institutional review because it used "
          "only public, de-identified summary-level data; no participants were recruited and "
          "no specimens were collected.")
L9_NEW = ("9. **Ethics.** The study was not submitted for institutional review because it used "
          "only public, de-identified summary-level data; the author's institution does not "
          "require review for secondary analyses of such data, and no participants were "
          "recruited and no specimens were collected.")
if out.count(L9_OLD) != 1:
    sys.exit("ABORT: Limitations ethics anchor not unique")
out = out.replace(L9_OLD, L9_NEW, 1)

if out.count(ET_OLD) != 1:
    sys.exit("ABORT: Data-availability ethics anchor not unique")
out = out.replace(ET_OLD, ET_NEW, 1)

# ---------------------------------------------------------------------------
# 10. Abstract ceiling
# ---------------------------------------------------------------------------
abs_txt = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abs_txt.split())
if awords > 300:
    sys.exit("ABORT: abstract is %d words" % awords)

OUT.write_text(out, encoding="utf-8", newline="")
log("wrote %s" % OUT.name)
log("    targets=%d same-analyte=%d substituted=1 no-instrument=%d"
    % (N_TESTED, N_SAME, len(nocov)))
log("    same-analyte: nominal=%d opposite=%d null=%d | k=1 %d/%d, nominal among k=1 %d/%d"
    % (N_NOM, N_OPP_SAME, N_NULL, len(K1), N_SAME, len(K1_NOM), N_NOM))
log("    BH(%d)=%.6g | BH(%d)=%.6g | survivors over independent cells=%d"
    % (M_PANEL, Q44, M_IND, Q13, N_SURV13))
log("    tiers: independent=%d ukb=%d eas=%d unverified=%d"
    % (M_IND, T_UKB, T_EAS, T_UNV))
log("    abstract words = %d" % awords)
