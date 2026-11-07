#!/usr/bin/env python3
# decode_mr_nonukb.py
# ---------------------------------------------------------------------------
# Pre-specified replication of the 13 discovery-stage nominal MR hits in
# OUTCOME GWAS that are NOT UK Biobank (or are explicitly flagged as
# UKB-containing but distinct, or cross-ancestry).
#
# Design discipline (no outcome shopping):
#   * The replication panel (20 GWAS) and the 13 (gene, trait) targets are
#     FIXED below, before any association is fetched. Every test is reported,
#     including nulls; BH correction is applied across ALL pre-specified tests.
#   * Source tiers are assigned from ONLINE-VERIFIED study descriptions:
#       INDEPENDENT_NON_UKB   Gieger 2011 Nature (66,867 EUR, 13-country
#                             pre-UKB consortium); Benyamin 2014 ferritin.
#       CROSS_ANCESTRY_EAS    Biobank Japan / Sakaue 2021 / Chen 2020 EAS.
#       UKB_CONTAINING_DISTINCT  Astle 2016 Cell = UK Biobank + INTERVAL
#                             (verified online) -> NOT independent of UKB.
#       UNVERIFIED_NON_UKB_CLAIM  Ligthart 2018 / Howe 2021 / Borges 2020:
#                             cohort composition NOT individually verified.
#   * Empirical source-duplication check (learned from the earlier fake
#     replication): for every panel GWAS, compare per-SNP raw beta/se against
#     EVERY discovery-stage GWAS. Identical beta/se on shared rsids means the
#     same underlying GWAS was uploaded twice -> NOT a replication.
#   * Cross-ancestry (EAS) tests are reported separately: deCODE cis instruments
#     are Iceland-specific, so low SNP coverage there is expected and a null
#     is NOT interpretable as non-replication.
#   * A replication verdict requires nominal p<0.05 AND the SAME effect
#     direction as the discovery MR estimate (discovery_beta column, read from
#     layer1/decode_mr_panel_estimates.tsv). An opposite-direction significant
#     hit is labelled OPPOSITE_DIRECTION_not_replication, never "replicated".
#
# Estimator: fixed-effect IVW (Wald ratio when n_iv=1), Q heterogeneity.
#   b   = sum(w_i * theta_i)/sum(w_i), theta_i = beta_out/beta_exp,
#   w_i = 1/se_theta_i^2, se_theta_i = se_out/|beta_exp|,
#   se  = sqrt(1/sum(w_i)), p = erfc(|b/se|/sqrt(2)),
#   Q   = sum(w_i*(theta_i-b)^2), Q_p = chi2 upper tail with n_iv-1 df.
#
# OUTPUT: layer1/decode_mr_nonukb.tsv               (one row per test)
#         layer1/decode_mr_nonukb_associations.tsv   (per-SNP audit trail)
#         layer1/decode_mr_nonukb_source_audit.tsv   (source-duplication check)
#
# USAGE: python3 config/decode_mr_nonukb.py --root <ROOT> --jwt-file <PATH>
# ---------------------------------------------------------------------------
import argparse
import csv
import json
import math
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decode_mr_panel as dmp   # api_post / harmonise / norm_sf / chi2_sf / bh_adjust

