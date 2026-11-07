#!/usr/bin/env python3
# config/decode_mr_strict_wald.py
# ---------------------------------------------------------------------------
# Parallel-report sensitivity track for the 2026-11-07 protocol amendment.
#
# WHAT THIS COMPUTES
#   The PRE-AMENDMENT PROTOCOL 4.2 registered a "single cis-instrument Wald
#   ratio" as the only primary estimator. The amended protocol uses fixed-effect
#   IVW over independent leads for n_iv>=3. To make the post-hoc amendment
#   auditable, BOTH tracks must be reported side by side. This script recomputes
#   the strict single-lead Wald ratio from the same harmonised clumped leads.
#
# LEAD SELECTION IS OUTCOME-BLIND (critical, prevents estimator/result shopping)
#   The lead is chosen by the smallest EXPOSURE-SIDE pQTL p-value only. The
#   outcome columns are read AFTER the winning rsid is fixed. The code below
#   enforces this ordering explicitly and asserts it. PROTOCOL 4.2 never
#   specified how to pick one lead when several exist; this rule is created for
#   this sensitivity comparison and must not be presented as the original
#   pre-registered rule (see PROTOCOL_AMENDMENT_2026-11-07.md section 3).
#
# INPUTS (read-only, all hashed in MANIFEST)
#   layer1/decode_cis_clumped.tsv                 19 independent LD-clumped leads
#   layer1/decode_cis_instruments_harmonised.tsv per-instrument harmonised stats
#                                                (SAME source used by decode_mr.R)
#   layer1/decode_mr_primary_summary.tsv         existing 8 primary rows (IVW/Wald)
#
# OUTPUTS
#   layer1/mr_primary_strict_wald.tsv         8 strict single-lead Wald rows
#   layer1/mr_primary_method_comparison.tsv  amended primary vs strict Wald
#
# NO existing primary estimate is modified, re-fitted, or overwritten.
# USAGE: python3 config/decode_mr_strict_wald.py [ROOT]
# ---------------------------------------------------------------------------
from __future__ import annotations

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
L1 = ROOT / "layer1"
ND = NormalDist()


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict], cols: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def f(x: float) -> str:
    return "%.17g" % x


def bh_adjust(ps: list[float]) -> list[float]:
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
# 1. Outcome-blind lead selection
# ---------------------------------------------------------------------------
leads = [r for r in read_tsv(L1 / "decode_cis_clumped.tsv")
         if r["harmonised"].strip().upper() == "TRUE"]
by_gene: dict[str, list[dict]] = defaultdict(list)
for r in leads:
    by_gene[r["gene"]].append(r)

# Statistics live in the harmonised instrument table (the source decode_mr.R
# reads); the clumped table only decides WHICH rsid wins. Key by (gene, rsid)
# so a cis-region SNP shared by two genes can never cross-contaminate.
harm_rows = [r for r in read_tsv(L1 / "decode_cis_instruments_harmonised.tsv")
             if r["harmonised"].strip().upper() == "TRUE"]
harm_by_key = {(r["gene"], r["rsid"]): r for r in harm_rows}

# Selection uses ONLY pval_exposure. No outcome field appears in this block.
selected: dict[str, dict] = {}
for gene, rows in by_gene.items():
    winner = min(rows, key=lambda r: float(r["pval_exposure"]))
    key = (gene, winner["rsid"])
    if key not in harm_by_key:
        raise SystemExit("FATAL: selected lead %s/%s absent from harmonised instruments" % key)
    selected[gene] = harm_by_key[key]
    assert all(float(winner["pval_exposure"]) <= float(r["pval_exposure"]) for r in rows), \
        "lead selection must be exposure-side minimum"

# Existing amended-primary rows, for the side-by-side comparison.
primary = {r["gene"]: r for r in read_tsv(L1 / "decode_mr_primary_summary.tsv")}
if set(primary) != set(selected):
    raise SystemExit("FATAL: protein sets differ between clumped leads and primary summary")

# ---------------------------------------------------------------------------
# 2. Strict single-lead Wald ratio (same formula as config/decode_mr.R:86)
# ---------------------------------------------------------------------------
wald_rows = []
for gene in sorted(selected):
    s = selected[gene]
    # Outcome columns are read ONLY after the winning rsid is fixed above.
    # Statistics come from the harmonised instrument table, the SAME source
    # decode_mr.R uses, so single-lead rows must reproduce its estimate exactly.
    bx = float(s["beta_exposure_harmonised"])
    by = float(s["beta_outcome"])
    byse = float(s["se_outcome"])
    if not math.isfinite(bx) or bx == 0 or not math.isfinite(byse):
        raise SystemExit("FATAL: non-finite exposure/outcome statistic for %s" % gene)
    b = by / bx
    se = byse / abs(bx)
    p = 2.0 * ND.cdf(-abs(b / se))
    lo, hi = b - 1.96 * se, b + 1.96 * se
    wald_rows.append({
        "protein": gene,
        "method": "Wald",
        "n_iv_total": len(by_gene[gene]),
        "n_iv_used": 1,
        "selected_rsid": s["rsid"],
        "selection_rule": "minimum exposure-side pQTL p-value (outcome-blind)",
        "pval_exposure": s["pval_exposure"],
        "beta_exposure_harmonised": s["beta_exposure_harmonised"],
        "beta_outcome": s["beta_outcome"],
        "se_outcome": s["se_outcome"],
        "beta": f(b), "se": f(se), "p": f(p),
        "ci_low": f(lo), "ci_high": f(hi),
        "OR": f(math.exp(b)), "OR_lo": f(math.exp(lo)), "OR_hi": f(math.exp(hi)),
        "p_bonferroni": "", "p_fdr": "",
        "source_artifact": "layer1/decode_cis_clumped.tsv (lead selection);"
                           "layer1/decode_cis_instruments_harmonised.tsv (statistics)",
        "source_row": "rsid=%s" % s["rsid"],
    })

