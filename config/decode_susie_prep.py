#!/usr/bin/env python3
# decode_susie_prep.py
# ---------------------------------------------------------------------------
# Build SuSiE / coloc.susie inputs for the coloc-PANEL pairs whose OUTCOME side
# carries a real association signal (ABF excess over log(n) > 0).
#
# WHY: coloc.abf assumes ONE causal variant per region. Four panel pairs have
# strong outcome-side signal, so PP.H3 (two distinct causal variants) may be an
# artefact of that assumption. coloc.susie (Wallace, coloc v5.2.3 R/susie.R)
# runs susie_rss on each trait and compares credible sets via coloc.bf_bf.
# susie_rss REQUIRES an LD matrix -> OpenGWAS /api/ld/matrix (1000G EUR).
#
# ALLELE ALIGNMENT (critical, do not skip):
#   /api/ld/matrix returns snplist as "rsid_A1_A2"; LD correlations are w.r.t.
#   the A1 dosage. Therefore BOTH traits' z scores must be expressed w.r.t. A1.
#     * beta_exp in decode_coloc_regions.tsv was multiplied by `orientation`
#       (decode_coloc_region.py step 5), i.e. it is expressed w.r.t. the ARDS
#       outcome's effect allele. Recover that allele from GCST90700332 .tsv.gz
#       (column `effect_allele`) -> ea_ards.
#     * beta_out in decode_coloc_panel_regions.tsv is expressed w.r.t. `out_ea`
#       (the panel GWAS effect allele, stored in that file).
#   flip_exp = +1 if ea_ards == A1 else -1 (when ea_ards == A2)
#   flip_out = +1 if out_ea == A1 else -1 (when out_ea == A2)
#   SNPs whose allele pair is not exactly (A1,A2) or (A2,A1) are DROPPED.
#   NOTE: coloc.abf uses beta^2 only, so this alignment issue did NOT affect
#   the earlier coloc results; it matters ONLY for SuSiE's signed z vectors.
#
# WINDOW: union of SNPs carrying 99% of each trait's single-SNP ABF posterior,
# extended by +/-100 kb, which retains 100% of both traits' ABF mass (verified).
# Only SNPs present in the 1000G EUR LD panel are kept (ld/reflookup).
#
# OUTPUT (per pair): layer1/susie_<gene>_<label>.npz
#   R (LD, w.r.t. A1), z_exp, z_out, rsid, pos, varbeta_exp, varbeta_out,
#   n_exp, n_out, A1, A2
# plus layer1/decode_susie_alignment.tsv (per-SNP audit of allele flips)
#
# USAGE: python3 config/decode_susie_prep.py --root <ROOT> --jwt-file <PATH>
# ---------------------------------------------------------------------------
import argparse
import csv
import gzip
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

