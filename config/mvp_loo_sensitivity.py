#!/usr/bin/env python3
"""Sensitivity of the MVP replication: heterogeneity, random effects, leave-one-out.

WHY THIS EXISTS
---------------
Round 11 added a genuinely independent cohort (VA Million Veteran Program,
GCST90476296, 406,601 European-ancestry participants, no UK Biobank
contribution) and the fixed-effect IVW for ENPP2-platelet came out at
p = 4.48e-07 with all five instruments available. Reporting that number alone
would repeat exactly the failure mode this manuscript is about: a headline
estimate presented without the checks that decide whether it means anything.

Three checks decide that here:

1. Heterogeneity. Cochran's Q on 4 df is 14.61 (p = 0.0056), I^2 = 72.6%, so
   the fixed-effect assumption is violated and the fixed-effect p is
   anti-conservative. A multiplicative random-effects variance
   (se_RE = se_FE * sqrt(Q/(k-1))) is reported alongside it.
2. Leave-one-out. Dropping each instrument in turn shows whether the estimate
   rests on one variant. If it does, the "replication" is instrument-driven
   and must be described that way.
3. Instrument-level direction. The Wald ratios are printed per SNP so a single
   opposite-direction variant cannot hide inside an aggregate.

OUTPUT: layer1/mvp_loo_sensitivity.tsv
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decode_mr_panel as dmp  # norm_sf / chi2_sf


def ivw(rows):
    """rows = [(rsid, theta, se_theta)] -> dict of estimates."""
    w = [1.0 / r[2] ** 2 for r in rows]
    th = [r[1] for r in rows]
    sw = sum(w)
    b = sum(wi * ti for wi, ti in zip(w, th)) / sw
    se = math.sqrt(1.0 / sw)
    k = len(rows)
    Q = sum(wi * (ti - b) ** 2 for wi, ti in zip(w, th))
    Qp = dmp.chi2_sf(Q, k - 1) if k > 1 else float("nan")
    i2 = max(0.0, (Q - (k - 1)) / Q) if Q > 0 and k > 1 else 0.0
    se_re = se * math.sqrt(Q / (k - 1)) if k > 1 and Q > 0 else float("nan")
    return dict(k=k, b=b, se=se, p=dmp.norm_sf(b / se), Q=Q, Q_p=Qp, I2=i2,
                se_re=se_re,
                p_re=dmp.norm_sf(b / se_re) if k > 1 and se_re == se_re
                else float("nan"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    # Round 12 made the per-SNP file carry every gene, so the original
    # "read all used rows" behaviour would pool instruments across genes and
    # produce a meaningless estimate. The filter is explicit and defaults to the
    # single cell this script was written for, keeping its output reproducible.
    ap.add_argument("--gene", default="ENPP2")
    ap.add_argument("--gwas", default="GCST90476296")
    a = ap.parse_args()
    l1 = os.path.join(a.root, "layer1")

    rows = []
    with open(os.path.join(l1, "mvp_nonukb_associations.tsv"),
              encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["used"] != "TRUE":
                continue
            if r["gene"] != a.gene or r["gwas_id"] != a.gwas:
                continue
            rows.append((r["rsid"], float(r["wald_ratio"]), float(r["se_wald"])))
    rows.sort(key=lambda x: x[0])
    if len(rows) < 2:
        raise SystemExit("FATAL: need >=2 instruments, got %d" % len(rows))

    out = []
    full = ivw(rows)
    out.append(dict(analysis="full", dropped="", k=full["k"],
                    b="%.8f" % full["b"], se="%.8f" % full["se"],
                    p="%.6g" % full["p"], Q="%.6f" % full["Q"],
                    Q_p="%.6g" % full["Q_p"], I2="%.1f" % (100 * full["I2"]),
                    se_re="%.8f" % full["se_re"], p_re="%.6g" % full["p_re"],
                    note="fixed-effect IVW, all instruments"))
    out.append(dict(analysis="random_effects", dropped="", k=full["k"],
                    b="%.8f" % full["b"], se="%.8f" % full["se_re"],
                    p="%.6g" % full["p_re"], Q="%.6f" % full["Q"],
                    Q_p="%.6g" % full["Q_p"], I2="%.1f" % (100 * full["I2"]),
                    se_re="%.8f" % full["se_re"], p_re="%.6g" % full["p_re"],
                    note="multiplicative random effects, se*sqrt(Q/(k-1))"))
    for rs, _, _ in rows:
        sub = [r for r in rows if r[0] != rs]
        res = ivw(sub)
        out.append(dict(analysis="leave_one_out", dropped=rs, k=res["k"],
                        b="%.8f" % res["b"], se="%.8f" % res["se"],
                        p="%.6g" % res["p"], Q="%.6f" % res["Q"],
                        Q_p="%.6g" % res["Q_p"],
                        I2="%.1f" % (100 * res["I2"]),
                        se_re="%.8f" % res["se_re"],
                        p_re="%.6g" % res["p_re"],
                        note="fixed-effect IVW without this instrument"))

    path = os.path.join(l1, "mvp_loo_sensitivity.tsv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)

    loo = [o for o in out if o["analysis"] == "leave_one_out"]
    weakest = max(loo, key=lambda o: float(o["p"]))
    print("-> %s (%d rows)" % (path, len(out)), file=sys.stderr)
    print("full   : b=%.4f se=%.4f p=%.3g  Q=%.2f (p=%.3g) I2=%.1f%%"
          % (full["b"], full["se"], full["p"], full["Q"], full["Q_p"],
             100 * full["I2"]), file=sys.stderr)
    print("rand.eff: p=%.3g" % full["p_re"], file=sys.stderr)
    print("weakest LOO: drop %s -> p=%.3g" % (weakest["dropped"],
                                              float(weakest["p"])),
          file=sys.stderr)
    robust = all(float(o["p"]) < 0.05 for o in loo)
    print("leave-one-out robust at p<0.05: %s" % robust, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
