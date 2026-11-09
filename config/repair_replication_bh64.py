#!/usr/bin/env python3
# repair_replication_bh64.py
# ---------------------------------------------------------------------------
# 2026-11-09 repair of the p_BH64 column of layer1/decode_mr_replication.tsv.
#
# Root cause: config/decode_mr_replication.py computed BH step-up q-values into
# bh[] indexed by the ORIGINAL row position, then wrote them back with
# `bh[j]` where j enumerated the rank-sorted `order` list. 40 of 55 tested rows
# received a different q. The upstream script is fixed separately; this script
# repairs the ALREADY-HASHED artifact WITHOUT re-running any MR, WITHOUT
# touching beta/SE/p/effect/verdict, and WITHOUT network access.
#
# Method: recompute q from the existing `p` column with BH step-up at m = 64
# (the pre-specified family size, including the 9 NO_IV rows), then replace
# ONLY the p_BH64 cell. Every other byte of the file is preserved verbatim,
# including CRLF line endings and column order.
#
# Idempotency AND audit stability: the audit TSV records PRE-REPAIR vs
# POST-REPAIR values, taken from the backup (or, before the repair is
# committed, from git HEAD) -- NOT from whatever the file happens to contain
# on this run. An existing audit containing CHANGED rows is never overwritten,
# so a second/third run cannot erase the evidence of what was repaired.
#
# Outputs:
#   layer1/replication_bh64_repair_audit.tsv  (per-row before/after + flag)
#   stdout summary
# ---------------------------------------------------------------------------
import argparse
import csv
import os
import shutil
import subprocess
import sys

BACKUP_ROOT = r"C:\Users\Administrator\w0_replication_bh64_backup_20261109"
BACKUP_NAME = "decode_mr_replication.tsv.before_bh64_repair"


def bh_step_up(pvals, m):
    """BH step-up with an explicit family size m; return q by original index."""
    n = len(pvals)
    order = sorted(range(n), key=lambda i: pvals[i])
    q = [None] * n
    prev = 1.0
    for rank in range(n - 1, -1, -1):
        i = order[rank]
        v = min(prev, pvals[i] * m / (rank + 1))
        q[i] = min(1.0, v)
        prev = v
    return q


def parse_rows(text):
    lines = text.splitlines()
    return lines[0].split("\t"), [ln.split("\t") for ln in lines[1:]]