API = "https://api.opengwas.io/api"
BLOCK = 300                 # 300+300 = 600 SNPs per ld/matrix POST (verified <=600)
PAIRS = [
    ("CXCL8", "Neutrophil_count"),
    ("ENPP2", "CRP"),
    ("ENPP2", "Platelet_count"),
    ("CD163", "Monocyte_count"),
]
N_EXP = 35365               # deCODE Ferkingstad 2021 plasma proteomics


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def api_post(jwt, ep, payload, tries=4):
    body = json.dumps(payload).encode()
    for a in range(tries):
        try:
            req = urllib.request.Request(
                API + "/" + ep, data=body,
                headers={"Authorization": "Bearer " + jwt,
                         "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            if a == tries - 1:
                raise
            log("  retry %s (%s)" % (ep, e))
            time.sleep(2 * (a + 1))


def reflookup(jwt, rsids):
    out = []
    for i in range(0, len(rsids), 500):
        d = api_post(jwt, "ld/reflookup",
                     {"rsid": rsids[i:i + 500], "pop": "EUR"})
        out.extend(d if isinstance(d, list) else [])
    return out


def ld_matrix(jwt, rsids):
    """Return (snplist 'rs_A1_A2', matrix as float array) for <=600 rsids."""
    d = api_post(jwt, "ld/matrix", {"rsid": rsids, "pop": "EUR"})
    snp = d.get("snplist", [])
    mat = np.array([[float(x) for x in row] for row in d.get("matrix", [])],
                   dtype=float)
    return snp, mat


def load_ards_ea(root):
    """rsid -> effect_allele from the ARDS outcome GWAS (231 MB gz)."""
    path = os.path.join(root, "data", "outcome", "GCST90700332.h.tsv.gz")
    out = {}
    with gzip.open(path, "rt") as f:
        hdr = f.readline().rstrip("\n").split("\t")
        i_ea, i_rs = hdr.index("effect_allele"), hdr.index("rsid")
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) > max(i_ea, i_rs):
                out[p[i_rs]] = p[i_ea]
    log("ARDS outcome: %d rsid -> effect_allele" % len(out))
    return out


def load_panel_n(root):
    """outcome_id -> sample size from cached OpenGWAS metadata (measured)."""
    cache = "C:/Users/Administrator/AppData/Local/Temp/og.json"
    if not os.path.exists(cache):
        return {}
    d = json.load(open(cache, encoding="utf-8"))
    return {k: (v.get("sample_size") or
                ((v.get("ncase") or 0) + (v.get("ncontrol") or 0)))
            for k, v in d.items()}


def top99(l):
    m = max(l)
    pp = [math.exp(x - m) for x in l]
    den = sum(pp)
    idx = sorted(range(len(l)), key=lambda i: -pp[i])
    s, out = 0.0, []
    for i in idx:
        out.append(i)
        s += pp[i] / den
        if s >= 0.99:
            break
    return set(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--jwt-file", required=True)
    a = ap.parse_args()
    root = a.root
    jwt = open(a.jwt_file, encoding="utf-8").read().strip()

    l1 = os.path.join(root, "layer1")
    region_path = os.path.join(l1, "decode_coloc_panel_regions.tsv")
    rows_by_pair = {}
    with open(region_path) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            rows_by_pair.setdefault((r["gene"], r["outcome_label"]), []).append(r)

    # trust-but-verify: panel beta_exp must be the harmonised deCODE beta
    ref = {}
    with open(os.path.join(l1, "decode_coloc_regions.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            ref[(r["gene"], r["rsid"])] = (float(r["beta_exp"]),
                                           int(r["orientation"]))
    mism = 0
    for (g, lab), rows in rows_by_pair.items():
        for r in rows:
            k = (g, r["rsid"])
            if k in ref and abs(ref[k][0] - float(r["beta_exp"])) > 1e-9:
                mism += 1
    log("beta_exp cross-check vs decode_coloc_regions.tsv: %d mismatches"
        % mism)
    if mism:
        log("FATAL: exposure beta provenance changed; aborting")
        sys.exit(2)

    ea_ards = load_ards_ea(root)
    panel_n = load_panel_n(root)
    audit = []

    for gene, label in PAIRS:
        rows = rows_by_pair.get((gene, label), [])
        if not rows:
            log("SKIP %s x %s: no rows" % (gene, label))
            continue
        rows.sort(key=lambda r: int(r["pos_hg38"]))
        le = [float(r["lABF_exp"]) for r in rows]
        lo_ = [float(r["lABF_out"]) for r in rows]
        keep_idx = top99(le) | top99(lo_)
        ps = [int(rows[i]["pos_hg38"]) for i in keep_idx]
        win_lo, win_hi = min(ps) - 100000, max(ps) + 100000
        win = [r for r in rows
               if win_lo <= int(r["pos_hg38"]) <= win_hi]
        rs_all = [r["rsid"] for r in win]
        in_panel = set(reflookup(jwt, rs_all))
        win = [r for r in win if r["rsid"] in in_panel]
        log("\n=== %s x %s : region=%d window=%d in_EUR_panel=%d (%.1f%%) ==="
            % (gene, label, len(rows), len(rs_all), len(win),
               100.0 * len(win) / len(rs_all)))
        if len(win) < 30:
            log("  SKIP: too few SNPs in LD panel")
            continue

        # ---- blockwise LD ----
        rs = [r["rsid"] for r in win]
        p = len(rs)
        idx = {s: i for i, s in enumerate(rs)}
        R = np.full((p, p), np.nan)
        allele = {}
        blocks = [rs[i:i + BLOCK] for i in range(0, p, BLOCK)]
        jobs = [(i, j) for i in range(len(blocks)) for j in range(i, len(blocks))]

        def one(i, j):
            q = blocks[i] if i == j else blocks[i] + blocks[j]
            snp, mat = ld_matrix(jwt, q)
            return i, j, q, snp, mat

        t0 = time.time()
        done = 0
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = {ex.submit(one, i, j): (i, j) for i, j in jobs}
            for fu in as_completed(futs):
                i, j, q, snp, mat = fu.result()
                # parse 'rs123_A_G' -> (rsid, A1, A2)
                amap = {}
                for k, s in enumerate(snp):
                    t = s.split("_")
                    if len(t) == 3 and t[0] in idx and k < len(mat):
                        amap[t[0]] = k
                        if t[0] in allele and allele[t[0]] != (t[1], t[2]):
                            log("  WARN allele mismatch for %s" % t[0])
                        allele[t[0]] = (t[1], t[2])
                if i == j:
                    ii = [idx[s] for s in blocks[i] if s in amap]
                    kk = [amap[s] for s in blocks[i] if s in amap]
                    R[np.ix_(ii, ii)] = mat[np.ix_(kk, kk)]
                else:
                    si = [s for s in blocks[i] if s in amap]
                    sj = [s for s in blocks[j] if s in amap]
                    ii, jj = [idx[s] for s in si], [idx[s] for s in sj]
                    ki, kj = [amap[s] for s in si], [amap[s] for s in sj]
                    R[np.ix_(ii, jj)] = mat[np.ix_(ki, kj)]
                    R[np.ix_(jj, ii)] = mat[np.ix_(kj, ki)]
                done += 1
                if done % 5 == 0:
                    log("  LD blocks %d/%d (%.0fs)" % (done, len(jobs),
                                                      time.time() - t0))
        log("  LD assembled in %.0fs; finite cells %.1f%%"
            % (time.time() - t0, 100 * np.isfinite(R).mean()))

        # ---- drop SNPs with missing LD / allele ----
        good = [i for i, s in enumerate(rs)
                if s in allele and np.all(np.isfinite(R[i, :]))]
        R = R[np.ix_(good, good)]
        win = [win[i] for i in good]
        rs = [rs[i] for i in good]
        p = len(rs)

        # ---- allele alignment to LD A1 ----
        z_exp = np.zeros(p)
        z_out = np.zeros(p)
        A1 = []
        A2 = []
        drop = []
        for i, r in enumerate(win):
            a1, a2 = allele[r["rsid"]]
            e_ards = ea_ards.get(r["rsid"], "")
            e_out = r["out_ea"]
            if e_ards == a1:
                f1 = 1.0
            elif e_ards == a2:
                f1 = -1.0
            else:
                drop.append(i)
                continue
            if e_out == a1:
                f2 = 1.0
            elif e_out == a2:
                f2 = -1.0
            else:
                drop.append(i)
                continue
            z_exp[i] = f1 * float(r["beta_exp"]) / math.sqrt(float(r["varbeta_exp"]))
            z_out[i] = f2 * float(r["beta_out"]) / math.sqrt(float(r["varbeta_out"]))
            A1.append(a1)
            A2.append(a2)
            audit.append(dict(gene=gene, outcome_label=label,
                              outcome_id=r["outcome_id"], rsid=r["rsid"],
                              pos_hg38=r["pos_hg38"], LD_A1=a1, LD_A2=a2,
                              ea_ards=e_ards, out_ea=e_out,
                              flip_exp=int(f1), flip_out=int(f2),
                              z_exp="%.6f" % z_exp[i], z_out="%.6f" % z_out[i]))
        keep = [i for i in range(p) if i not in set(drop)]
        R = R[np.ix_(keep, keep)]
        z_exp, z_out = z_exp[keep], z_out[keep]
        pos = np.array([int(win[i]["pos_hg38"]) for i in keep])
        rs = [rs[i] for i in keep]
        # recompute A1/A2 aligned to keep
        A1 = [allele[win[i]["rsid"]][0] for i in keep]
        A2 = [allele[win[i]["rsid"]][1] for i in keep]
        vb_e = np.array([float(win[i]["varbeta_exp"]) for i in keep])
        vb_o = np.array([float(win[i]["varbeta_out"]) for i in keep])
        n_out = int(panel_n.get(win[0]["outcome_id"], 0) or 0)
        if n_out <= 0:
            log("  FATAL: no sample_size for %s" % win[0]["outcome_id"])
            sys.exit(3)

        # LD sanity: symmetric, unit diagonal, eigenvalue floor
        R = (R + R.T) / 2
        np.fill_diagonal(R, 1.0)
        ev = np.linalg.eigvalsh(R)
        log("  final p=%d  flipped exp=%d out=%d  allele-drops=%d  "
            "min_eig=%.4g  n_out=%s"
            % (len(rs), sum(1 for x in audit if x["gene"] == gene and
                            x["outcome_label"] == label and x["flip_exp"] < 0),
               sum(1 for x in audit if x["gene"] == gene and
                   x["outcome_label"] == label and x["flip_out"] < 0),
               len(drop), ev.min(), n_out))

        out = os.path.join(l1, "susie_%s_%s.npz" % (gene, label))
        np.savez_compressed(
            out, R=R.astype(np.float32), z_exp=z_exp, z_out=z_out,
            rsid=np.array(rs), pos=pos, varbeta_exp=vb_e, varbeta_out=vb_o,
            A1=np.array(A1), A2=np.array(A2),
            n_exp=np.array([N_EXP]), n_out=np.array([n_out]),
            outcome_id=np.array([win[0]["outcome_id"]]),
            gene=np.array([gene]), outcome_label=np.array([label]))
        log("  -> %s" % out)

    aud = os.path.join(l1, "decode_susie_alignment.tsv")
    cols = ["gene", "outcome_label", "outcome_id", "rsid", "pos_hg38",
            "LD_A1", "LD_A2", "ea_ards", "out_ea", "flip_exp", "flip_out",
            "z_exp", "z_out"]
    with open(aud, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
        w.writeheader()
        w.writerows(audit)
    log("\n-> %s (%d rows)" % (aud, len(audit)))


if __name__ == "__main__":
    main()
