#!/usr/bin/env python3
"""Add a genuinely independent, non-UK-Biobank cohort to the replication panel.

WHY THIS EXISTS
---------------
`config/decode_mr_nonukb.py` fixed a 20-GWAS panel in which only ONE cell was
both `INDEPENDENT_NON_UKB` and estimable: ENPP2-PLT against Gieger 2011, with
3 of 5 instruments and a 95% CI of -11.02 to +10.34 on that study's platelet
scale. That single wide null carried the paper's entire independent-replication
claim, so Limitations item 4 now has to say "absence of evidence". Round 11
adds a second, genuinely independent source instead of only hedging.

THE SOURCE
----------
Verma A et al., Science 2024;385:eadj1182 (PMID 39024449), VA Million Veteran
Program. Accession GCST90476296: platelet count (maximum of repeated measures,
inverse-normal transformed), 406,601 European-ancestry participants, GRCh38,
full summary statistics with tabix index. MVP is a US veterans cohort and
contains no UK Biobank participants, so it is independent of both UKB and of
the Icelandic deCODE exposure data. The phenotype is the maximum of repeated
counts rather than a single measurement, which is disclosed.

Round 12 adds the remaining seven traits (WBC, NEU, LYM, CRP, HbA1c, ferritin,
sepsis). The sepsis file is a PheCode case-control GWAS and reports
`odds_ratio` instead of `beta`; the point estimate is converted to log(OR) at
read time and `standard_error` is already the SE of log(OR), so no transform is
applied to it.

DESIGN DISCIPLINE (unchanged from the fixed panel)
--------------------------------------------------
* The target list is NOT expanded. Only the 13 pre-specified (gene, trait)
  pairs from `decode_mr_nonukb.py` are tested against the new source, so this
  adds sources, not outcomes. For platelet count that is ENPP2 alone.
* Same clumped leads, same harmonisation rule, same fixed-effect IVW, same
  verdict rule (nominal p < 0.05 AND same direction as the discovery estimate).
* The per-SNP beta/SE of the new source are compared with every discovery GWAS
  at the shared rsids; identical values would mean a re-upload, not a
  replication.
* All values come from the downloaded artefact; nothing is typed by hand.

OUTPUT
------
layer1/mvp_nonukb_replication.tsv        one row per test, same schema as
                                         decode_mr_nonukb.tsv
layer1/mvp_nonukb_associations.tsv       per-SNP audit trail
layer1/mvp_nonukb_source_audit.tsv       source-duplication check vs discovery

USAGE
  python3 config/mvp_nonukb_replication.py --root .
"""
from __future__ import annotations

import argparse
import csv
import gzip
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decode_mr_panel as dmp  # harmonise / norm_sf / chi2_sf / bh_adjust

# ---- NEW SOURCES (one row per downloaded MVP summary-statistics file) ----
# trait_key must match the keys used in decode_mr_nonukb.py
# Round 11 shipped platelet only, because that was the one target the paper's
# prose depended on. Round 12 completes the set: every trait_key that appears in
# TARGETS now has a Veteran-cohort file, so all 13 pre-specified targets get an
# independent test instead of one. Phenotype convention is held constant -
# the MAXIMUM of repeated measures in every source - so the "which measurement"
# choice cannot differ between traits.
SOURCES = [
    dict(gwas_id="GCST90476296", label="PLT_MVP2024_EUR", trait_key="PLT",
         tier="INDEPENDENT_NON_UKB", n=406601,
         path="data/outcome/MVP_PLT_GCST90476296.h.tsv.gz",
         phenotype="platelet count (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90476451", label="WBC_MVP2024_EUR", trait_key="WBC",
         tier="INDEPENDENT_NON_UKB", n=380686,
         path="data/outcome/MVP_WBC_GCST90476451.h.tsv.gz",
         phenotype="white blood cell count (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90475526", label="NEU_MVP2024_EUR", trait_key="NEU",
         tier="INDEPENDENT_NON_UKB", n=274370,
         path="data/outcome/MVP_NEU_GCST90475526.h.tsv.gz",
         phenotype="neutrophil absolute count (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90475423", label="LYM_MVP2024_EUR", trait_key="LYM",
         tier="INDEPENDENT_NON_UKB", n=253142,
         path="data/outcome/MVP_LYM_GCST90475423.h.tsv.gz",
         phenotype="lymphocyte absolute count (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90476643", label="CRP_MVP2024_EUR", trait_key="CRP",
         tier="INDEPENDENT_NON_UKB", n=26548,
         path="data/outcome/MVP_CRP_GCST90476643.h.tsv.gz",
         phenotype="C-reactive protein, mg/L (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90475091", label="GLY_MVP2024_EUR", trait_key="GLY",
         tier="INDEPENDENT_NON_UKB", n=338857,
         path="data/outcome/MVP_GLY_GCST90475091.h.tsv.gz",
         phenotype="HbA1c (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90475311", label="FER_MVP2024_EUR", trait_key="FER",
         tier="INDEPENDENT_NON_UKB", n=89503,
         path="data/outcome/MVP_FER_GCST90475311.h.tsv.gz",
         phenotype="ferritin (maximum of repeated measures, inv-norm)",
         ancestry="European (US veterans)"),
    dict(gwas_id="GCST90479342", label="SEP_MVP2024_EUR", trait_key="SEP",
         tier="INDEPENDENT_NON_UKB", n=437133,
         path="data/outcome/MVP_SEP_GCST90479342.h.tsv.gz",
         phenotype="sepsis, PheCode 994.2 (case-control; 15,503 cases)",
         ancestry="European (US veterans)"),
]

