#!/usr/bin/env python3
# decode_informativeness.py
# ---------------------------------------------------------------------------
# Quantify HOW MUCH INFORMATION a null result actually carries.
#
# A "negative" can mean two very different things:
#   (a) INFORMATIVE null  - the data exclude biologically plausible effects;
#   (b) UNINFORMATIVE null - the CI is so wide that nothing is excluded.
# Reporting only "p>0.05" hides this distinction. Here we compute:
#   1. Wakefield approximate Bayes factor for the MR effect (logOR scale only,
#      where a prior on beta is interpretable): lnBF = 0.5*log(1-r)+0.5*r*z^2,
#      r = W/(W+V), V = se^2, W = 0.2^2 (95% prior OR ~0.68-1.48), with a
#      wider W = 0.5^2 sensitivity. BF<1/3 supports null; >3 supports effect.
#   2. Exclusion bounds: OR values outside the 95% CI are excluded by the data.
#   3. Outcome-side signal diagnostics for ARDS: is sum(lABF) larger than
#      log(n) (global-null expectation), and is mean(Z^2) ~ 1?
#      This is the direct proof that NO estimator change can create a signal.
#
# INPUTS
#   layer1/decode_mr_estimates.tsv           (ARDS MR, 18 rows)
#   layer1/decode_mr_panel_estimates.tsv     (panel MR, 112 rows)
#   layer1/decode_coloc_regions.tsv          (ARDS full regional stats)
#   layer1/decode_coloc.tsv                  (ARDS coloc ABF sums)
# OUTPUTS
#   layer1/decode_null_informativeness.tsv
#   layer1/decode_outcome_signal_diagnostics.tsv
# ---------------------------------------------------------------------------
import argparse
import csv
import math
import os


def abf_ln(b, V, W):
    r = W / (W + V)
    return 0.5 * math.log(1 - r) + 0.5 * r * (b * b / V)


def logsum(v):
    m = max(v)
    return m + math.log(sum(math.exp(x - m) for x in v))


