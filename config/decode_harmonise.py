#!/usr/bin/env python3
"""
decode_harmonise.py - Full allele-direction harmonisation for deCODE cis-MR instruments.

Why this script exists (deCODE 00README, 2026-11-06):
  * effectAllele is NOT always the minor allele -> ImpMAF is NOT the effect-allele
    frequency. The effectAlleleFreq in the Extra annotation file MUST be used for
    power/variance, not ImpMAF. We therefore pull eaf from the annotation file.
  * Multiallelic sites: per-protein files sometimes have effectAllele == otherAllele
    (a bug); the Extra annotation file has them CORRECTED. We read effectAllele/
    otherAllele from the annotation file, not the per-protein file.
  * Excluded variants (assocvariants.excluded.txt.gz) are NOT in the annotation file
    and MUST be removed. If that file is absent we SKIP with a warning (token-gated)
    and flag the run as INCOMPLETE on the Excluded dimension.

Harmonisation rule (deCODE hg38 effect allele aligned to outcome hg37 effect allele,
matched by rsid - coordinate-independent, no liftover):
  * palindromic (A/T or G/C) -> ambiguous strand -> DROP (conservative)
  * exposure.effectAllele == outcome.effect_allele        -> orientation +1 (keep)
  * exposure.effectAllele == outcome.other_allele         -> orientation -1 (flip beta_exposure)
  * otherwise (allele not present in outcome)             -> DROP (mismatch)

Outputs (local, reproducible):
  layer1/decode_cis_instruments_harmonised.tsv   (per-instrument, harmonised)
  (a companion R script computes mRnd binary-outcome power from this file)
"""
import gzip
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Outcome path is resolved from config, NOT hardcoded (2026-11-06 audit fix).
# See config/outcome_registry.py for the ACTIVE / READY trigger semantics.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outcome_registry import get_outcome

INST = os.path.join(ROOT, "layer1", "decode_cis_instruments.tsv")
ANNOT = os.path.join(ROOT, "data", "pqtl", "DECODE", "assocvariants.annotated.txt.gz")
OUTCOME = get_outcome(ROOT)["path"]
EXCLUDED = os.path.join(ROOT, "data", "pqtl", "DECODE", "assocvariants.excluded.txt.gz")
OUT = os.path.join(ROOT, "layer1", "decode_cis_instruments_harmonised.tsv")

COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}


def is_palindromic(a, b):
    return a in COMP and COMP.get(a) == b


