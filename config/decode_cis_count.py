#!/usr/bin/env python3
"""
deCODE Ferkingstad 2021 per-protein cis instrument counter (streaming, memory-safe).

For each downloaded deCODE per-protein GWAS file in data/pqtl/deCODE/:
  - stream the gz file line by line (no full load into memory)
  - keep genome-wide significant variants (Pval < 5e-8)
  - flag cis: variant on the same chromosome as the gene AND |Pos(hg38) - TSS(hg38)| <= 1e6
  - emit cis-significant instruments to layer1/decode_cis_instruments.tsv
  - tally n_sig (all significant) and n_cis (cis significant) per protein

Gene TSS (hg38) is read from config/protein_gene_tss_grch38.bed.
The deCODE files use hg38 positions (per 00README.txt), so the BED MUST be hg38.

eaf refinement (memory-safe two-pass):
  The deCODE Extra annotation file (assocvariants.annotated.txt.gz) carries the TRUE
  effectAlleleFreq and has ~27 MILLION rows (all tested variants) -- far too large to
  load into a dict on a low-RAM host. So we:
    Pass 1: stream each candidate per-protein file, collect ONLY the cis-significant
            variant records (typically hundreds to low thousands total) and remember
            their variant Names.
    Pass 2: stream the 27 M-row annotated file ONCE, keeping effectAlleleFreq only for
            Names in our collected set (O(1) set membership, no OOM).
  Where the annotated file supplies effectAlleleFreq we use it (exact); otherwise we
  fall back to ImpMAF (minor allele freq). R2 = 2*eaf*(1-eaf)*beta^2 is symmetric in
  eaf<->(1-eaf), so ImpMAF is a conservative FALLBACK (it can only under-estimate R2
  when the effect allele is the major allele, i.e. over-estimate the min detectable
  effect). The source is recorded in the `eaf_source` column.

Robustness:
  A partially-downloaded (truncated) gz raises on read; such files are skipped with a
  warning so the run still completes on the files that ARE complete.

Usage: python3 config/decode_cis_count.py
"""
import gzip
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECODE_DIR = os.path.join(ROOT, "data", "pqtl", "DECODE")
ANNOT = os.path.join(DECODE_DIR, "assocvariants.annotated.txt.gz")
BED = os.path.join(ROOT, "config", "protein_gene_tss_grch38.bed")
OUT_INST = os.path.join(ROOT, "layer1", "decode_cis_instruments.tsv")
OUT_SUM = os.path.join(ROOT, "config", "decode_pqtl_counts.tsv")

P_THRESH = 5e-8
CIS_WINDOW = 1_000_000  # +/- 1 Mb


def load_tss():
    tss = {}
    with open(BED) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            chrom, start, end, gene, strand = line.split("\t")
            tss[gene] = (chrom, int(start))
    return tss


def gene_from_filename(fn):
    # SeqId_GeneName_ProteinName.txt.gz
    base = fn[:-7] if fn.endswith(".txt.gz") else fn
    parts = base.split("_")
    if len(parts) >= 3:
        return parts[2].upper()
    return None