# ---- FIXED replication panel (id, label, trait_key, source_tier, N) ----
PANEL = [
    ("ieu-a-1008",            "PLT_Gieger2011",        "PLT",  "INDEPENDENT_NON_UKB",      66867),
    ("ebi-a-GCST004603",      "PLT_Astle2016",         "PLT",  "UKB_CONTAINING_DISTINCT", 166066),
    ("bbj-a-49",              "PLT_BBJ2019_EAS",       "PLT",  "CROSS_ANCESTRY_EAS",      108208),
    ("ebi-a-GCST90018749",    "PLT_Sakaue2021_EAS",    "PLT",  "CROSS_ANCESTRY_EAS",      148623),
    ("ebi-a-GCST90002358",    "PLT_Chen2020_EAS",      "PLT",  "CROSS_ANCESTRY_EAS",      145648),
    ("ieu-b-35",              "CRP_Ligthart2018",      "CRP",  "UNVERIFIED_NON_UKB_CLAIM",204402),
    ("bbj-a-14",              "CRP_BBJ2019_EAS",       "CRP",  "CROSS_ANCESTRY_EAS",       75391),
    ("ebi-a-GCST90018730",    "CRP_Sakaue2021_EAS",    "CRP",  "CROSS_ANCESTRY_EAS",       83025),
    ("ieu-b-4764",            "CRP_Howe2021",          "CRP",  "UNVERIFIED_NON_UKB_CLAIM", 61308),
    ("ebi-a-GCST004610",      "WBC_Astle2016",         "WBC",  "UKB_CONTAINING_DISTINCT", 172435),
    ("bbj-a-58",              "WBC_BBJ2019_EAS",       "WBC",  "CROSS_ANCESTRY_EAS",      107964),
    ("ebi-a-GCST90018758",    "WBC_Sakaue2021_EAS",    "WBC",  "CROSS_ANCESTRY_EAS",      154355),
    ("ebi-a-GCST90002375",    "WBC_Chen2020_EAS",      "WBC",  "CROSS_ANCESTRY_EAS",      151807),
    ("ebi-a-GCST004629",      "NEU_Astle2016",         "NEU",  "UKB_CONTAINING_DISTINCT", 170702),
    ("bbj-a-44",              "NEU_BBJ2019_EAS",       "NEU",  "CROSS_ANCESTRY_EAS",       62076),
    ("ebi-a-GCST90018748",    "NEU_Sakaue2021_EAS",    "NEU",  "CROSS_ANCESTRY_EAS",       82810),
    ("ebi-a-GCST90002352",    "NEU_Chen2020_EAS",      "NEU",  "CROSS_ANCESTRY_EAS",       78744),
    ("ebi-a-GCST004627",      "LYM_Astle2016",         "LYM",  "UKB_CONTAINING_DISTINCT", 171643),
    ("ieu-a-1050",            "FER_Benyamin2014",      "FER",  "INDEPENDENT_NON_UKB",      23986),
    ("met-d-GlycA",           "GLY_Borges2020",        "GLY",  "UNVERIFIED_NON_UKB_CLAIM",115078),
]

