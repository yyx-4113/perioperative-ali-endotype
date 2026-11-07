#!/usr/bin/env python3
"""Numerical diagnostics for the 4 official coloc.susie LD matrices.

Why: the LD matrices were assembled blockwise from OpenGWAS `ld/matrix`
(300-SNP blocks), so they are symmetric with unit diagonal but only
*approximately* positive semi-definite. susie_rss() consumes R directly;
the tiny negative eigenvalues must be measured and disclosed rather than
assumed away.

Output: layer1/official_susie_ld_diagnostics.tsv (one row per region)

Usage:
    python3 config/check_official_susie_ld.py --root C:/Users/Administrator/pa
"""

import argparse
import csv
import glob
import os

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    l1 = os.path.join(root, "layer1")

    rows = []
    for path in sorted(glob.glob(os.path.join(l1, "susie_*.npz"))):
        tag = os.path.basename(path)[len("susie_"):-len(".npz")]
        z = np.load(path)
        R = np.asarray(z["R"], dtype=np.float64)
        p = R.shape[0]
        d = np.diag(R)
        asym = float(np.abs(R - R.T).max())
        ev = np.linalg.eigvalsh((R + R.T) / 2.0)
        rows.append(dict(
            tag=tag, npz=os.path.basename(path), p_snp=p,
            diag_min="%.12g" % d.min(), diag_max="%.12g" % d.max(),
            max_abs_asymmetry="%.6g" % asym,
            min_eigenvalue="%.8g" % ev[0], max_eigenvalue="%.8g" % ev[-1],
            n_negative_eigenvalues=int((ev < -1e-8).sum()),
            n_negative_gt_1e_4=int((ev < -1e-4).sum()),
            psd="STRICT_PSD" if ev[0] >= -1e-8 else "NEAR_PSD_blockwise",
            note="external 1000G EUR LD, blockwise 300-SNP requests; "
                 "susie_rss uses R directly (no Cholesky), so tiny negative "
                 "eigenvalues are tolerated but disclosed"))
        print("[ld] %-26s p=%-5d minEig=%-12.4g negEig=%d" %
              (tag, p, ev[0], int((ev < -1e-8).sum())))

    out = os.path.join(l1, "official_susie_ld_diagnostics.tsv")
    with open(out, "w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()),
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("[ld] wrote %s (%d rows)" % (os.path.basename(out), len(rows)))


if __name__ == "__main__":
    main()
