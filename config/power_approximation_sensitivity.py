#!/usr/bin/env python3
# power_approximation_sensitivity.py
# ---------------------------------------------------------------------------
# WHY THIS FILE EXISTS
#
# The manuscript's power boundary is quoted in the abstract, Table 4, the
# Discussion and the cover letter. It was computed with a single first-order
# approximation (config/decode_ards_power_forecast.py::mrnd_or, citing Brion
# 2013). That approximation treats the binary outcome as if it had residual
# variance K(1-K) and then maps a probability-scale effect back to an odds
# ratio. For a binary outcome the asymptotic variance of the IV estimator on
# the log-odds scale is
#
#       Var(log OR_IV) = 1 / (N * K * (1-K) * R2)
#
# (Burgess 2014, single-IV binary outcome). The two expressions do not agree,
# and they diverge as the instrument weakens. Reporting only the first one is
# therefore an optimistic single point where an honest range exists.
#
# This script quantifies the gap on this project's own inputs, so that the
# manuscript can state (a) which approximation it used, (b) what the
# conservative value is, and (c) how far apart they are per protein. Nothing
# here changes any MR estimate or any p value.
#
# Inputs  (all authoritative, already archived):
#   layer1/decode_ards_power_forecast.tsv   R2_combined, mrnd_min_OR, ncase, ncontrol
#   layer1/decode_mr_estimates.tsv          observed se per method
#   draft/manuscript/tables/table1_instruments_and_power.tsv   method reported per protein
#
# Output:
#   layer1/power_approximation_sensitivity.tsv
#
# Usage: python3 config/power_approximation_sensitivity.py
# ---------------------------------------------------------------------------
import csv
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZA = 1.959963984540054          # qnorm(1 - 0.05/2)
ZB = 0.8416212335729143         # qnorm(0.80)
TARGETS = [1.5, 1.3, 1.2]
TARGET_LABEL = {1.5: "OR1.5", 1.3: "OR1.3", 1.2: "OR1.2"}


def read_tsv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def mrnd_or(ncase, ncontrol, r2):
    """The approximation already used by decode_ards_power_forecast.py.

    Kept byte-identical in behaviour so the two files can be cross-checked.
    """
    N = ncase + ncontrol
    K = ncase / N
    S = (ZA + ZB) ** 2
    denom = N * r2 + S
    if denom <= 0 or r2 <= 0:
        return float("nan")
    b01 = math.sqrt(S * K * (1 - K) / denom)
    t = 1.0 + b01 / K
    if t * K >= 1.0:
        return float("nan")
    return t * (1 - K) / (1 - t * K)


def se_logistic(N, K, r2):
    """Asymptotic SE of the IV log-OR for a binary outcome (Burgess 2014)."""
    return 1.0 / math.sqrt(N * K * (1 - K) * r2)


def mdor_logistic(N, K, r2):
    return math.exp((ZA + ZB) * se_logistic(N, K, r2))


def cases_for_target(target, r2, K, which):
    """Smallest case count (K held fixed) reaching OR <= target at 80% power."""
    lo, hi = 100, 20_000_000
    def pass_at(ncase):
        ncontrol = ncase * (1 - K) / K
        N = ncase + ncontrol
        if which == "logistic":
            return mdor_logistic(N, K, r2) <= target
        return mrnd_or(ncase, ncontrol, r2) <= target
    if pass_at(lo):
        return lo
    if not pass_at(hi):
        return -1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if pass_at(mid):
            hi = mid
        else:
            lo = mid
    return hi