# ---- The 13 pre-specified targets, verbatim from decode_mr_nonukb.py ----
TARGETS = [
    ("ENPP2",  "CRP",  "ebi-a-GCST90018950", 0.0009418),
    ("ENPP2",  "PLT",  "ebi-a-GCST90028999", 0.002247),
    ("CXCL8",  "WBC",  "ieu-b-30",           0.004261),
    ("ENPP2",  "GLY",  "ebi-a-GCST90092821", 0.004348),
    ("HMOX1",  "FER",  "ieu-b-5115",         0.006074),
    ("MMP9",   "LYM",  "ieu-b-32",           0.01823),
    ("CXCL8",  "NEU",  "ieu-b-34",           0.02271),
    ("TLR2",   "FER",  "ieu-b-5115",         0.0382),
    ("MMP9",   "WBC",  "ieu-b-30",           0.04029),
    ("MMP9",   "NEU",  "ieu-b-34",           0.04039),
    ("PSME2",  "SEP",  "ieu-b-4982",         0.04302),
    ("ENPP2",  "WBC",  "ieu-b-30",           0.04463),
    ("TXNDC5", "LYM",  "ieu-b-32",           0.04532),
]

# GWAS-SSF harmonised column names; resolved from the header at read time so a
# rename in the archive cannot silently produce empty results.
COLMAP = {
    "rsid": ("hm_rsid", "rsid", "rs_id"),
    "ea": ("hm_effect_allele", "effect_allele"),
    "oa": ("hm_other_allele", "other_allele"),
    "beta": ("hm_beta", "beta"),
    "se": ("standard_error", "se"),
    "p": ("p_value", "pval"),
    "eaf": ("hm_effect_allele_frequency", "effect_allele_frequency", "eaf"),
}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def resolve(header):
    out = {}
    for key, cands in COLMAP.items():
        for c in cands:
            if c in header:
                out[key] = header.index(c)
                break
        else:
            if key == "beta" and "odds_ratio" in header:
                # Case-control GWAS in GWAS-SSF report odds_ratio rather than
                # beta; the MR unit is log(OR), and standard_error in such files
                # is already the SE of log(OR), so only the point estimate needs
                # transforming. Flagged so the caller cannot forget.
                out["beta"] = header.index("odds_ratio")
                out["beta_is_odds_ratio"] = True
                continue
            raise SystemExit("FATAL: none of %s found in header %s"
                             % (cands, header))
    return out


