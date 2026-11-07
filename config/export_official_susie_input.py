#!/usr/bin/env python3
"""Export one layer1/susie_*.npz to R-readable input for OFFICIAL coloc.susie.

Why: coloc::runsusie() requires `beta`, `varbeta`, `LD` (with snp dimnames),
`snp`, `N`. The npz stores z-scores + varbeta + an LD matrix, so we reconstruct
beta = z * sqrt(varbeta) (exactly the inverse of official
`z = d$beta / sqrt(d$varbeta)`) and dump the LD as raw float64 row-major.

Outputs (under --out-prefix):
  <prefix>_data.tsv : snp pos A1 A2 beta1 varbeta1 beta2 varbeta2 n1 n2
  <prefix>_LD.bin   : p*p float64, C order (R: readBin -> matrix(byrow=TRUE))

Usage:
  python3 config/export_official_susie_input.py --root C:/Users/Administrator/pa \
      --npz layer1/susie_CXCL8_Neutrophil_count.npz \
      --out-prefix layer1/official_susie_CXCL8
"""

import argparse
import csv
import hashlib
import os
import sys

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--npz", required=True)
    ap.add_argument("--out-prefix", required=True)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    src = os.path.join(root, a.npz)
    pref = os.path.join(root, a.out_prefix)
    os.makedirs(os.path.dirname(pref), exist_ok=True)

    z = np.load(src)
    need = ["R", "z_exp", "z_out", "varbeta_exp", "varbeta_out", "rsid",
            "pos", "A1", "A2", "n_exp", "n_out"]
    miss = [k for k in need if k not in z.files]
    if miss:
        raise RuntimeError("npz missing fields: %s" % miss)

    R = np.asarray(z["R"], dtype=np.float64)
    p = R.shape[0]
    if R.shape != (p, p):
        raise RuntimeError("LD not square: %s" % (R.shape,))
    if not np.isfinite(R).all():
        raise RuntimeError("LD contains non-finite values")
    diag = np.diag(R)
    asym = float(np.abs(R - R.T).max())
    print("[export] p=%d  diag=[%.9f, %.9f]  max|R-R.T|=%.3g" %
          (p, diag.min(), diag.max(), asym))

    b1 = np.asarray(z["z_exp"], dtype=np.float64) * np.sqrt(
        np.asarray(z["varbeta_exp"], dtype=np.float64))
    b2 = np.asarray(z["z_out"], dtype=np.float64) * np.sqrt(
        np.asarray(z["varbeta_out"], dtype=np.float64))
    v1 = np.asarray(z["varbeta_exp"], dtype=np.float64)
    v2 = np.asarray(z["varbeta_out"], dtype=np.float64)
    rsid = [str(x) for x in z["rsid"]]
    if len(set(rsid)) != p:
        raise RuntimeError("duplicate rsids in region")
    if not (np.isfinite(b1).all() and np.isfinite(b2).all()
            and (v1 > 0).all() and (v2 > 0).all()):
        raise RuntimeError("non-finite beta or non-positive varbeta")
    n1 = int(z["n_exp"][0])
    n2 = int(z["n_out"][0])

    tsv = pref + "_data.tsv"
    with open(tsv, "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["snp", "pos", "A1", "A2", "beta1", "varbeta1",
                    "beta2", "varbeta2", "n1", "n2"])
        for i in range(p):
            w.writerow([rsid[i], int(z["pos"][i]), str(z["A1"][i]), str(z["A2"][i]),
                        "%.17g" % b1[i], "%.17g" % v1[i],
                        "%.17g" % b2[i], "%.17g" % v2[i], n1, n2])

    binp = pref + "_LD.bin"
    # C order = row-major; R reconstructs with matrix(..., byrow=TRUE).
    R.tofile(binp)
    for path in (tsv, binp):
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        print("[export] %s  %d bytes  sha256=%s" % (os.path.basename(path),
                                                   os.path.getsize(path), h))
    print("[export] gene=%s  outcome=%s  n1=%d  n2=%d" %
          (str(z["gene"][0]), str(z["outcome_label"][0]), n1, n2))
    print("[export] OK")


if __name__ == "__main__":
    main()
