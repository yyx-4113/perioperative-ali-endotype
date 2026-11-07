#!/usr/bin/env python3
# decode_coloc_region.py
# ---------------------------------------------------------------------------
# Build FULL cis-regional coloc input (both traits, all SNPs) for the 9 proteins.
#
# Why this script exists:
#   Running coloc on only p<5e-8 cis instruments is an ASCERTAINMENT BIAS
#   (all trait-1 SNPs are pre-selected significant -> H1 inflated, H3/H4
#   distorted). coloc requires ALL regional summary statistics for BOTH traits.
#   The deCODE per-protein files contain the full ~30.8M genome-wide variants,
#   so the correct regional set can be built from local data.
#
# Pipeline (streaming, memory-safe; awk used for the 30M-row files):
#   1. For each gene, extract ALL variants within +/-1 Mb of the TSS from its
#      per-protein deCODE file (ALL p-values, not just significant).
#   2. Stream the Extra annotation file ONCE for corrected effectAllele/
#      otherAllele/effectAlleleFreq (per-protein files have a multiallelic bug).
#   3. Stream the ARDS outcome GWAS ONCE, matching by rsid (coordinate-
#      independent: deCODE=hg38, outcome harmonised; no liftover needed).
#   4. Stream Excluded variants ONCE and drop any matching Name/rsid.
#   5. Harmonise alleles (palindromic -> DROP; flip exposure beta when needed).
#   6. Emit beta/varbeta for BOTH traits on the SAME SNP set.
#
# Output: layer1/decode_coloc_regions.tsv
#   gene, rsid, pos_hg38, beta_exp, varbeta_exp, beta_out, varbeta_out,
#   eaf, orientation
#
# NOTE: coloc.abf is then computed by config/decode_coloc_abf.R (verbatim math).
# ---------------------------------------------------------------------------
import gzip
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Outcome path is resolved from config, NOT hardcoded (2026-11-06 audit fix).
# See config/outcome_registry.py for the ACTIVE / READY trigger semantics.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outcome_registry import get_outcome

DECODE_DIR = os.path.join(ROOT, "data", "pqtl", "DECODE")
ANNOT = os.path.join(DECODE_DIR, "assocvariants.annotated.txt.gz")
EXCLUDED = os.path.join(DECODE_DIR, "assocvariants.excluded.txt.gz")
OUTCOME = get_outcome(ROOT)["path"]
BED = os.path.join(ROOT, "config", "protein_gene_tss_grch38.bed")
OUT = os.path.join(ROOT, "layer1", "decode_coloc_regions.tsv")

WINDOW = 1_000_000  # +/- 1 Mb (same as decode_cis_count.py)
COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}
GENES = ["ANXA1", "CXCL8", "ENPP2", "HMOX1", "MMP9", "PSME2",
         "TLR2", "TXNDC5", "CD163"]


def is_palindromic(a, b):
    return a in COMP and COMP.get(a) == b


def load_tss():
    tss = {}
    with open(BED) as f:
        for line in f:
            p = line.strip().split("\t")
            if len(p) >= 4:
                tss[p[3]] = (p[0], int(p[1]))
    return tss


def find_file(gene):
    for fn in os.listdir(DECODE_DIR):
        if fn.endswith(".txt.gz") and fn.startswith(tuple("0123456789")):
            parts = fn[:-7].split("_")
            if len(parts) >= 3 and parts[2].upper() == gene:
                return os.path.join(DECODE_DIR, fn)
    return None


def awk_extract(path, chrom, lo, hi, gene):
    """Use awk (C-level) to pull the cis window from a 30.8M-row gz file."""
    cmd = ("gunzip -c \"%s\" | awk -F'\\t' "
           "'NR>1 && $1==\"%s\" && $2>=%d && $2<=%d {print \"%s\\t\"$0}'"
           % (path.replace("\\", "/"), chrom, lo, hi, gene))
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write("awk failed for %s: %s\n" % (gene, r.stderr[:300]))
    return r.stdout