def fnum(x):
    """float() that maps the archive's NA/'' sentinels to NaN instead of raising."""
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def beta_value(parts, cols):
    """Point estimate on the log scale, whatever column the source reports."""
    v = fnum(parts[cols["beta"]])
    if not math.isfinite(v):
        return float("nan")
    return math.log(v) if cols.get("beta_is_odds_ratio") else v


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    root = a.root
    l1 = os.path.join(root, "layer1")

    # ---- clumped leads and exposure beta/SE ----
    leads = defaultdict(list)
    with open(os.path.join(l1, "decode_cis_clumped.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            leads[r["gene"]].append(r["rsid"])

    exp = {}
    disc_raw = defaultdict(dict)
    with open(os.path.join(l1, "decode_mr_panel_associations.tsv"),
              encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            exp[(r["gene"], r["rsid"])] = (r["exp_ea"], r["exp_oa"],
                                           float(r["beta_exp"]),
                                           float(r["se_exp"]))
            if r.get("beta_out_raw"):
                disc_raw[r["outcome_id"]][r["rsid"]] = (
                    float(r["beta_out_raw"]), float(r["se_out"]))

    disc_beta = {}
    with open(os.path.join(l1, "decode_mr_panel_estimates.tsv"),
              encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("b"):
                disc_beta[(r["gene"], r["outcome_id"])] = float(r["b"])

    all_rs = {rs for v in leads.values() for rs in v}

    # ---- stream each source once, keep only instrument rows ----
    got = {}
    for src in SOURCES:
        path = os.path.join(root, src["path"])
        if not os.path.exists(path):
            raise SystemExit("FATAL: %s missing" % path)
        grabbed = {}
        header = None
        cols = None
        n_line = 0
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                n_line += 1
                if header is None:
                    header = line.rstrip("\n").split("\t")
                    cols = resolve(header)
                    continue
                # cheap prefilter: the rsid must appear in the line at all
                if "rs" not in line:
                    continue
                parts = line.rstrip("\n").split("\t")
                rs = parts[cols["rsid"]]
                if rs in all_rs:
                    grabbed[rs] = parts
        log("%s: scanned %d lines, matched %d/%d instrument rsids"
            % (src["gwas_id"], n_line, len(grabbed), len(all_rs)))
        got[src["gwas_id"]] = (grabbed, cols)

    # ---- source-duplication audit against every discovery GWAS ----
    audit = []
    for src in SOURCES:
        grabbed, cols = got[src["gwas_id"]]
        best, best_frac, best_n = "", 0.0, 0
        for did, dmap in disc_raw.items():
            shared = [rs for rs in grabbed if rs in dmap]
            if not shared:
                continue
            same = 0
            for rs in shared:
                parts = grabbed[rs]
                b = beta_value(parts, cols)
                s = fnum(parts[cols["se"]])
                if abs(b - dmap[rs][0]) < 1e-9 and abs(s - dmap[rs][1]) < 1e-9:
                    same += 1
            frac = same / len(shared)
            if frac > best_frac or (frac == best_frac and len(shared) > best_n):
                best, best_frac, best_n = did, frac, len(shared)
        status = ("DUPLICATE_OF_" + best) if best_frac >= 0.9 and best_n >= 3 \
                 else "DISTINCT_SOURCE"
        audit.append(dict(gwas_id=src["gwas_id"], label=src["label"],
                          n_snp=len(grabbed), best_discovery_match=best,
                          n_shared=best_n, frac_identical="%.4f" % best_frac,
                          source_status=status, phenotype=src["phenotype"],
                          ancestry=src["ancestry"], n=src["n"]))
        log("source audit %s: best=%s shared=%d identical=%.3f -> %s"
            % (src["gwas_id"], best or "-", best_n, best_frac, status))

    # ---- tests: the 13 fixed targets x sources of the same trait ----
    by_key = defaultdict(list)
    for src in SOURCES:
        by_key[src["trait_key"]].append(src)

    results, snp_rows = [], []
    for gene, key, disc_id, disc_p in TARGETS:
        for src in by_key.get(key, []):
            grabbed, cols = got[src["gwas_id"]]
            dbeta = disc_beta[(gene, disc_id)]
            rs_list = leads.get(gene, [])
            rows = []
            for rs in rs_list:
                parts = grabbed.get(rs)
                ea = exp.get((gene, rs))
                if parts is None or ea is None:
                    snp_rows.append(dict(gene=gene, gwas_id=src["gwas_id"],
                                         label=src["label"], rsid=rs, used="FALSE",
                                         drop_reason="absent_from_source",
                                         beta_out_raw="", beta_out_harmonised="",
                                         se_out="", beta_exp="", wald_ratio="",
                                         se_wald="", orientation=""))
                    continue
                sign, reason = dmp.harmonise(ea[0], ea[1],
                                             parts[cols["ea"]],
                                             parts[cols["oa"]])
                if sign == 0:
                    snp_rows.append(dict(gene=gene, gwas_id=src["gwas_id"],
                                         label=src["label"], rsid=rs, used="FALSE",
                                         drop_reason=reason, beta_out_raw="",
                                         beta_out_harmonised="", se_out="",
                                         beta_exp="", wald_ratio="", se_wald="",
                                         orientation=""))
                    continue
                bo = sign * beta_value(parts, cols)
                se = fnum(parts[cols["se"]])
                bx = ea[2]
                if not (math.isfinite(bo) and math.isfinite(se)) or se <= 0 or bx == 0:
                    # record it: a silently dropped instrument would show up only
                    # as coverage < 1 with no explanation anywhere
                    snp_rows.append(dict(gene=gene, gwas_id=src["gwas_id"],
                                         label=src["label"], rsid=rs, used="FALSE",
                                         drop_reason="non_finite_effect_or_se",
                                         beta_out_raw="", beta_out_harmonised="",
                                         se_out="", beta_exp="", wald_ratio="",
                                         se_wald="", orientation=""))
                    continue
                theta = bo / bx
                setheta = se / abs(bx)
                rows.append((rs, theta, setheta))
                snp_rows.append(dict(gene=gene, gwas_id=src["gwas_id"],
                                     label=src["label"], rsid=rs, used="TRUE",
                                     drop_reason="",
                                     beta_out_raw="%.8g" % beta_value(parts, cols),
                                     beta_out_harmonised="%.8g" % bo,
                                     se_out="%.8g" % se,
                                     beta_exp="%.8g" % bx,
                                     wald_ratio="%.8g" % theta,
                                     se_wald="%.8g" % setheta,
                                     orientation=str(sign)))

            n_iv = len(rows)
            rec = dict(gene=gene, trait_key=key, discovery_outcome_id=disc_id,
                       discovery_p="%.6g" % disc_p,
                       discovery_beta="%.6f" % dbeta,
                       outcome_id=src["gwas_id"], outcome_label=src["label"],
                       source_tier=src["tier"], n=src["n"],
                       n_iv_total=len(rs_list), n_iv=n_iv,
                       coverage="%.3f" % (n_iv / len(rs_list) if rs_list else 0),
                       source_status=next(x["source_status"] for x in audit
                                          if x["gwas_id"] == src["gwas_id"]),
                       direction_consistent="")
            if n_iv == 0:
                rec.update(b="", se="", p="", effect="", effect_lo="",
                           effect_hi="", Q="", Q_p="",
                           verdict="NO_INSTRUMENT_COVERAGE")
            else:
                w = [1.0 / r[2] ** 2 for r in rows]
                th = [r[1] for r in rows]
                sw = sum(w)
                b = sum(wi * ti for wi, ti in zip(w, th)) / sw
                se = math.sqrt(1.0 / sw)
                p = dmp.norm_sf(b / se)
                Q = sum(wi * (ti - b) ** 2 for wi, ti in zip(w, th))
                Qp = dmp.chi2_sf(Q, n_iv - 1) if n_iv > 1 else float("nan")
                same = b * dbeta > 0
                verdict = ("NOMINAL_REPLICATION" if p < 0.05 and same else
                           "OPPOSITE_DIRECTION_not_replication" if p < 0.05
                           else "NOT_replicated")
                rec.update(b="%.8f" % b, se="%.8f" % se, p="%.6g" % p,
                           effect="%.6f" % b,
                           effect_lo="%.6f" % (b - 1.96 * se),
                           effect_hi="%.6f" % (b + 1.96 * se),
                           Q="%.6f" % Q,
                           Q_p="%.6g" % Qp if n_iv > 1 else "",
                           direction_consistent="TRUE" if same else "FALSE",
                           verdict=verdict)
            results.append(rec)

    def dump(name, rows):
        if not rows:
            raise SystemExit("FATAL: no rows for %s" % name)
        with open(os.path.join(l1, name), "w", newline="",
                  encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()),
                               delimiter="\t", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        log("-> %s (%d rows)" % (name, len(rows)))

    dump("mvp_nonukb_replication.tsv", results)
    dump("mvp_nonukb_associations.tsv", snp_rows)
    dump("mvp_nonukb_source_audit.tsv", audit)

    log("\n=== new independent tests ===")
    for r in results:
        log("  %-7s %-4s %-16s tier=%-20s n_iv=%d/%d p=%s %s"
            % (r["gene"], r["trait_key"], r["outcome_label"], r["source_tier"],
               r["n_iv"], r["n_iv_total"], r["p"] or "NA", r["verdict"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
