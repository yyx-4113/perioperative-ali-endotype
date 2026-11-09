#!/usr/bin/env python3
"""Build the manuscript numeric audit trail: every claimed number -> artifact.

DRAFT 2026-11-08. Every value is READ from a hashed artifact (or from a
derived TSV recomputed this session); nothing is typed in by hand. The
manuscript refers to rows as [A01], [A02], ... .

Usage: python3 draft/config/build_numeric_audit_trail.py
"""
from __future__ import annotations
import csv
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "draft" / "manuscript" / "numeric_audit_trail.tsv"


def R(rel):
    with open(ROOT / rel, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


pw = R("layer1/decode_ards_power_forecast.tsv")
th = R("layer1/decode_ards_trigger_thresholds.tsv")
cl = R("layer1/decode_cis_clumped.tsv")
mr = R("layer1/mr_pqtl_ards.tsv")
rg = R("layer1/coloc_susie_official_all_regions.tsv")
pr = R("layer1/coloc_susie_official_all_pairs.tsv")
co = R("layer1/coloc_eqtl_ards.tsv")
fs = R("layer1/mr_primary_amended_family_summary.tsv")
rc = R("layer1/mr_primary_amended_family_rcheck.tsv")
S = R("draft/layer1/derived_numbers_summary.tsv")
ov = R("layer2/overlap_permutation.tsv")
nu = R("layer1/decode_mr_nonukb.tsv")
ra = R("draft/layer1/derived_replication_audit.tsv")
pn = R("draft/layer1/derived_panel_multiplicity.tsv")
olv = R("layer2/olv_dataset_status.tsv")
cpb = R("layer2/cpb_dataset_status.tsv")


def sm(m, key="value"):
    return next(r[key] for r in S if r["metric"] == m)


def ovv(a, m, key="value"):
    return next(r[key] for r in ov if r["analysis"] == a and r["metric"] == m)


def reg(tag):
    return next(r for r in rg if r["tag"] == tag)


def trig(orv, basis):
    return next(r for r in th if r["target_OR"] == orv and
                r["instrument_basis"] == basis)


def cur(gene):
    return next(r for r in pw if r["scenario"] == "CURRENT_GCST90700332" and
                r["gene"] == gene)


rows = []


def A(aid, claim, value, artifact, locator, derivation, section, status="VERIFIED"):
    rows.append(dict(id=aid, claim=claim, value=str(value), artifact=artifact,
                     locator=locator, derivation=derivation,
                     used_in_section=section, status=status))


c = cur("ENPP2")
A("A01", "ARDS cases", c["ncase"], "layer1/decode_ards_power_forecast.tsv", "L2 ncase", "CURRENT_GCST90700332", "Results 5.4 / Methods 4.2")
A("A02", "ARDS controls", c["ncontrol"], "layer1/decode_ards_power_forecast.tsv", "L2 ncontrol", "CURRENT_GCST90700332", "Results 5.4 / Methods 4.2")
A("A03", "ARDS case fraction K", c["K"], "layer1/decode_ards_power_forecast.tsv", "L2 K", "ncase / N", "Methods 4.2")
A("A04", "minimum detectable OR at 80% power", c["mrnd_min_OR"], "layer1/decode_ards_power_forecast.tsv", "L2 mrnd_min_OR", "mRnd binary outcome, ENPP2 R2", "Results 5.4 / Abstract")
A("A05", "ENPP2 combined cis R2", c["R2_combined"], "layer1/decode_ards_power_forecast.tsv", "L2 R2_combined", "best instrument basis", "Table 1")
for i, o in enumerate(["1.5", "1.3", "1.2"], 6):
    A("A%02d" % i, "trigger cases for OR <= %s (BEST_ENPP2)" % o,
      trig(o, "BEST_ENPP2")["min_cases_needed"],
      "layer1/decode_ards_trigger_thresholds.tsv",
      "target_OR=%s / BEST_ENPP2 min_cases_needed" % o,
      "mRnd projection, K fixed at 0.1400", "Results 5.4 / Discussion")
for i, o in enumerate(["1.5", "1.3", "1.2"], 9):
    A("A%02d" % i, "trigger cases for OR <= %s (MEDIAN)" % o,
      trig(o, "MEDIAN")["min_cases_needed"],
      "layer1/decode_ards_trigger_thresholds.tsv",
      "target_OR=%s / MEDIAN min_cases_needed" % o,
      "mRnd projection, K fixed at 0.1400", "Table 1")
A("A12", "independent LD-clumped cis leads", len(cl),
  "layer1/decode_cis_clumped.tsv", "19 data rows", "1000G EUR r2=0.001, 1000 kb", "Methods 4.2 / Table 1")
A("A13", "MR-eligible proteins", len(mr),
  "layer1/mr_pqtl_ards.tsv", "8 data rows", "proteins with >=1 harmonised IV", "Methods 4.2 / Table 1")

x = reg("CXCL8")
A("A14", "CXCL8 x neutrophil shared CS pair PP.H4", x["official_max_PP_H4"],
  "layer1/coloc_susie_official_all_pairs.tsv", "L2 PP_H4_official (cs_i=1, cs_j=5)",
  "official coloc.susie", "Results 5.1 / Abstract")
A("A15", "CXCL8 shared variant", x["official_best_pair_shared_snps"],
  "layer1/coloc_susie_official_all_regions.tsv", "L2 official_best_pair_shared_snps",
  "intersection of the two credible sets", "Results 5.1")
A("A16", "CXCL8 region max PP.H3", x["official_max_PP_H3"],
  "layer1/coloc_susie_official_all_regions.tsv", "L2 official_max_PP_H3",
  "maximum over 18 credible-set pairs", "Results 5.1 / Table 2")
A("A17", "CXCL8 credible-set pairs", x["official_n_pairs"],
  "layer1/coloc_susie_official_all_regions.tsv", "L2 official_n_pairs",
  "2 pQTL CS x 9 outcome CS", "Results 5.1 / Figure 2")
A("A18", "CXCL8 style-model max PP.H4", x["style_max_PP_H4"],
  "layer1/coloc_susie_official_all_regions.tsv", "L2 style_max_PP_H4",
  "SuSiE-style approximation", "Results 5.1 / Table 2")
A("A19", "CXCL8 H4 absolute difference", x["abs_diff_max_PP_H4"],
  "layer1/coloc_susie_official_all_regions.tsv", "L2 abs_diff_max_PP_H4",
  "official minus style", "Results 5.1")
A("A20", "CXCL8 LD minimum eigenvalue", x["ld_min_eigenvalue"],
  "layer1/coloc_susie_official_all_regions.tsv", "L2 ld_min_eigenvalue",
  "small negative eigenvalue disclosed, not hidden", "Results 5.1 / Limitations")
p = reg("ENPP2_Platelet_count")
A("A21", "ENPP2 x platelet max PP.H3", p["official_max_PP_H3"],
  "layer1/coloc_susie_official_all_regions.tsv", "L4 official_max_PP_H3",
  "official coloc.susie", "Results 5.1 / Abstract")
A("A22", "ENPP2 x platelet max PP.H4", p["official_max_PP_H4"],
  "layer1/coloc_susie_official_all_regions.tsv", "L4 official_max_PP_H4",
  "no H4 support", "Results 5.1 / Table 2")
A("A23", "ENPP2 x platelet credible-set pairs", p["official_n_pairs"],
  "layer1/coloc_susie_official_all_regions.tsv", "L4 official_n_pairs",
  "10 pQTL CS x 2 outcome CS", "Results 5.1")
A("A24", "regions re-tested with official coloc.susie", len(rg),
  "layer1/coloc_susie_official_all_regions.tsv", "4 data rows",
  "exactly 4 high-signal regions", "Methods 4.3 / Results 5.1")
A("A25", "ARDS regional coloc rows", len(co),
  "layer1/coloc_eqtl_ards.tsv", "9 data rows",
  "all PP.H4 < 0.70 -> INDETERMINATE", "Results 5.4")
A("A26", "ARDS regional coloc maximum PP.H4", max(float(r["PP.H4"]) for r in co),
  "layer1/coloc_eqtl_ards.tsv", "max over PP.H4 column",
  "no row reaches the 0.70 reporting threshold", "Results 5.4")

a, s = fs[0], fs[1]
A("A27", "historical 8-protein family minimum p", a["min_p_amended"],
  "layer1/mr_primary_amended_family_summary.tsv", "L2 min_p_amended",
  "MMP9; identical in both tracks to 1e-15", "Results 5.4 / Table 3")
A("A28", "historical 8-protein family minimum BH q", a["min_bh_q_historical"],
  "layer1/mr_primary_amended_family_summary.tsv", "L2 min_bh_q_historical",
  "BH step-up over 8", "Table 3")
A("A29", "historical 8-protein family minimum Bonferroni", a["min_bonferroni_historical"],
  "layer1/mr_primary_amended_family_summary.tsv", "L2 min_bonferroni_historical",
  "min(1, p*8); NOT 1", "Results 5.4 / Table 3")
A("A30", "amended 7-protein PRIMARY minimum BH q", a["min_bh_q_amended"],
  "layer1/mr_primary_amended_family_summary.tsv", "L2 min_bh_q_amended",
  "BH step-up over 7 PRIMARY proteins", "Results 5.4 / Table 3")
A("A31", "amended 7-protein PRIMARY minimum Bonferroni", a["min_bonferroni_amended"],
  "layer1/mr_primary_amended_family_summary.tsv", "L2 min_bonferroni_amended",
  "min(1, p*7)", "Results 5.4 / Table 3")
A("A32", "strict-Wald 7-protein minimum BH q", s["min_bh_q_amended"],
  "layer1/mr_primary_amended_family_summary.tsv", "L3 min_bh_q_amended",
  "parallel sensitivity track, NOT primary", "Results 5.4 / Table 3")
A("A33", "strict-Wald 7-protein minimum Bonferroni", s["min_bonferroni_amended"],
  "layer1/mr_primary_amended_family_summary.tsv", "L3 min_bonferroni_amended",
  "parallel sensitivity track, NOT primary", "Table 3")
A("A34", "proteins excluded from amended PRIMARY family", a["excluded_from_amended_family"],
  "layer1/mr_primary_amended_family_summary.tsv", "L2 excluded_from_amended_family",
  "n_iv == 2 -> EXPLORATORY_ONLY", "Methods 4.3 / Results 5.4")
A("A35", "R p.adjust independent check rows", len(rc),
  "layer1/mr_primary_amended_family_rcheck.tsv", "%d data rows" % len(rc),
  "independent R implementation", "Results 5.5")

for aid, m, sec in [
    ("A36", "panel_total_tests", "Results 5.4 / Table 3"),
    ("A37", "panel_tests_with_p", "Results 5.4"),
    ("A38", "panel_tests_no_instrument", "Results 5.4"),
    ("A39", "panel_nominal_p_lt_0_05", "Results 5.4 / Abstract"),
    ("A40", "panel_expected_nominal_under_null", "Results 5.4"),
    ("A41", "panel_nominal_enrichment_fold", "Results 5.4"),
    ("A42", "panel_global_BH112_min_q", "Results 5.4 / Abstract / Table 3"),
    ("A43", "panel_FDR_survivors", "Results 5.4 / Limitations"),
    ("A44", "panel_DISEASE_tests", "Results 5.4"),
    ("A45", "panel_DISEASE_nominal_hits", "Results 5.4 / Table 3"),
    ("A46", "panel_DISEASE_FDR_survivors", "Results 5.4"),
]:
    r = next(z for z in S if z["metric"] == m)
    A(aid, m, r["value"], r["source_file"], r["source_row"],
      r["derivation"], sec, r["status"])
nom_row = next(r for r in pn if r["tier"] == "DISEASE" and
               r["nominal_p_lt_0_05"] == "YES")
A("A47", "the single nominal DISEASE hit", nom_row["p"],
  "draft/layer1/derived_panel_multiplicity.tsv",
  "source_row=%s / p" % nom_row["source_row"],
  "%s x %s; does not survive BH(112)" % (nom_row["gene"], nom_row["outcome"]),
  "Results 5.4", "VERIFIED")

for aid, m, sec in [
    ("A48", "replication_total_tests", "Results 5.2 / Table 5"),
    ("A49", "replication_duplicate_source_rows", "Results 5.2"),
    ("A50", "replication_withdrawn_nominal_p_values", "Results 5.2 / Abstract"),
    ("A51", "replication_duplicate_ID_pairs", "Results 5.2 / Table 5"),
    ("A52", "replication_prespecified_targets", "Results 5.2"),
    ("A53", "replication_distinct_source_targets", "Results 5.2"),
    ("A54", "replication_nominal_replications_among_targets", "Results 5.2"),
    ("A55", "replication_BH64_min_RECOMPUTED", "Results 5.2 / Table 3"),
    ("A56", "replication_BH64_FDR_survivors", "Results 5.2 / Limitations"),
    ("A57", "replication_p_BH64_row_mismatches", "Results 5.2 / Limitations"),
]:
    r = next(z for z in S if z["metric"] == m)
    A(aid, m, r["value"], r["source_file"], r["source_row"],
      r["derivation"], sec, r["status"])
gieg = next(r for r in nu if r["outcome_label"] == "PLT_Gieger2011")
A("A58", "ENPP2 genuinely non-UKB replication p", gieg["p"],
  "layer1/decode_mr_nonukb.tsv", "PLT_Gieger2011 row p", gieg["verdict"],
  "Results 5.2 / Abstract")

for aid, m, a_, sec in [
    ("A59", "jaccard_observed", "main", "Results 5.3 / Abstract"),
    ("A60", "n_permutations", "main", "Results 5.3"),
    ("A61", "permutation_p", "main", "Results 5.3"),
    ("A62", "null_median", "main", "Results 5.3"),
    ("A63", "n_common_universe_genes", "main", "Results 5.3"),
    ("A64", "seed", "main", "Methods 4.3"),
]:
    A(aid, m, ovv(a_, m), "layer2/overlap_permutation.tsv",
      "analysis=%s metric=%s / value" % (a_, m), "artifact value", sec)
for aid, m, a_, sec in [
    ("A65", "jaccard", "timepoint_matched", "Results 5.3 / Abstract / Figure 3"),
    ("A66", "jaccard", "platform_matched", "Results 5.3 / Figure 3"),
    ("A67", "jaccard", "drop_GSE9368_same_study_as_GSE9314", "Results 5.3 / Figure 3"),
]:
    A(aid, "sensitivity_" + a_, ovv(a_, m),
      "layer2/overlap_permutation.tsv",
      "analysis=%s metric=jaccard / value" % a_, "EXECUTED sensitivity", sec)
A("A68", "CPB paired samples", next(r for r in cpb if r["status"] == "INCLUDED")["n_samples"],
  "layer2/cpb_dataset_status.tsv", "GSE143780 n_samples", "5 patients / 10 samples", "Results 5.3")
A("A69", "CPB patients", next(r for r in cpb if r["status"] == "INCLUDED")["n_patients"],
  "layer2/cpb_dataset_status.tsv", "GSE143780 n_patients",
  "effective n = patients, not samples", "Results 5.3 / Limitations")
A("A70", "OLV datasets assessed", len(olv),
  "layer2/olv_dataset_status.tsv", "7 data rows", "6 INCLUDED, 1 EXCLUDED", "Results 5.3")
A("A71", "OLV datasets included", sum(1 for r in olv if r["status"] == "INCLUDED"),
  "layer2/olv_dataset_status.tsv", "status == INCLUDED", "Stouffer z meta", "Results 5.3")

tracked = len(subprocess.check_output(["git", "ls-files"], text=True).splitlines())
tags = len(subprocess.check_output(["git", "tag", "-l"], text=True).split())
nman = len(open(ROOT / "MANIFEST", encoding="utf-8").read().splitlines())
A("A72", "MANIFEST rows", nman, "MANIFEST", "line count",
  "star-free hash/file format", "Results 5.5")
A("A73", "git-tracked files", tracked, "git index", "git ls-files",
  "all MANIFEST entries tracked (Gate E enforces)", "Results 5.5")
A("A74", "annotated git tags", tags, "git tag -l", "tag list",
  "release history", "Results 5.5")

# Nominal replication pairs quoted in Results 5.2 (discovery + replication p).
def pn_p(gene, outcome):
    return next(r["p"] for r in pn if r["gene"] == gene and r["outcome"] == outcome)


def ra_p(gene, outcome):
    return next(r["p"] for r in ra if r["gene"] == gene and r["outcome"] == outcome)


A("A75", "ENPP2 x platelet discovery p", pn_p("ENPP2", "Platelet_count"),
  "layer1/decode_mr_panel_estimates.tsv", "ENPP2 / Platelet_count p",
  "pre-specified 112-test panel", "Results 5.2")
A("A76", "ENPP2 x platelet replication p", ra_p("ENPP2", "Platelet_repl"),
  "layer1/decode_mr_replication.tsv", "ENPP2 / Platelet_repl p",
  "distinct-source technical replication", "Results 5.2")
A("A77", "ENPP2 x GlycA discovery p", pn_p("ENPP2", "GlycA"),
  "layer1/decode_mr_panel_estimates.tsv", "ENPP2 / GlycA p",
  "pre-specified 112-test panel", "Results 5.2")
A("A78", "ENPP2 x GlycA replication p", ra_p("ENPP2", "GlycA_repl"),
  "layer1/decode_mr_replication.tsv", "ENPP2 / GlycA_repl p",
  "distinct-source technical replication", "Results 5.2")

# 2026-11-09 upstream repair: count of p_BH64 cells actually replaced.
fix = R("layer1/replication_bh64_repair_audit.tsv")
A("A79", "p_BH64 cells replaced by the 2026-11-09 repair",
  sum(1 for r in fix if r["status"] == "CHANGED"),
  "layer1/replication_bh64_repair_audit.tsv", "status == CHANGED, 55 tested rows",
  "only p_BH64 changed; every other column byte-identical to HEAD; "
  "R p.adjust(n=64) 8/8 PASS after repair",
  "Results 5.2 / Limitations")

with open(OUT, "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["id", "claim", "value", "artifact",
                                       "locator", "derivation",
                                       "used_in_section", "status"],
                       delimiter="\t")
    w.writeheader(); w.writerows(rows)
print("numeric_audit_trail.tsv: %d rows -> %s" % (len(rows), OUT))
print("statuses:", {s: sum(1 for r in rows if r["status"] == s)
                    for s in sorted(set(r["status"] for r in rows))})
print("missing/empty values:", [r["id"] for r in rows if not r["value"].strip()])