def main():
    tss = load_tss()
    # ---- 1. cis windows from all 9 per-protein files ----
    cis_rows = []          # (gene, raw deCODE fields)
    names = set()
    rsids = set()
    for g in GENES:
        if g not in tss:
            sys.stderr.write("SKIP %s: no TSS\n" % g)
            continue
        chrom, pos = tss[g]
        f = find_file(g)
        if not f:
            sys.stderr.write("SKIP %s: no per-protein file\n" % g)
            continue
        txt = awk_extract(f, chrom, pos - WINDOW, pos + WINDOW, g)
        n = 0
        for line in txt.splitlines():
            p = line.split("\t")
            # gene + original 12 cols = 13 fields
            if len(p) < 13:
                continue
            cis_rows.append(p)
            names.add(p[1 + 2])                       # Name (col3 -> index 1+2)
            rs = p[1 + 3].strip()                     # rsids
            for tok in rs.replace(";", ",").split(","):
                tok = tok.strip()
                if tok.startswith("rs"):
                    rsids.add(tok)
            n += 1
        sys.stderr.write("  %-8s cis rows: %d\n" % (g, n))
    sys.stderr.write("total cis rows: %d | unique Names: %d | unique rsids: %d\n"
                     % (len(cis_rows), len(names), len(rsids)))

    # ---- 2. corrected alleles from annotation (single pass, awk) ----
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as nf:
        for nm in names:
            nf.write(nm + "\n")
        names_path = nf.name.replace("\\", "/")
    cmd = ("gunzip -c \"%s\" | awk -F'\\t' "
           "'NR==FNR{w[$1]=1;next} FNR>1 && ($3 in w) {print}' \"%s\" -"
           % (ANNOT.replace("\\", "/"), names_path))
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
    annot = {}  # Name -> (ea, oa, eaf)
    for line in r.stdout.splitlines():
        p = line.split("\t")
        if len(p) < 7:
            continue
        annot[p[2]] = (p[4], p[5], p[6])
    sys.stderr.write("  annotation: resolved %d / %d Names\n" % (len(annot), len(names)))
    os.unlink(names_path)

    # ---- 3. outcome (single pass, awk), keyed by rsid ----
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as rf:
        for rs in rsids:
            rf.write(rs + "\n")
        rsids_path = rf.name.replace("\\", "/")
    cmd = ("gunzip -c \"%s\" | awk -F'\\t' "
           "'NR==FNR{w[$1]=1;next} FNR>1 && ($9 in w) {print}' \"%s\" -"
           % (OUTCOME.replace("\\", "/"), rsids_path))
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
    outcome = {}  # rsid -> (ea, oa, beta, se, eaf)
    for line in r.stdout.splitlines():
        p = line.split("\t")
        if len(p) < 10:
            continue
        rs = p[8].strip()
        if rs not in outcome:
            outcome[rs] = (p[2], p[3], p[4], p[5], p[6])
    sys.stderr.write("  outcome: matched %d rsids\n" % len(outcome))
    os.unlink(rsids_path)

    # ---- 4. Excluded variants (single pass, awk) ----
    excluded = set()
    if os.path.exists(EXCLUDED):
        # rebuild a temp Names file (the step-2 one was already unlinked)
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as nf2:
            for nm in names:
                nf2.write(nm + "\n")
            np2 = nf2.name.replace("\\", "/")
        cmd = ("gunzip -c \"%s\" | awk -F'\\t' "
               "'NR==FNR{w[$1]=1;next} FNR>1 && ($3 in w) {print $3}' \"%s\" -"
               % (EXCLUDED.replace("\\", "/"), np2))
        r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
        excluded = set(r.stdout.splitlines())
        os.unlink(np2)
        sys.stderr.write("  excluded: %d cis Names hit\n" % len(excluded))

    # ---- 5. harmonise + emit ----
    out_cols = ["gene", "rsid", "pos_hg38", "beta_exp", "varbeta_exp",
                "beta_out", "varbeta_out", "eaf", "orientation"]
    written = 0
    stats = {"no_rsid": 0, "no_outcome": 0, "excluded": 0,
             "palindromic": 0, "mismatch": 0, "badnum": 0}
    per_gene = {}
    with open(OUT, "w") as o:
        o.write("\t".join(out_cols) + "\n")
        for p in cis_rows:
            gene = p[0]
            name = p[1 + 2]
            rs = p[1 + 3].strip().replace(";", ",").split(",")[0].strip()
            pos = p[1 + 1]
            per_gene.setdefault(gene, 0)

            if not rs.startswith("rs"):
                stats["no_rsid"] += 1
                continue
            if name in excluded or rs in excluded:
                stats["excluded"] += 1
                continue
            oc = outcome.get(rs)
            if oc is None:
                stats["no_outcome"] += 1
                continue

            # exposure beta/se from per-protein file: Beta(col7), SE(col10)
            b_exp_raw, se_exp = p[1 + 6], p[1 + 9]
            out_ea, out_oa, b_out, se_out, eaf_out = oc

            # corrected exposure alleles from annotation
            if name in annot:
                exp_ea, exp_oa, eaf_exp = annot[name]
            else:
                parts = name.split(":")
                if len(parts) >= 4:
                    exp_ea, exp_oa, eaf_exp = parts[2], parts[3], "nan"
                else:
                    stats["mismatch"] += 1
                    continue

            if is_palindromic(exp_ea, exp_oa):
                stats["palindromic"] += 1
                continue
            if exp_ea == out_ea:
                orient = 1
            elif exp_ea == out_oa:
                orient = -1
            else:
                stats["mismatch"] += 1
                continue

            try:
                be = float(b_exp_raw) * orient
                se_e = float(se_exp)
                bo = float(b_out)
                se_o = float(se_out)
                eaf = float(eaf_exp)
                if eaf != eaf:
                    eaf = float(eaf_out)
            except (ValueError, TypeError):
                stats["badnum"] += 1
                continue
            if se_e <= 0 or se_o <= 0:
                stats["badnum"] += 1
                continue

            o.write("\t".join([gene, rs, pos,
                              "%.8g" % be, "%.8g" % (se_e ** 2),
                              "%.8g" % bo, "%.8g" % (se_o ** 2),
                              "%.6g" % eaf, str(orient)]) + "\n")
            written += 1
            per_gene[gene] += 1

    sys.stderr.write("\nCOLOC REGION SUMMARY\n")
    sys.stderr.write("  written (both traits, harmonised): %d\n" % written)
    sys.stderr.write("  dropped: %s\n" % stats)
    for g in sorted(per_gene):
        sys.stderr.write("    %-8s %d\n" % (g, per_gene[g]))
    sys.stderr.write("Artifact -> %s\n" % OUT)


if __name__ == "__main__":
    main()
