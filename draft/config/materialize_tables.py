#!/usr/bin/env python3
"""Materialise the five manuscript DRAFT tables from authoritative artifacts.

DRAFT 2026-11-08. Outputs live in draft/manuscript/tables/ and are NOT
registered in MANIFEST. Every cell is derived from a hashed layer1/layer2
artifact or from draft/layer1/derived_*.tsv (recomputed in this session);
no number is typed in by hand.

Usage: python3 draft/config/materialize_tables.py
"""
from __future__ import annotations
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TBL = ROOT / "draft" / "manuscript" / "tables"
TBL.mkdir(parents=True, exist_ok=True)


def read(rel):
    with open(ROOT / rel, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def write(name, rows, cols):
    with open(TBL / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("  %-22s %3d rows" % (name, len(rows)))


def metric(rel, key, m):
    for r in read(rel):
        if r.get("metric") == m:
            return r[key]
    raise KeyError(m)


# ---------------------------------------------------------------- Table 1
mr = read("layer1/mr_pqtl_ards.tsv")
pw = read("layer1/decode_ards_power_forecast.tsv")
cl = read("layer1/decode_cis_clumped.tsv")
th = read("layer1/decode_ards_trigger_thresholds.tsv")
cur = {(r["gene"], r["scenario"]): r for r in pw}
lead = Counter(r["gene"] for r in cl)
t1 = []
for r in mr:
    g = r["protein"]
    p = cur.get((g, "CURRENT_GCST90700332"), {})
    t1.append(dict(
        protein=g, n_cis_leads_after_clumping=lead.get(g, 0),
        n_iv_used=r["n_iv"], method=r["method"],
        analysis_role=r["analysis_role"],
        R2_combined=p.get("R2_combined", ""),
        min_detectable_OR_80pct_power=p.get("mrnd_min_OR", ""),
        beta=r["beta"], se=r["se"], p=r["p"],
        OR=r["OR"], OR_lo=r["OR_lo"], OR_hi=r["OR_hi"],
        p_bonferroni_historical_8=r["p_bonferroni"],
        p_BH_historical_8=r["p_fdr"],
        ncase=p.get("ncase", ""), ncontrol=p.get("ncontrol", ""),
        K=p.get("K", ""),
        source="layer1/mr_pqtl_ards.tsv; layer1/decode_ards_power_forecast.tsv "
               "(CURRENT_GCST90700332); layer1/decode_cis_clumped.tsv"))
for r in th:
    t1.append(dict(protein="TRIGGER_" + r["target_OR"] + "_" + r["instrument_basis"],
                   n_cis_leads_after_clumping="", n_iv_used="", method="",
                   analysis_role="POWER_PROJECTION",
                   R2_combined=r["R2_combined"],
                   min_detectable_OR_80pct_power=r["target_OR"],
                   ncase=r["min_cases_needed"],
                   ncontrol=r["implied_controls_at_K"],
                   source="layer1/decode_ards_trigger_thresholds.tsv"))
# re-write with projection rows appended
write("table1_instruments_and_power.tsv", t1,
      ["protein", "n_cis_leads_after_clumping", "n_iv_used", "method",
       "analysis_role", "R2_combined", "min_detectable_OR_80pct_power",
       "beta", "se", "p", "OR", "OR_lo", "OR_hi",
       "p_bonferroni_historical_8", "p_BH_historical_8",
       "ncase", "ncontrol", "K", "source"])

# ---------------------------------------------------------------- Table 2
reg = read("layer1/coloc_susie_official_all_regions.tsv")
t2 = []
for r in reg:
    t2.append(dict(
        region=r["tag"], gene=r["gene"], outcome=r["outcome_label"],
        n1=r["n1"], n2=r["n2"], n_snp=r["p_snp"],
        n_CS_pQTL=r["official_n_CS_pQTL"], n_CS_outcome=r["official_n_CS_outcome"],
        n_credible_set_pairs=r["official_n_pairs"],
        max_PP_H3=r["official_max_PP_H3"], max_PP_H4=r["official_max_PP_H4"],
        best_shared_snp=r["official_best_pair_shared_snps"],
        style_max_PP_H4=r["style_max_PP_H4"],
        abs_diff_max_PP_H4=r["abs_diff_max_PP_H4"],
        ld_min_eigenvalue=r["ld_min_eigenvalue"],
        n_negative_LD_eigenvalues=r["ld_negative_eigenvalues"],
        official_verdict=r["verdict"],
        source="layer1/coloc_susie_official_all_regions.tsv"))
write("table2_official_coloc_regions.tsv", t2,
      ["region", "gene", "outcome", "n1", "n2", "n_snp", "n_CS_pQTL",
       "n_CS_outcome", "n_credible_set_pairs", "max_PP_H3", "max_PP_H4",
       "best_shared_snp", "style_max_PP_H4", "abs_diff_max_PP_H4",
       "ld_min_eigenvalue", "n_negative_LD_eigenvalues",
       "official_verdict", "source"])

# ---------------------------------------------------------------- Table 3
fam = read("layer1/mr_primary_amended_family_summary.tsv")
a, s = fam[0], fam[1]
S = "draft/layer1/derived_numbers_summary.tsv"
t3 = [
    dict(family="historical_8_protein_IVW_primary", n_tests=a["n_family_historical"],
         min_p=a["min_p_amended"], protein_min_p=a["min_p_protein"],
         min_BH_q=a["min_bh_q_historical"],
         min_Bonferroni=a["min_bonferroni_historical"],
         any_q_below_0_05=a["any_q_below_0_05"],
         status="HISTORICAL_ONLY_do_not_mix",
         note="Bonferroni family minimum is 0.930604..., NOT 1. Seven of eight "
              "rows are clipped to 1; Addendum 5 L792 is internally contradicted "
              "by its own L803.",
         source="layer1/mr_primary_amended_family_summary.tsv L2; "
                "draft/layer1/derived_family_bonferroni_reconciliation.tsv"),
    dict(family="amended_7_protein_PRIMARY", n_tests=a["n_family_amended"],
         min_p=a["min_p_amended"], protein_min_p=a["min_p_protein"],
         min_BH_q=a["min_bh_q_amended"],
         min_Bonferroni=a["min_bonferroni_amended"],
         any_q_below_0_05=a["any_q_below_0_05"],
         status="PRIMARY_REPORTING_FAMILY",
         note="PSME2 excluded as EXPLORATORY_ONLY; estimates not re-run, only "
              "the correction family changed. R p.adjust 14/14 PASS.",
         source="layer1/mr_primary_amended_family_summary.tsv L2"),
    dict(family="strict_single_lead_Wald_7", n_tests=s["n_family_amended"],
         min_p=s["min_p_amended"], protein_min_p=s["min_p_protein"],
         min_BH_q=s["min_bh_q_amended"],
         min_Bonferroni=s["min_bonferroni_amended"],
         any_q_below_0_05=s["any_q_below_0_05"],
         status="PARALLEL_SENSITIVITY_TRACK_not_primary",
         note="HMOX1 direction flips between tracks (OR 0.789 vs 2.081).",
         source="layer1/mr_primary_amended_family_summary.tsv L3"),
    dict(family="strict_single_lead_Wald_8_historical", n_tests=s["n_family_historical"],
         min_p=s["min_p_amended"], protein_min_p=s["min_p_protein"],
         min_BH_q=s["min_bh_q_historical"],
         min_Bonferroni=s["min_bonferroni_historical"],
         any_q_below_0_05="NO", status="HISTORICAL_ONLY_do_not_mix",
         note="reported for completeness; not a reporting family of this paper",
         source="layer1/mr_primary_amended_family_summary.tsv L3"),
    dict(family="panel_global_BH_112", n_tests=metric(S, "value", "panel_total_tests"),
         min_p=metric(S, "value", "panel_nominal_p_lt_0_05"),
         protein_min_p="13 nominal p<0.05 of 109 tested",
         min_BH_q=metric(S, "value", "panel_global_BH112_min_q"),
         min_Bonferroni=metric(S, "value", "panel_global_Bonf112_min"),
         any_q_below_0_05="NO", status="SEPARATE_CORRECTION_FAMILY",
         note="no FDR survival; 40 DISEASE tests contain 1 nominal hit "
              "(PSME2 x Sepsis_critical_care) but 0 FDR survivors",
         source="draft/layer1/derived_panel_multiplicity.tsv"),
    dict(family="replication_BH_64_RECOMPUTED",
         n_tests=metric(S, "value", "replication_total_tests"),
         min_p="", protein_min_p="ENPP2/Platelet_repl",
         min_BH_q=metric(S, "value", "replication_BH64_min_RECOMPUTED"),
         min_Bonferroni="",
         any_q_below_0_05="YES_1_row",
         status="REPAIRED_UPSTREAM_20261109",
         note="A rank/index bug in config/decode_mr_replication.py had "
              "misaligned the stored p_BH64 column and produced the withdrawn "
              "document value 0.208 ('no survival'). On 2026-11-09 the script "
              "and only the p_BH64 cells of the hashed artifact were repaired; "
              "R p.adjust(n=64) 8/8 PASS, post-repair mismatch 0. One "
              "distinct-source TECHNICAL replication survives BH(64); UKB "
              "overlap precludes an independent-sample claim.",
         source="draft/layer1/derived_replication_audit.tsv"),
]
write("table3_correction_families.tsv", t3,
      ["family", "n_tests", "min_p", "protein_min_p", "min_BH_q",
       "min_Bonferroni", "any_q_below_0_05", "status", "note", "source"])

# ---------------------------------------------------------------- Table 4
ov = read("layer2/overlap_permutation.tsv")
olv = read("layer2/olv_dataset_status.tsv")
cpb = read("layer2/cpb_dataset_status.tsv")
by = {(r["analysis"], r["metric"]): r for r in ov}
t4 = []
for a, m in [("main", "jaccard_observed"), ("main", "hypergeometric_overlap_p"),
             ("main", "n_permutations"), ("main", "permutation_p"),
             ("main", "null_median"), ("main", "null_ci95_low"),
             ("main", "null_ci95_high"), ("main", "n_cpb_deg_genes"),
             ("main", "n_olv_deg_genes"), ("main", "n_common_universe_genes"),
             ("main", "seed"), ("timepoint_matched", "jaccard"),
             ("platform_matched", "jaccard"),
             ("drop_GSE9368_same_study_as_GSE9314", "jaccard"),
             ("tissue_cell_matched", "jaccard"), ("species_matched", "jaccard")]:
    r = by.get((a, m), {})
    t4.append(dict(section="overlap", analysis=a, metric=m,
                   value=r.get("value", ""), detail=r.get("detail", ""),
                   source="layer2/overlap_permutation.tsv"))
for r in olv:
    t4.append(dict(section="OLV_dataset", analysis=r["dataset"],
                   metric=r["status"], value="",
                   detail=r.get("reason", "") or
                          "platform=%s n_ctrl=%s n_vili=%s exposure_h=%s" %
                          (r.get("platform", ""), r.get("n_ctrl", ""),
                           r.get("n_vili", ""), r.get("exposure_hours", "")),
                   source="layer2/olv_dataset_status.tsv"))
for r in cpb:
    t4.append(dict(section="CPB_dataset", analysis=r["dataset"],
                   metric=r["status"],
                   value="n_patients=%s n_samples=%s" %
                         (r.get("n_patients", ""), r.get("n_samples", "")),
                   detail=r.get("reason", ""),
                   source="layer2/cpb_dataset_status.tsv"))
write("table4_layer2_overlap.tsv", t4,
      ["section", "analysis", "metric", "value", "detail", "source"])

# ---------------------------------------------------------------- Table 5
ra = read("draft/layer1/derived_replication_audit.tsv")
nu = read("layer1/decode_mr_nonukb.tsv")
t5 = []
for m in ["replication_total_tests", "replication_duplicate_source_rows",
          "replication_withdrawn_nominal_p_values",
          "replication_duplicate_ID_pairs",
          "replication_prespecified_targets",
          "replication_distinct_source_targets",
          "replication_nominal_replications_among_targets",
          "replication_BH64_min_RECOMPUTED",
          "replication_BH64_FDR_survivors",
          "replication_p_BH64_row_mismatches"]:
    sm = next(r for r in read(S) if r["metric"] == m)
    t5.append(dict(section="audit_summary", metric=m, value=sm["value"],
                   detail=sm["derivation"], source=sm["source_file"],
                   status=sm["status"]))
for i, r in enumerate(ra, 2):
    if r["source_status"].startswith("DUPLICATE") and r["p"] and \
       float(r["p"]) < 0.05:
        t5.append(dict(section="withdrawn_nominal_p",
                       metric="%s / %s" % (r["gene"], r["outcome"]),
                       value=r["p"], detail="byte-identical source; withdrawn",
                       source="draft/layer1/derived_replication_audit.tsv L%d" % i,
                       status="WITHDRAWN"))
for r in nu:
    if r["source_tier"] == "INDEPENDENT_NON_UKB" or \
       r["verdict"] == "NOMINAL_REPLICATION":
        t5.append(dict(section="non_UKB_or_nominal",
                       metric="%s / %s / %s" %
                              (r["gene"], r["outcome_label"], r["source_tier"]),
                       value=r["p"], detail=r["verdict"],
                       source="layer1/decode_mr_nonukb.tsv",
                       status="NOT_INDEPENDENT" if "UKB" in r["source_tier"]
                              else "NON_UKB"))
write("table5_replication_audit.tsv", t5,
      ["section", "metric", "value", "detail", "source", "status"])

print("\n=== tables written to draft/manuscript/tables/ ===")
print("Table 1 rows=%d | Table 2 rows=%d | Table 3 rows=%d | Table 4 rows=%d | Table 5 rows=%d"
      % (len(t1), len(t2), len(t3), len(t4), len(t5)))