# ---- FIXED replication targets: 13 discovery nominal hits ----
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
    ("PSME2",  "SEP",  "ieu-b-4982",         0.04302),  # no independent source
    ("ENPP2",  "WBC",  "ieu-b-30",           0.04463),
    ("TXNDC5", "LYM",  "ieu-b-32",           0.04532),
]


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--jwt-file", required=True)
    a = ap.parse_args()
    root = a.root
    l1 = os.path.join(root, "layer1")
    jwt = open(a.jwt_file, encoding="utf-8").read().strip()

    # ---- clumped leads + exposure alleles ----
    leads = defaultdict(list)
    with open(os.path.join(l1, "decode_cis_clumped.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            leads[r["gene"]].append(r["rsid"])
    exp_allele = {}
    with open(os.path.join(l1, "decode_mr_panel_associations.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            exp_allele[(r["gene"], r["rsid"])] = (r["exp_ea"], r["exp_oa"],
                                                  float(r["beta_exp"]),
                                                  float(r["se_exp"]))
    # discovery-stage raw associations for source-duplication check
    disc = defaultdict(dict)
    with open(os.path.join(l1, "decode_mr_panel_associations.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("beta_out_raw"):
                disc[r["outcome_id"]][r["rsid"]] = (float(r["beta_out_raw"]),
                                                    float(r["se_out"]))
    log("discovery GWAS with raw assoc: %d" % len(disc))

    # ---- discovery MR estimates, for DIRECTION consistency ----
    # A nominally significant hit with the OPPOSITE sign is NOT a replication.
    # Beta comes from the authoritative panel artifact, never from memory.
    disc_beta = {}
    with open(os.path.join(l1, "decode_mr_panel_estimates.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("b"):
                disc_beta[(r["gene"], r["outcome_id"])] = float(r["b"])
    missing = [(g, d) for g, _, d, _ in TARGETS if (g, d) not in disc_beta]
    if missing:
        log("FATAL: no discovery beta for %s" % missing)
        sys.exit(2)
    log("discovery betas loaded: %d (all %d targets covered)"
        % (len(disc_beta), len(TARGETS)))

    # ---- pre-specified test matrix ----
    by_trait = defaultdict(list)
    for oid, lab, key, tier, N in PANEL:
        by_trait[key].append((oid, lab, tier, N))
    tests = []
    for gene, key, disc_id, disc_p in TARGETS:
        for oid, lab, tier, N in by_trait.get(key, []):
            tests.append((gene, key, disc_id, disc_p, oid, lab, tier, N,
                          disc_beta[(gene, disc_id)]))
    M = len(tests)
    log("pre-specified replication tests: %d (panel=%d GWAS, targets=%d)" %
        (M, len(PANEL), len(TARGETS)))

    all_rs = sorted({rs for v in leads.values() for rs in v})
    ids = [p[0] for p in PANEL]
    # fetch associations: chunk 6 variants x 9 ids (<=54, API cap 64)
    raw = []
    t0 = time.time()
    for i in range(0, len(all_rs), 6):
        for j in range(0, len(ids), 9):
            rows = dmp.api_post(jwt, all_rs[i:i + 6], ids[j:j + 9])
            raw.extend(rows if isinstance(rows, list) else [])
            time.sleep(0.12)
    log("fetched %d association rows in %.0fs" % (len(raw), time.time() - t0))

    by_id = defaultdict(lambda: defaultdict(dict))
    for x in raw:
        by_id[x.get("id", "")][x.get("rsid", "")] = x

    # ---- source-duplication audit (empirical, per SNP) ----
    src_audit = []
    dup_ids = set()
    for oid, lab, key, tier, N in PANEL:
        cur = by_id.get(oid, {})
        best_match, best_frac, best_n = "", 0.0, 0
        for did, dmap in disc.items():
            shared = [rs for rs in cur if rs in dmap]
            if not shared:
                continue
            same = sum(1 for rs in shared
                       if abs(float(cur[rs].get("beta", 0)) - dmap[rs][0]) < 1e-9
                       and abs(float(cur[rs].get("se", 0)) - dmap[rs][1]) < 1e-9)
            frac = same / len(shared)
            # record the widest comparison even when zero beta/se match,
            # otherwise the audit column misleadingly shows shared=0
            if frac > best_frac or (frac == best_frac and len(shared) > best_n):
                best_match, best_frac, best_n = did, frac, len(shared)
        status = ("DUPLICATE_OF_" + best_match) if best_frac >= 0.9 and best_n >= 3 \
                 else "DISTINCT_SOURCE"
        if status.startswith("DUPLICATE"):
            dup_ids.add(oid)
        src_audit.append(dict(outcome_id=oid, outcome_label=lab, source_tier=tier,
                              n_snp=len(cur), best_discovery_match=best_match,
                              n_shared=best_n, frac_identical="%.4f" % best_frac,
                              source_status=status))
    log("source-duplication audit: %d / %d flagged DUPLICATE"
        % (len(dup_ids), len(PANEL)))

    # ---- per-test IVW ----
    results, snp_rows = [], []
    for gene, key, disc_id, disc_p, oid, lab, tier, N, disc_b in tests:
        rs_list = leads.get(gene, [])
        rows = []
        for rs in rs_list:
            x = by_id.get(oid, {}).get(rs)
            ea = exp_allele.get((gene, rs))
            if x is None or ea is None:
                continue
            sign, reason = dmp.harmonise(ea[0], ea[1],
                                         x.get("ea", ""), x.get("nea", ""))
            if sign == 0:
                snp_rows.append(dict(gene=gene, outcome_id=oid, outcome_label=lab,
                                     rsid=rs, used="FALSE", drop_reason=reason))
                continue
            try:
                bo = sign * float(x["beta"])
                se = float(x["se"])
                bx = ea[2]
            except (ValueError, TypeError, KeyError):
                continue
            if not (math.isfinite(bo) and math.isfinite(se)) or se <= 0 or bx == 0:
                continue
            theta = bo / bx
            setheta = se / abs(bx)
            rows.append((rs, theta, setheta, bo, se, bx))
            snp_rows.append(dict(gene=gene, outcome_id=oid, outcome_label=lab,
                                 rsid=rs, used="TRUE", drop_reason="",
                                 beta_out_raw="%.8g" % float(x["beta"]),
                                 beta_out_harmonised="%.8g" % bo,
                                 se_out="%.8g" % se,
                                 beta_exp="%.8g" % bx,
                                 wald_ratio="%.8g" % theta,
                                 se_wald="%.8g" % setheta,
                                 orientation=str(sign)))
        n_iv = len(rows)
        rec = dict(gene=gene, trait_key=key, discovery_outcome_id=disc_id,
                   discovery_p="%.6g" % disc_p,
                   discovery_beta="%.6f" % disc_b,
                   outcome_id=oid, outcome_label=lab, source_tier=tier,
                   n=N, n_iv_total=len(rs_list), n_iv=n_iv,
                   coverage="%.3f" % (n_iv / len(rs_list) if rs_list else 0),
                   source_status=next(s["source_status"] for s in src_audit
                                      if s["outcome_id"] == oid),
                   direction_consistent="")
        if n_iv == 0:
            rec.update(b="", se="", p="", effect="", effect_lo="", effect_hi="",
                       Q="", Q_p="", verdict="NO_INSTRUMENT_COVERAGE")
        else:
            w = [1.0 / s ** 2 for _, _, s, _, _, _ in rows]
            th = [r[1] for r in rows]
            sw = sum(w)
            b = sum(wi * ti for wi, ti in zip(w, th)) / sw
            se = math.sqrt(1.0 / sw)
            p = dmp.norm_sf(b / se)
            Q = sum(wi * (ti - b) ** 2 for wi, ti in zip(w, th))
            Qp = dmp.chi2_sf(Q, n_iv - 1) if n_iv > 1 else float("nan")
            # Replication requires BOTH nominal significance AND the SAME
            # effect direction as the discovery MR estimate. (The previous
            # `same_dir = b * (1 if disc_p else 1)` was dead code: disc_p is a
            # p-value, always truthy, so the multiplier was always 1 and no
            # direction check ever happened despite the comment claiming one.)
            same = (b * disc_b > 0)
            if p < 0.05 and same:
                verdict = "NOMINAL_REPLICATION"
            elif p < 0.05 and not same:
                verdict = "OPPOSITE_DIRECTION_not_replication"
            else:
                verdict = "NOT_replicated"
            rec.update(b="%.8f" % b, se="%.8f" % se, p="%.6g" % p,
                       effect="%.6f" % b,
                       effect_lo="%.6f" % (b - 1.96 * se),
                       effect_hi="%.6f" % (b + 1.96 * se),
                       Q="%.6f" % Q, Q_p="%.6g" % Qp if n_iv > 1 else "",
                       direction_consistent="TRUE" if same else "FALSE",
                       verdict=verdict)
        results.append(rec)

    # ---- global BH across ALL pre-specified tests ----
    tested = [r for r in results if r["p"] != ""]
    q = dmp.bh_adjust([float(r["p"]) for r in tested])
    for r, qv in zip(tested, q):
        r["p_BH_global"] = "%.6g" % qv
    for r in results:
        r.setdefault("p_BH_global", "")
        if r["source_status"].startswith("DUPLICATE"):
            r["verdict"] = "INVALID_DUPLICATE_SOURCE"
        elif r["source_tier"] == "CROSS_ANCESTRY_EAS" and r["n_iv"] < 2:
            r["verdict"] = "UNINTERPRETABLE_LOW_COVERAGE_EAS"

    def dump(name, rows):
        if not rows:
            log("WARN: no rows for " + name)
            return
        cols = list(rows[0].keys())
        with open(os.path.join(l1, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t",
                               extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        log("-> %s (%d rows)" % (name, len(rows)))

    dump("decode_mr_nonukb.tsv", results)
    dump("decode_mr_nonukb_associations.tsv", snp_rows)
    dump("decode_mr_nonukb_source_audit.tsv", src_audit)

    # ---- console summary ----
    log("\n=== SOURCE AUDIT ===")
    for s in src_audit:
        log("  %-24s n=%3d  best=%-24s shared=%3s identical=%s  %s"
            % (s["outcome_id"], s["n_snp"], s["best_discovery_match"],
               s["n_shared"], s["frac_identical"], s["source_status"]))
    log("\n=== ALL nominal p<0.05 (global BH M=%d) ===" % M)
    for r in sorted(tested, key=lambda x: float(x["p"])):
        if float(r["p"]) >= 0.05:
            break
        log("  %-7s %-22s %-26s n_iv=%s p=%-10s BH=%-10s %s  %s"
            % (r["gene"], r["outcome_label"], r["source_tier"], r["n_iv"],
               r["p"], r["p_BH_global"], r["source_status"], r["verdict"]))
    log("\n=== INDEPENDENT_NON_UKB tier: ALL results (no cherry-picking) ===")
    for r in results:
        if r["source_tier"] == "INDEPENDENT_NON_UKB":
            log("  %-7s %-22s n_iv=%s p=%-10s BH=%-10s effect=%s  %s"
                % (r["gene"], r["outcome_label"], r["n_iv"], r["p"] or "NA",
                   r["p_BH_global"] or "NA", r["effect"] or "NA", r["verdict"]))


if __name__ == "__main__":
    main()
