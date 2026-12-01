#!/usr/bin/env python3
"""Merge the Veteran-cohort tests into the non-UK-Biobank panel and rebuild S7.

The S7 table is the complete list of non-UK-Biobank replication attempts. The
fixed panel (34 cells from `decode_mr_nonukb.tsv`) is extended by every cell the
Veteran cohort can support - one in Round 11 (ENPP2-platelet), all 13
pre-specified targets in Round 12, minus any that lack instrument coverage.
Because the FDR denominator changes with each addition, the global
Benjamini-Hochberg column is recomputed across the whole merged panel rather
than copied from either input - a q value computed over 32 tests is not the
same number as one computed over 45.

Ordering: the original 34 cells keep their order, the new cells are appended in
the order the replication script emitted them. Values are never edited; only
`p_BH_global` is recomputed.

OUTPUT
  layer1/decode_mr_nonukb_plus_mvp.tsv
  draft/manuscript/submission/supplementary/S7_Table.tsv   (same rows)
"""
from __future__ import annotations

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decode_mr_panel as dmp  # bh_adjust


def main() -> int:
    root = os.path.dirname(HERE)
    l1 = os.path.join(root, "layer1")
    old = os.path.join(l1, "decode_mr_nonukb.tsv")
    new = os.path.join(l1, "mvp_nonukb_replication.tsv")

    with open(old, encoding="utf-8", newline="") as fh:
        base = list(csv.DictReader(fh, delimiter="\t"))
    with open(new, encoding="utf-8", newline="") as fh:
        extra = list(csv.DictReader(fh, delimiter="\t"))
    if len(base) != 34:
        sys.exit("FATAL: base panel is %d cells, expected 34" % len(base))
    if not extra:
        sys.exit("FATAL: the Veteran-cohort artefact has no rows")

    cols = list(base[0].keys())
    # the new artefact carries every column except the BH column, which is
    # recomputed here; any other difference is a real schema skew and must fail
    if set(extra[0].keys()) != set(cols) - {"p_BH_global"}:
        sys.exit("FATAL: column mismatch\n  base=%s\n  new =%s"
                 % (cols, list(extra[0].keys())))
    for r in extra:
        r.setdefault("p_BH_global", "")

    rows = base + extra
    tested = [r for r in rows if (r["p"] or "").strip()]
    q = dmp.bh_adjust([float(r["p"]) for r in tested])
    for r in rows:
        r["p_BH_global"] = ""
    for r, qv in zip(tested, q):
        r["p_BH_global"] = "%.6g" % qv

    dup = [r["outcome_id"] + "/" + r["gene"] for r in extra
           if not r["source_status"].startswith("DISTINCT")]
    if dup:
        sys.exit("FATAL: new cell is not a distinct source: %s" % dup)

    outs = [os.path.join(l1, "decode_mr_nonukb_plus_mvp.tsv"),
            os.path.join(root, "draft/manuscript/submission/supplementary",
                         "S7_Table.tsv")]
    for path in outs:
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
            w.writeheader()
            w.writerows(rows)

    minq = min(float(r["p_BH_global"]) for r in tested)
    survivors = [r for r in tested if float(r["p_BH_global"]) < 0.05]
    print("rows=%d estimable=%d (BH denominator) min q=%.6g survivors=%d"
          % (len(rows), len(tested), minq, len(survivors)))
    for r in survivors:
        print("  survivor: %s %s -> %s q=%.4g"
              % (r["gene"], r["trait_key"], r["outcome_label"], float(r["p_BH_global"])))
    print("-> %s" % outs[0])
    print("-> %s" % outs[1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