def main():
    tss = load_tss()
    files = sorted([f for f in os.listdir(DECODE_DIR) if f.endswith(".txt.gz")])
    if not files:
        sys.stderr.write(f"NO deCODE files found in {DECODE_DIR}\n")
        sys.exit(1)

    cand_files = []
    for fn in files:
        g = gene_from_filename(fn)
        if g in tss:
            cand_files.append((fn, g))
        else:
            sys.stderr.write(f"SKIP (gene not in candidate BED): {fn} -> {g}\n")

    if not cand_files:
        sys.stderr.write("NO candidate files matched the BED. Aborting (INCOMPLETE, not fabricating).\n")
        sys.exit(2)

    # Pass 1: collect cis-significant variant records (memory-light: only cis hits)
    cis = []  # tuples: (gene, vname, rsid, chrom, pos, beta, se, n, maf, pval)
    summary = []  # (gene, file, n_sig, n_cis, n_cis_rsid, partial_skipped)
    for fn, gene in cand_files:
        chrom_tss, pos_tss = tss[gene]
        n_sig = 0
        n_cis = 0
        n_cis_rsid = 0
        path = os.path.join(DECODE_DIR, fn)
        try:
            with gzip.open(path, "rt") as fh:
                header = fh.readline().rstrip("\n").split("\t")
                idx = {name: i for i, name in enumerate(header)}
                i_chrom = idx.get("Chrom")
                i_pos = idx.get("Pos")
                i_name = idx.get("Name")
                i_rsid = idx.get("rsids")
                i_beta = idx.get("Beta")
                i_pval = idx.get("Pval")
                i_se = idx.get("SE")
                i_n = idx.get("N")
                i_maf = idx.get("ImpMAF")
                for line in fh:
                    fields = line.rstrip("\n").split("\t")
                    try:
                        pval = float(fields[i_pval])
                    except (ValueError, TypeError):
                        continue
                    if pval >= P_THRESH:
                        continue
                    n_sig += 1
                    chrom = fields[i_chrom]
                    try:
                        pos = int(fields[i_pos])
                    except (ValueError, TypeError):
                        continue
                    if chrom == chrom_tss and abs(pos - pos_tss) <= CIS_WINDOW:
                        n_cis += 1
                        rsid = fields[i_rsid].strip() if i_rsid is not None else ""
                        if rsid and rsid.lower() != "nan":
                            n_cis_rsid += 1
                        try:
                            beta = float(fields[i_beta])
                            se = float(fields[i_se])
                        except (ValueError, TypeError):
                            beta, se = float("nan"), float("nan")
                        n_val = fields[i_n].strip() if i_n is not None else ""
                        try:
                            maf = float(fields[i_maf])
                        except (ValueError, TypeError):
                            maf = float("nan")
                        vname = fields[i_name] if i_name is not None else ""
                        cis.append((gene, vname, rsid, chrom, pos,
                                    f"{beta:.6g}", f"{se:.6g}", n_val,
                                    f"{maf:.6g}", f"{pval:.3e}"))
        except Exception as e:
            sys.stderr.write(f"SKIP (read error, likely partial/incomplete download): {fn} -> {e}\n")
            summary.append((gene, fn, n_sig, n_cis, n_cis_rsid, 1))
            continue
        summary.append((gene, fn, n_sig, n_cis, n_cis_rsid, 0))
        sys.stderr.write(f"{gene}: n_sig={n_sig} n_cis={n_cis} n_cis_with_rsid={n_cis_rsid}\n")

    names = set(r[1] for r in cis)
    sys.stderr.write(f"\ncollected {len(cis)} cis instruments across {len(names)} unique variant Names\n")

    # Pass 2: stream the large annotated file ONCE, keep eaf only for our Names
    eaf_dict = {}
    if os.path.exists(ANNOT):
        sys.stderr.write(f"streaming {os.path.basename(ANNOT)} (~27M rows) for exact effectAlleleFreq ...\n")
        kept = 0
        try:
            with gzip.open(ANNOT, "rt") as fh:
                hdr = fh.readline().rstrip("\n").split("\t")
                aidx = {name: i for i, name in enumerate(hdr)}
                a_name = aidx.get("Name")
                a_eaf = aidx.get("effectAlleleFreq")
                if a_name is None or a_eaf is None:
                    sys.stderr.write("annotated header missing Name/effectAlleleFreq; fallback ImpMAF.\n")
                else:
                    for line in fh:
                        f = line.rstrip("\n").split("\t")
                        nm = f[a_name]
                        if nm in names:
                            try:
                                eaf_dict[nm] = float(f[a_eaf])
                                kept += 1
                            except (ValueError, TypeError):
                                continue
        except Exception as e:
            sys.stderr.write(f"annotated read error ({e}); fallback ImpMAF.\n")
        sys.stderr.write(f"  matched exact eaf for {kept} of {len(names)} collected Names\n")
    else:
        sys.stderr.write("annotated eaf file NOT present; using ImpMAF (conservative fallback).\n")

    # Emit instruments with resolved eaf + source
    with open(OUT_INST, "w") as out:
        out.write("gene\tvariant\trsid\tchrom\tpos\tbeta_exposure\tse_exposure\tn_exposure\teaf\teaf_source\tpval_exposure\n")
        for r in cis:
            gene, vname, rsid, chrom, pos, beta, se, n_val, maf, pval = r
            if vname in eaf_dict:
                eaf_val = eaf_dict[vname]
                src = "annot"
            else:
                eaf_val = float(maf) if maf != "nan" else float("nan")
                src = "ImpMAF"
            out.write("\t".join([gene, vname, rsid, chrom, str(pos), beta, se, n_val,
                                 f"{eaf_val:.6g}", src, pval]) + "\n")

    with open(OUT_SUM, "w") as out:
        out.write("gene\tfile\tn_significant\tn_cis\tn_cis_with_rsid\tpartial_skipped\n")
        for r in summary:
            out.write("\t".join(str(x) for x in r) + "\n")

    sys.stderr.write(f"\nWROTE {OUT_INST} ({len(cis)} cis instruments)\n")
    sys.stderr.write(f"WROTE {OUT_SUM}\n")
    print("gene\tn_sig\tn_cis\tn_cis_rsid\tpartial")
    for r in summary:
        print(f"{r[0]}\t{r[2]}\t{r[3]}\t{r[4]}\t{r[5]}")


if __name__ == "__main__":
    main()