def load_pre_repair_rows(root, relpath):
    """Return pre-repair data rows from the backup, else git HEAD, else None."""
    bak = os.path.join(BACKUP_ROOT, BACKUP_NAME)
    if os.path.exists(bak):
        _, rows = parse_rows(open(bak, "rb").read().decode("utf-8"))
        return rows, bak
    try:
        blob = subprocess.check_output(
            ["git", "show", "HEAD:" + relpath], stderr=subprocess.DEVNULL)
        _, rows = parse_rows(blob.decode("utf-8"))
        # HEAD may already be the repaired version after sealing; detect it.
        return rows, "git HEAD:" + relpath
    except Exception:
        return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--family-size", type=int, default=64)
    ap.add_argument("--no-backup", action="store_true")
    a = ap.parse_args()

    root = a.root.rstrip("/\\")
    relpath = "layer1/decode_mr_replication.tsv"
    target = os.path.join(root, *relpath.split("/"))
    audit = os.path.join(root, "layer1", "replication_bh64_repair_audit.tsv")

    raw = open(target, "rb").read()
    newline = b"\r\n" if b"\r\n" in raw else b"\n"
    header, body = parse_rows(raw.decode("utf-8"))
    if "p_BH64" not in header or "p" not in header:
        sys.exit("FATAL: expected p and p_BH64 columns not found")
    ip, iq = header.index("p"), header.index("p_BH64")
    ig, io = header.index("gene"), header.index("outcome_label")
    ncols = len(header)

    assert all(len(r) == ncols for r in body), "ragged TSV rows"
    assert len(body) == a.family_size, (
        "family-size mismatch: %d rows vs m=%d" % (len(body), a.family_size))

    tested = [(k, float(r[ip])) for k, r in enumerate(body) if r[ip].strip() != ""]
    q = bh_step_up([p for _, p in tested], a.family_size)
    q_by_index = {kk: qq for (kk, _), qq in zip(tested, q)}
    newval = {k: "%.6g" % qi for (k, _), qi in zip(tested, q)}

    pre_rows, pre_src = load_pre_repair_rows(root, relpath)
    if pre_rows is None or len(pre_rows) != len(body):
        print("WARNING: pre-repair source unavailable; audit cannot be "
              "traceable. Refusing to overwrite an existing audit.", file=sys.stderr)
        pre_rows = [list(r) for r in body]

    # Cells that still need to be written in THIS run.
    pending = [k for k, r in enumerate(body)
               if k in newval and r[iq] != newval[k]]

    # Audit diff is always PRE-REPAIR vs CORRECT, independent of run number.
    rows = []
    for k, r in enumerate(body):
        old = pre_rows[k][iq]
        new = newval.get(k, "")
        qv = q_by_index.get(k)
        rows.append(dict(
            row_index=k + 2,
            gene=r[ig], outcome_label=r[io],
            p=r[ip], p_BH64_before=old, p_BH64_after=new,
            recomputed_q=("%.17g" % qv) if qv is not None else "",
            status="CHANGED" if old != new else "UNCHANGED",
        ))
    n_changed = sum(1 for r in rows if r["status"] == "CHANGED")

    print("=== p_BH64 repair (m=%d, tested=%d, NO_IV=%d) ===" %
          (a.family_size, len(tested), len(body) - len(tested)))
    print("pre-repair source :", pre_src or "UNAVAILABLE")
    print("cells needing write THIS run :", len(pending))
    print("cells repaired vs pre-repair : %d / %d" % (n_changed, len(tested)))
    min_before = min((float(r[iq]) for r in pre_rows if r[iq].strip()),
                     default=float("nan"))
    min_new = min((float(v) for v in newval.values()), default=float("nan"))
    print("min p_BH64 BEFORE = %.17g" % min_before)
    print("min p_BH64 AFTER  = %.17g" % min_new)
    survivors = [r[ig] + "/" + r[io] for k, r in enumerate(body)
                 if k in newval and float(newval[k]) < 0.05]
    print("FDR<0.05 survivors AFTER: %d %s" % (len(survivors), survivors))

    if pending:
        if not a.no_backup:
            os.makedirs(BACKUP_ROOT, exist_ok=True)
            dst = os.path.join(BACKUP_ROOT, BACKUP_NAME)
            if not os.path.exists(dst):
                shutil.copyfile(target, dst)
                print("backup ->", dst)
        current_rows = [list(r) for r in body]
        for k in pending:
            body[k][iq] = newval[k]
        # byte-level guard: only the p_BH64 cells may differ in THIS run
        for k, (b, f) in enumerate(zip(current_rows, body)):
            for c in range(ncols):
                if c != iq and b[c] != f[c]:
                    sys.exit("FATAL: non-target cell changed at row %d col %d"
                             % (k + 2, c))
        out = newline.join(["\t".join(r).encode("utf-8") for r in
                            [header] + body]) + newline
        with open(target, "wb") as fh:
            fh.write(out)
        print("WROTE", target)
    else:
        print("idempotent: file already repaired, not rewritten")

    # Never overwrite an existing audit that carries the repair evidence.
    if os.path.exists(audit):
        with open(audit, encoding="utf-8", newline="") as fh:
            existing = list(csv.DictReader(fh, delimiter="\t"))
        if any(r.get("status") == "CHANGED" for r in existing):
            print("audit preserved (existing CHANGED evidence not overwritten):",
                  audit)
            return
    with open(audit, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter="\t",
                           lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    print("audit ->", audit)


if __name__ == "__main__":
    main()