# Multiple testing over the same 8-protein family, on this track alone.
ps = [float(r["p"]) for r in wald_rows]
qs = bh_adjust(ps)
for r, p, q in zip(wald_rows, ps, qs):
    r["p_fdr"] = f(q)
    r["p_bonferroni"] = f(min(1.0, p * len(ps)))

# ---------------------------------------------------------------------------
# 3. Independent self-check: single-lead proteins MUST reproduce the existing
#    primary estimate exactly (this validates the implementation, not just the
#    output file). A failure here means the recomputation is wrong.
# ---------------------------------------------------------------------------
checked = 0
for r in wald_rows:
    if int(r["n_iv_total"]) != 1:
        continue
    p0 = primary[r["protein"]]
    if abs(float(r["OR"]) - float(p0["OR"])) > 1e-9:
        raise SystemExit("FATAL: single-lead Wald OR disagrees with primary for %s" % r["protein"])
    if abs(float(r["p"]) - float(p0["p"])) > 1e-9:
        raise SystemExit("FATAL: single-lead Wald p disagrees with primary for %s" % r["protein"])
    checked += 1
if checked < 4:
    raise SystemExit("FATAL: expected 4 single-lead proteins for the self-check, found %d" % checked)

# ---------------------------------------------------------------------------
# 4. Side-by-side comparison
# ---------------------------------------------------------------------------
cmp_rows = []
for r in wald_rows:
    gene = r["protein"]
    p0 = primary[gene]
    b0 = math.log(float(p0["OR"]))
    b1 = float(r["beta"])
    cmp_rows.append({
        "protein": gene,
        "n_iv": r["n_iv_total"],
        "primary_method": p0["method"],
        "primary_beta": f(b0),
        "primary_p": p0["p"],
        "primary_OR": p0["OR"],
        "strict_wald_beta": r["beta"],
        "strict_wald_p": r["p"],
        "strict_wald_OR": r["OR"],
        "direction_flip": "YES" if b0 * b1 < 0 else "no",
        "abs_beta_difference": f(abs(b0 - b1)),
        "analysis_role": "EXPLORATORY_ONLY" if 1 < int(r["n_iv_total"]) < 3 else "PRIMARY",
        "note": "both tracks reported; neither substituted for the other; see PROTOCOL_AMENDMENT_2026-11-07.md",
    })

WALD_COLS = ["protein", "method", "n_iv_total", "n_iv_used", "selected_rsid",
             "selection_rule", "pval_exposure", "beta_exposure_harmonised",
             "beta_outcome", "se_outcome", "beta", "se", "p", "ci_low", "ci_high",
             "OR", "OR_lo", "OR_hi", "p_bonferroni", "p_fdr",
             "source_artifact", "source_row"]
CMP_COLS = ["protein", "n_iv", "primary_method", "primary_beta", "primary_p",
            "primary_OR", "strict_wald_beta", "strict_wald_p", "strict_wald_OR",
            "direction_flip", "abs_beta_difference", "analysis_role", "note"]

write_tsv(L1 / "mr_primary_strict_wald.tsv", wald_rows, WALD_COLS)
write_tsv(L1 / "mr_primary_method_comparison.tsv", cmp_rows, CMP_COLS)

min_p = min(ps)
min_q = min(qs)
flips = [r["protein"] for r in cmp_rows if r["direction_flip"] == "YES"]
print("decode_mr_strict_wald: %d proteins, %d independent leads" % (len(wald_rows), len(leads)))
print("  self-check: %d/4 single-lead proteins reproduce the existing primary OR and p exactly" % checked)
print("  strict Wald: min p = %.6g, min BH q = %.6g, any p<0.05 = %s" % (min_p, min_q, min_p < 0.05))
print("  direction flips vs amended primary: %s" % (", ".join(flips) if flips else "none"))
print("  wrote layer1/mr_primary_strict_wald.tsv and layer1/mr_primary_method_comparison.tsv")
print("  NOTE: no existing primary estimate was modified.")