def lABF(beta, V, sdprior):
    z = beta / math.sqrt(V)
    r = sdprior ** 2 / (sdprior ** 2 + V)
    return 0.5 * (math.log(1 - r) + r * z * z)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    L1 = os.path.join(a.root.rstrip("/\\"), "layer1")

    def rd(name):
        with open(os.path.join(L1, name), newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    out = []

    # ---- 1) ARDS MR (AMENDED 2026-11-07 primary: n_iv>=3 IVW_fixed, ------
    #        n_iv==1 Wald; n_iv==2 IVW_fixed is EXPLORATORY_ONLY and is kept
    #        here ONLY as a Bayes-factor informativeness input, NOT as a
    #        primary causal estimate. See PROTOCOL_AMENDMENT_2026-11-07.md
    #        and config/method_label_errata_20261107.tsv. No estimate changed.)
    mr_ards = rd("decode_mr_estimates.tsv")
    best = {}
    for r in mr_ards:
        if r["gene"] not in best or (r["method"] == "IVW_fixed"):
            best[r["gene"]] = r
    # ---- 2) Panel MR (all 14 outcomes x 8 genes) ----
    mr_panel = rd("decode_mr_panel_estimates.tsv")

    def add_row(gene, outcome, tier, n_iv, N, b, se, p, scale, note=""):
        V = se * se
        if scale == "logOR":
            lnbf = abf_ln(b, V, 0.2 ** 2)
            lnbf_wide = abf_ln(b, V, 0.5 ** 2)
            bf = math.exp(lnbf)
            cls = ("SUPPORTS_NULL" if bf < 1 / 3 else
                   "SUPPORTS_ASSOCIATION" if bf > 3 else "UNINFORMATIVE")
            lo, hi = b - 1.96 * se, b + 1.96 * se
            excl_hi, excl_lo = math.exp(hi), math.exp(lo)
            out.append(dict(
                gene=gene, outcome=outcome, tier=tier, n_iv=n_iv, N=N, scale=scale,
                b="%.6f" % b, se="%.6f" % se, p="%.6g" % p,
                effect="%.4f" % math.exp(b), effect_lo="%.4f" % math.exp(lo),
                effect_hi="%.4f" % math.exp(hi),
                lnBF_W0p2="%.4f" % lnbf, BF_W0p2="%.4f" % bf,
                BF_W0p5="%.4f" % math.exp(lnbf_wide),
                evidence_class=cls,
                excludes_OR_above="%.4f" % excl_hi,
                excludes_OR_below="%.4f" % excl_lo,
                note=note))
        else:
            lo, hi = b - 1.96 * se, b + 1.96 * se
            out.append(dict(
                gene=gene, outcome=outcome, tier=tier, n_iv=n_iv, N=N, scale=scale,
                b="%.6f" % b, se="%.6f" % se, p="%.6g" % p,
                effect="%.6f" % b, effect_lo="%.6f" % lo, effect_hi="%.6f" % hi,
                lnBF_W0p2="", BF_W0p2="", BF_W0p5="",
                evidence_class="BF_NA_UNIT_AMBIGUOUS",
                excludes_OR_above="", excludes_OR_below="",
                note=(note + " quantitative trait; units study-specific, "
                      "no interpretable logOR prior").strip()))

    for g in sorted(best):
        r = best[g]
        add_row(g, "ARDS_GCST90700332", "ARDS", r["n_iv"], 5115,
                float(r["b"]), float(r["se"]), float(r["p"]), "logOR",
                r["method"])
    for r in mr_panel:
        if r["p"] == "":
            continue
        add_row(r["gene"], r["outcome_label"], r["tier"], r["n_iv"],
                int(r["n"]), float(r["b"]), float(r["se"]), float(r["p"]),
                r["scale"])

    with open(os.path.join(L1, "decode_null_informativeness.tsv"),
              "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(out)

    # ---- 3) Outcome-side signal diagnostics (ARDS, full regional stats) ----
    regions = rd("decode_coloc_regions.tsv")
    bygene = {}
    for r in regions:
        bygene.setdefault(r["gene"], []).append(r)
    coloc = {r["gene"]: r for r in rd("decode_coloc.tsv")}
    diag = []
    for g in sorted(bygene):
        rows = bygene[g]
        z2, labs = [], []
        for r in rows:
            b, v = float(r["beta_out"]), float(r["varbeta_out"])
            if v > 0:
                z2.append(b * b / v)
                labs.append(lABF(b, v, 0.2))
        n = len(z2)
        diag.append(dict(
            gene=g, n_snp=n,
            mean_Z2="%.4f" % (sum(z2) / n),
            max_Z="%.3f" % math.sqrt(max(z2)),
            expected_max_Z_under_null="%.3f" % (
                math.sqrt(2 * math.log(n)) + 0.5772 / math.sqrt(2 * math.log(n))),
            sum_lABF_outcome="%.3f" % logsum(labs),
            log_n="%.3f" % math.log(n),
            ABF_excess_over_null="%.3f" % (logsum(labs) - math.log(n)),
            coloc_sum_lABF_trait2=coloc.get(g, {}).get("sum_lABF_trait2", ""),
            verdict=("NO_OUTCOME_SIGNAL" if (logsum(labs) - math.log(n)) < 3
                     else "OUTCOME_SIGNAL_PRESENT")))
    with open(os.path.join(L1, "decode_outcome_signal_diagnostics.tsv"),
              "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(diag[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(diag)

    # ---- console ----
    print("=== ARDS null informativeness (BF on logOR scale) ===")
    for r in out:
        if r["tier"] == "ARDS":
            print("  %-7s OR=%.3f (%.3f-%.3f)  BF=%.3f  %-16s excludes OR>%.2f / OR<%.2f" %
                  (r["gene"], float(r["effect"]), float(r["effect_lo"]),
                   float(r["effect_hi"]), float(r["BF_W0p2"]), r["evidence_class"],
                   float(r["excludes_OR_above"]), float(r["excludes_OR_below"])))
    print("\n=== ARDS outcome-side signal diagnostics ===")
    for d in diag:
        print("  %-7s n=%5d meanZ2=%.3f maxZ=%.2f (null-exp %.2f) ABF_excess=%+.2f -> %s" %
              (d["gene"], int(d["n_snp"]), float(d["mean_Z2"]),
               float(d["max_Z"]), float(d["expected_max_Z_under_null"]),
               float(d["ABF_excess_over_null"]), d["verdict"]))
    print("\nDONE -> decode_null_informativeness.tsv / decode_outcome_signal_diagnostics.tsv")


if __name__ == "__main__":
    main()