def main():
    forecast = [r for r in read_tsv(os.path.join(
        ROOT, "layer1", "decode_ards_power_forecast.tsv"))
        if r["scenario"].startswith("CURRENT")]
    by_gene = {r["gene"]: r for r in forecast}

    estimates = read_tsv(os.path.join(ROOT, "layer1", "decode_mr_estimates.tsv"))
    table4 = read_tsv(os.path.join(
        ROOT, "draft", "manuscript", "tables",
        "table1_instruments_and_power.tsv"))
    method_by_gene = {r["protein"]: r["method"]
                      for r in table4 if r.get("analysis_role") != "POWER_PROJECTION"}

    def observed_se(gene):
        want = method_by_gene.get(gene, "Wald")
        for r in estimates:
            if r["gene"] == gene and r["method"] == want:
                return float(r["se"]), want
        return float("nan"), want

    out = []
    for gene in ["ENPP2", "TXNDC5", "ANXA1", "PSME2", "HMOX1", "MMP9",
                 "TLR2", "CXCL8"]:
        r = by_gene[gene]
        ncase, ncontrol = int(r["ncase"]), int(r["ncontrol"])
        N, K = ncase + ncontrol, ncase / (ncase + ncontrol)
        r2 = float(r["R2_combined"])
        m_mrnd = float(r["mrnd_min_OR"])
        m_logit = mdor_logistic(N, K, r2)
        se_o, meth = observed_se(gene)
        se_l = se_logistic(N, K, r2)
        # power actually reached by the mRnd figure, under the logistic SE
        b = math.log(m_mrnd)
        power = 0.5 * (1 + math.erf((b / se_l - ZA) / math.sqrt(2)))
        row = {
            "row_type": "protein",
            "protein_or_basis": gene,
            "R2_combined": "%.8f" % r2,
            "n_case": ncase, "n_control": ncontrol,
            "K": "%.6f" % K,
            "se_logistic_theory": "%.6f" % se_l,
            "mdor_mrnd_brion": "%.6f" % m_mrnd,
            "mdor_logistic_delta": "%.6f" % m_logit,
            "mdor_ratio_mrnd_over_logistic": "%.6f" % (m_mrnd / m_logit),
            "observed_method": meth,
            "se_observed": ("%.6f" % se_o) if math.isfinite(se_o) else "",
            "mdor_at_observed_se": ("%.6f" % math.exp((ZA + ZB) * se_o)
                                    if math.isfinite(se_o) else ""),
            "power_of_mrnd_mdor_at_logistic_se": "%.4f" % power,
        }
        out.append(row)

    # Two instrument bases quoted in the manuscript: the best instrument
    # (ENPP2) and the median combined cis R2 across the primary family.
    r2_best = float(by_gene["ENPP2"]["R2_combined"])
    prim = ["ENPP2", "TXNDC5", "ANXA1", "HMOX1", "MMP9", "TLR2", "CXCL8",
            "PSME2"]
    r2s = sorted(float(by_gene[g]["R2_combined"]) for g in prim)
    r2_median = 0.5 * (r2s[len(r2s) // 2 - 1] + r2s[len(r2s) // 2])
    ncase, ncontrol = int(by_gene["ENPP2"]["ncase"]), int(by_gene["ENPP2"]["ncontrol"])
    K = ncase / (ncase + ncontrol)

    for basis, r2 in (("BEST_ENPP2", r2_best), ("MEDIAN", r2_median)):
        row = {
            "row_type": "basis",
            "protein_or_basis": basis,
            "R2_combined": "%.8f" % r2,
            "n_case": ncase, "n_control": ncontrol,
            "K": "%.6f" % K,
            "se_logistic_theory": "%.6f" % se_logistic(ncase + ncontrol, K, r2),
            "mdor_mrnd_brion": "%.6f" % mrnd_or(ncase, ncontrol, r2),
            "mdor_logistic_delta": "%.6f" % mdor_logistic(ncase + ncontrol, K, r2),
            "mdor_ratio_mrnd_over_logistic": "%.6f" % (
                mrnd_or(ncase, ncontrol, r2) / mdor_logistic(ncase + ncontrol, K, r2)),
            "observed_method": "", "se_observed": "", "mdor_at_observed_se": "",
            "power_of_mrnd_mdor_at_logistic_se": "",
        }
        for t in TARGETS:
            row["cases_mrnd_" + TARGET_LABEL[t]] = cases_for_target(t, r2, K, "mrnd")
            row["cases_logistic_" + TARGET_LABEL[t]] = cases_for_target(t, r2, K, "logistic")
        out.append(row)

    cols = ["row_type", "protein_or_basis", "R2_combined", "n_case", "n_control",
            "K", "se_logistic_theory", "mdor_mrnd_brion",
            "mdor_logistic_delta", "mdor_ratio_mrnd_over_logistic",
            "observed_method", "se_observed", "mdor_at_observed_se",
            "power_of_mrnd_mdor_at_logistic_se"]
    cols += ["cases_mrnd_" + TARGET_LABEL[t] for t in TARGETS]
    cols += ["cases_logistic_" + TARGET_LABEL[t] for t in TARGETS]

    path = os.path.join(ROOT, "layer1", "power_approximation_sensitivity.tsv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t",
                           lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for row in out:
            w.writerow(row)
    print("wrote %s (%d rows)" % (os.path.relpath(path, ROOT), len(out)))
    for row in out:
        print("  %-10s mRnd=%-8s logistic=%-8s ratio=%-6s %s" % (
            row["protein_or_basis"], row["mdor_mrnd_brion"],
            row["mdor_logistic_delta"],
            row["mdor_ratio_mrnd_over_logistic"],
            ("cases(1.5/1.3/1.2) mRnd=%s/%s/%s logistic=%s/%s/%s" % (
                row.get("cases_mrnd_OR1.5"), row.get("cases_mrnd_OR1.3"),
                row.get("cases_mrnd_OR1.2"), row.get("cases_logistic_OR1.5"),
                row.get("cases_logistic_OR1.3"), row.get("cases_logistic_OR1.2"))
             ) if row["row_type"] == "basis" else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