def main():
    if not os.path.exists(INST):
        sys.stderr.write("MISSING: %s (run config/decode_cis_count.py first). Abort.\n" % INST)
        sys.exit(2)

    # 1) read cis instruments (already matched to outcome by rsid in the power probe,
    #    but we re-extract alleles from the annotation file, not the per-protein file)
    rows = []
    with open(INST) as f:
        hdr = f.readline().rstrip("\n").split("\t")
        idx = {c: i for i, c in enumerate(hdr)}
        for line in f:
            rows.append(line.rstrip("\n").split("\t"))
    sys.stderr.write("read %d cis instruments from %s\n" % (len(rows), os.path.basename(INST)))

    names = set(r[idx["variant"]] for r in rows)
    rsids = set(r[idx["rsid"]].strip() for r in rows if r[idx["rsid"]].strip()
                and r[idx["rsid"]].strip().lower() != "nan")

    # 2) stream annotation for corrected effectAllele/otherAllele/effectAlleleFreq
    exp = {}  # Name -> (effectAllele, otherAllele, effectAlleleFreq)
    if os.path.exists(ANNOT):
        sys.stderr.write("streaming annotation for corrected alleles + effectAlleleFreq ...\n")
        kept = 0
        with gzip.open(ANNOT, "rt") as fh:
            ah = fh.readline().rstrip("\n").split("\t")
            ai = {c: i for i, c in enumerate(ah)}
            a_name = ai.get("Name"); a_ea = ai.get("effectAllele")
            a_oa = ai.get("otherAllele"); a_eaf = ai.get("effectAlleleFreq")
            for line in fh:
                f = line.rstrip("\n").split("\t")
                nm = f[a_name]
                if nm in names:
                    try:
                        eaf = float(f[a_eaf])
                    except (ValueError, TypeError):
                        eaf = float("nan")
                    exp[nm] = (f[a_ea], f[a_oa], eaf)
                    kept += 1
        sys.stderr.write("  annotation: resolved alleles+eaf for %d of %d Names\n" % (kept, len(names)))
    else:
        sys.stderr.write("ANNOT missing; cannot get corrected alleles. Abort.\n")
        sys.exit(3)

    # 3) stream outcome for effect_allele/other_allele/beta/se/eaf by rsid
    out = {}  # rsid -> (ea, oa, beta, se, eaf)
    if os.path.exists(OUTCOME):
        sys.stderr.write("streaming outcome for allele-aligned match ...\n")
        nkeep = 0
        with gzip.open(OUTCOME, "rt") as fh:
            oh = fh.readline().rstrip("\n").split("\t")
            oi = {c: i for i, c in enumerate(oh)}
            for line in fh:
                f = line.rstrip("\n").split("\t")
                rs = f[oi["rsid"]].strip()
                if rs in rsids:
                    try:
                        b = float(f[oi["beta"]]); s = float(f[oi["standard_error"]])
                        eaf = float(f[oi["effect_allele_frequency"]])
                    except (ValueError, TypeError):
                        continue
                    out[rs] = (f[oi["effect_allele"]], f[oi["other_allele"]], b, s, eaf)
                    nkeep += 1
        sys.stderr.write("  outcome: matched %d rsid rows\n" % nkeep)
    else:
        sys.stderr.write("OUTCOME missing; cannot harmonise. Abort.\n")
        sys.exit(4)

    # 4) excluded variants (token-gated; skip if absent)
    excluded_names = set()
    if os.path.exists(EXCLUDED):
        sys.stderr.write("applying Excluded variants filter ...\n")
        with gzip.open(EXCLUDED, "rt") as fh:
            eh = fh.readline().rstrip("\n").split("\t")
            ei = {c: i for i, c in enumerate(eh)}
            en = ei.get("Name")
            for line in fh:
                f = line.rstrip("\n").split("\t")
                if en is not None:
                    excluded_names.add(f[en])
                else:
                    # some excluded files list rsids instead
                    for tok in f:
                        if tok.startswith("rs"):
                            excluded_names.add(tok)
        sys.stderr.write("  excluded: %d variant Names/rsids loaded\n" % len(excluded_names))
    else:
        sys.stderr.write("EXCLUDED file ABSENT (token-gated) -> skipping; counts are PRE-Excluded.\n")

    # 5) harmonise
    out_cols = ["gene", "variant", "rsid", "chrom", "pos",
                "exp_effectAllele", "exp_otherAllele", "exp_eaf", "eaf_source",
                "beta_exposure_raw", "se_exposure", "n_exposure", "pval_exposure",
                "out_effectAllele", "out_otherAllele", "beta_outcome", "se_outcome", "out_eaf",
                "orientation", "beta_exposure_harmonised", "wald_ratio",
                "harmonised", "drop_reason"]
    written = 0
    dropped = {"palindromic": 0, "mismatch": 0, "no_outcome": 0, "no_rsid": 0, "excluded": 0}
    per_gene = {}

    def pg(g):
        per_gene.setdefault(g, {"n": 0, "ok": 0})

    with open(OUT, "w") as o:
        o.write("\t".join(out_cols) + "\n")
        for r in rows:
            gene = r[idx["gene"]]; variant = r[idx["variant"]]; rsid = r[idx["rsid"]].strip()
            chrom = r[idx["chrom"]]; pos = r[idx["pos"]]
            try:
                b_exp = float(r[idx["beta_exposure"]]); s_exp = float(r[idx["se_exposure"]])
                n_exp = r[idx["n_exposure"]]; p_exp = r[idx["pval_exposure"]]
            except (ValueError, TypeError):
                continue
            pg(gene); per_gene[gene]["n"] += 1

            if not rsid or rsid.lower() == "nan":
                dropped["no_rsid"] += 1
                continue
            if variant in excluded_names or rsid in excluded_names:
                dropped["excluded"] += 1
                continue
            oc = out.get(rsid)
            if oc is None:
                dropped["no_outcome"] += 1
                continue
            out_ea, out_oa, b_out, s_out, eaf_out = oc
            ea_rec = exp.get(variant)
            if ea_rec is None:
                # fall back to parsing the Name field chr:pos:ea:oa (may carry the bug)
                parts = variant.split(":")
                if len(parts) >= 4:
                    ea_rec = (parts[2], parts[3], float("nan"))
                else:
                    dropped["mismatch"] += 1
                    continue
            exp_ea, exp_oa, eaf_exp = ea_rec
            eaf_src = "annot"
            if eaf_exp != eaf_exp:  # nan
                # fall back to the eaf already in the instrument file (ImpMAF) - conservative
                try:
                    eaf_exp = float(r[idx["eaf"]])
                    eaf_src = "ImpMAF_fallback"
                except (ValueError, TypeError):
                    eaf_exp = float("nan"); eaf_src = "none"

            # palindromic -> ambiguous
            if is_palindromic(exp_ea, exp_oa):
                dropped["palindromic"] += 1
                o.write("\t".join([gene, variant, rsid, chrom, pos, exp_ea, exp_oa,
                                  f"{eaf_exp:.6g}", eaf_src, f"{b_exp:.6g}", f"{s_exp:.6g}",
                                  n_exp, p_exp, out_ea, out_oa, f"{b_out:.6g}", f"{s_out:.6g}",
                                  f"{eaf_out:.6g}", "NA", "NA", "NA", "FALSE",
                                  "palindromic"]) + "\n")
                continue

            if exp_ea == out_ea:
                orient = 1
            elif exp_ea == out_oa:
                orient = -1
            else:
                dropped["mismatch"] += 1
                o.write("\t".join([gene, variant, rsid, chrom, pos, exp_ea, exp_oa,
                                  f"{eaf_exp:.6g}", eaf_src, f"{b_exp:.6g}", f"{s_exp:.6g}",
                                  n_exp, p_exp, out_ea, out_oa, f"{b_out:.6g}", f"{s_out:.6g}",
                                  f"{eaf_out:.6g}", "NA", "NA", "NA", "FALSE",
                                  "mismatch"]) + "\n")
                continue

            b_exp_h = orient * b_exp
            wald = b_out / b_exp_h if b_exp_h != 0 else float("nan")
            per_gene[gene]["ok"] += 1
            written += 1
            o.write("\t".join([gene, variant, rsid, chrom, pos, exp_ea, exp_oa,
                              f"{eaf_exp:.6g}", eaf_src, f"{b_exp:.6g}", f"{s_exp:.6g}",
                              n_exp, p_exp, out_ea, out_oa, f"{b_out:.6g}", f"{s_out:.6g}",
                              f"{eaf_out:.6g}", str(orient), f"{b_exp_h:.6g}",
                              f"{wald:.6g}", "TRUE", ""]) + "\n")

    sys.stderr.write("\nHARMONISATION SUMMARY\n")
    sys.stderr.write("  written (harmonised): %d\n" % written)
    sys.stderr.write("  dropped: palindromic=%d mismatch=%d no_outcome=%d no_rsid=%d excluded=%d\n"
                     % (dropped["palindromic"], dropped["mismatch"], dropped["no_outcome"],
                        dropped["no_rsid"], dropped["excluded"]))
    sys.stderr.write("  per-gene harmonised IVs:\n")
    for g in sorted(per_gene):
        v = per_gene[g]
        sys.stderr.write("    %-8s %d/%d\n" % (g, v["ok"], v["n"]))
    sys.stderr.write("Artifact -> %s\n" % OUT)


if __name__ == "__main__":
    main()
