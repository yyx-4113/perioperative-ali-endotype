#!/usr/bin/env python3
"""Per-cell robustness of every independent test in the Veteran-cohort panel.

WHY THIS EXISTS
---------------
Round 11 ran the leave-one-out check for one cell only (ENPP2-platelet), because
that was the only cell the paper discussed. Round 12 adds 12 more cells, and the
question the manuscript now has to answer is no longer "is this one estimate
robust" but "how many of the nominally significant independent tests survive
their own sensitivity checks". Answering that from the aggregate p values alone
would repeat the failure mode the paper is about.

`config/mvp_loo_sensitivity.py` cannot be reused directly: it reads every used
row of the per-SNP file and would pool instruments across genes. This script
groups by (gene, source) first, then runs the same IVW/leave-one-out logic
inside each group.

WHAT IS COMPUTED PER CELL
-------------------------
k                instruments used
b, se, p         fixed-effect IVW
Q, Q_p, I2       Cochran's heterogeneity
p_re             multiplicative random-effects p (se*sqrt(Q/(k-1)))
min_loo_p        the least significant leave-one-out fit  <- the deciding number
loo_weakest_rsid the instrument whose removal weakens the estimate most
loo_robust       TRUE iff every leave-one-out fit keeps p < 0.05
n_loo_flips      how many single-instrument deletions push p >= 0.05

A cell with loo_robust = FALSE is not a robust replication even when its own
p is small; the manuscript must say so.

OUTPUT: layer1/mvp_loo_panel.tsv
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import sys
from collections import OrderedDict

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
                p_re=(dmp.norm_sf(b / se_re)
                      if k > 1 and se_re == se_re else float("nan")))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    l1 = os.path.join(a.root, "layer1")

    cells = OrderedDict()
    with open(os.path.join(l1, "mvp_nonukb_associations.tsv"),
              encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["used"] != "TRUE":
                continue
            key = (r["gene"], r["gwas_id"], r["label"])
            cells.setdefault(key, []).append(
                (r["rsid"], float(r["wald_ratio"]), float(r["se_wald"])))
    if not cells:
        raise SystemExit("FATAL: no used instruments in the per-SNP file")

    out = []
    for (gene, gwas_id, label), rows in cells.items():
        rows.sort(key=lambda x: x[0])
        if len(rows) < 2:
            # a single instrument has no internal replication check; say so
            # rather than silently printing a "robust" flag
            full = ivw(rows)
            out.append(dict(gene=gene, gwas_id=gwas_id, label=label,
                            k=full["k"], b="%.8f" % full["b"],
                            se="%.8f" % full["se"], p="%.6g" % full["p"],
                            Q="", Q_p="", I2="", p_re="",
                            min_loo_p="", loo_weakest_rsid="",
                            loo_robust="NOT_APPLICABLE", n_loo_flips=0,
                            note="single instrument; no leave-one-out possible"))
            continue
        full = ivw(rows)
        loo = []
        for rs, _, _ in rows:
            res = ivw([r for r in rows if r[0] != rs])
            loo.append((rs, res["p"], res["b"]))
        weakest = max(loo, key=lambda x: x[1])
        n_flips = sum(1 for _, p, _ in loo if p >= 0.05)
        out.append(dict(gene=gene, gwas_id=gwas_id, label=label,
                        k=full["k"], b="%.8f" % full["b"],
                        se="%.8f" % full["se"], p="%.6g" % full["p"],
                        Q="%.6f" % full["Q"], Q_p="%.6g" % full["Q_p"],
                        I2="%.1f" % (100 * full["I2"]),
                        p_re="%.6g" % full["p_re"],
                        min_loo_p="%.6g" % weakest[1],
                        loo_weakest_rsid=weakest[0],
                        loo_robust="TRUE" if n_flips == 0 else "FALSE",
                        n_loo_flips=n_flips,
                        note="fixed-effect IVW; %d instruments" % full["k"]))

    path = os.path.join(l1, "mvp_loo_panel.tsv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)

    print("-> %s (%d cells)" % (path, len(out)), file=sys.stderr)
    for r in out:
        print("  %-7s %-18s k=%s p=%-10s I2=%-5s minLOOp=%-10s robust=%s"
              % (r["gene"], r["label"], r["k"], r["p"], r["I2"] or "-",
                 r["min_loo_p"] or "-", r["loo_robust"]), file=sys.stderr)
    robust = sum(1 for r in out if r["loo_robust"] == "TRUE")
    print("cells with a robust leave-one-out: %d/%d" % (robust, len(out)),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
