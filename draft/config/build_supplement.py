#!/usr/bin/env python3
"""Build the A-route supplementary material from hashed authoritative artifacts.

Design rules (project discipline, 2026-11-09):

* Supplementary tables are BYTE-FOR-BYTE copies of the hashed layer1/layer2
  TSVs. No number is retyped, rounded or reformatted.
* The only table assembled from prose (S5, the five implementation deviations)
  is parsed mechanically from W0_PROBE_RESULTS_2026-11-06.md section 14.1 and
  asserted to contain exactly five rows; the source file hash is recorded.
* Nothing in the supplement hard-codes a MANIFEST row count, a release tag or a
  repository URL/DOI. Those are release-time facts and live in MANIFEST / the
  tag / Gate E, not in a manuscript artefact.
* Re-running this script must be byte-idempotent.

Usage: python3 draft/config/build_supplement.py
"""
import csv
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUP = ROOT / "draft" / "manuscript" / "supplement"
SUP.mkdir(parents=True, exist_ok=True)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tsv_shape(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    return len(rows) - 1, len(rows[0])


# (supplementary table, authoritative source, one-line description)
TABLES = [
    ("tableS1_panel_112.tsv", "layer1/decode_mr_panel_estimates.tsv",
     "All 112 Mendelian-randomisation panel tests, all source columns, "
     "including the four within-tier and global multiplicity columns."),
    ("tableS2_replication_64.tsv", "layer1/decode_mr_replication.tsv",
     "All 64 replication-panel rows, with the 2026-11-09 repaired p_BH64 "
     "column and the source-duplication audit columns."),
    ("tableS3_ards_coloc_9.tsv", "layer1/decode_coloc.tsv",
     "All nine single-causal-model coloc.abf rows for the ARDS endpoint."),
    ("tableS4_susie_ld_diagnostics.tsv", "layer1/official_susie_ld_diagnostics.tsv",
     "LD-matrix diagnostics for the four regions used in the official "
     "coloc.susie verification (symmetry, eigenvalues, positive semidefiniteness)."),
    ("tableS6_official_vs_style.tsv", "layer1/coloc_susie_official_vs_style.tsv",
     "Official coloc/susieR versions and the implementation-comparison checks."),
    ("tableS7_nonukb_replication.tsv", "layer1/decode_mr_nonukb.tsv",
     "All attempts at genuinely non-UK-Biobank replication, including the "
     "ENPP2 NOT_replicated result and its source audit columns."),
    ("tableS8_layer2_overlap.tsv", "layer2/overlap_permutation.tsv",
     "All Layer 2 overlap, permutation and sensitivity metrics, including the "
     "two NOT_EXECUTABLE rows."),
]

index_rows = []
for out_name, src_rel, desc in TABLES:
    src = ROOT / src_rel
    assert src.exists(), "missing authoritative source: %s" % src_rel
    (SUP / out_name).write_bytes(src.read_bytes())
    n_rows, n_cols = tsv_shape(src)
    index_rows.append(dict(
        supplement_table=out_name, source_artifact=src_rel,
        source_rows=str(n_rows), source_columns=str(n_cols),
        source_sha256=sha(src), derivation="BYTE_COPY",
        description=desc))

# --- S5: parse the five disclosed implementation deviations from prose ------
probe = ROOT / "W0_PROBE_RESULTS_2026-11-06.md"
probe_text = probe.read_text(encoding="utf-8")
start = probe_text.index("**⚠️ 与官方实现的 5 项显式偏离")
block = probe_text[start:probe_text.index("→ 结论一律表述为", start)]
raw = [l.strip() for l in block.splitlines() if l.strip().startswith("|")]
cells = [[c.strip() for c in l.strip("|").split("|")] for l in raw]
# first two lines are header + separator
assert len(cells) == 7, "expected header + separator + 5 deviation rows, got %d" % len(cells)
deviations = cells[2:]
assert all(len(r) == 3 for r in deviations), "unexpected deviation table width"
with open(SUP / "tableS5_coloc_style_deviations.tsv", "w",
          encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["item", "official_susieR_coloc_susie", "this_implementation"])
    for r in deviations:
        w.writerow(r)
index_rows.append(dict(
    supplement_table="tableS5_coloc_style_deviations.tsv",
    source_artifact="W0_PROBE_RESULTS_2026-11-06.md",
    source_rows="5", source_columns="3", source_sha256=sha(probe),
    derivation="PARSED_FROM_SECTION_14_1_TABLE",
    description="The five explicitly disclosed deviations of the SuSiE-style "
                "implementation from the official coloc.susie; parsed from the "
                "audit document, asserted to be exactly five rows."))

# --- Methods S1: both post-hoc amendment texts, verbatim --------------------
AMENDMENTS = [
    ("PROTOCOL_AMENDMENT_2026-11-07.md", "Post-hoc estimator amendment #1"),
    ("PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md", "Post-hoc primary-question re-registration #2"),
]
amend_parts = [
    "# Supplementary Methods S1 — post-hoc amendments (verbatim)\n\n",
    "Both amendments were registered **after** the analyses were complete. "
    "They are reproduced here verbatim from the release-frozen files; each "
    "source hash is recorded in `supplement_index.tsv` so that a reader can "
    "verify the copy against the tagged repository file. The 2026-11-08 file "
    "keeps `_DRAFT` in its filename for historical reasons; its status is "
    "CONFIRMED and it is in force (see `PROTOCOL.md` section 1, v1.2).\n\n",
]
for fname, label in AMENDMENTS:
    src = ROOT / fname
    assert src.exists(), "missing amendment: %s" % fname
    amend_parts.append("\n---\n\n## %s — `%s`\n\n" % (label, fname))
    amend_parts.append(src.read_text(encoding="utf-8"))
    index_rows.append(dict(
        supplement_table="methodsS1_amendments.md", source_artifact=fname,
        source_rows="", source_columns="", source_sha256=sha(src),
        derivation="VERBATIM_CONCATENATION",
        description="%s, reproduced in full in Supplementary Methods S1." % label))
(SUP / "methodsS1_amendments.md").write_text(
    "".join(amend_parts), encoding="utf-8", newline="")

# --- S9: release-verification protocol (no hard-coded release facts) --------
verify_rows = [
    ("manifest_format", "MANIFEST is a two-column 'SHA256  path' list; "
     "every path is git-tracked at the release tag.", "MANIFEST"),
    ("recompute_all_hashes", "sha256sum -c MANIFEST", "MANIFEST"),
    ("independent_gate", "Rscript gates/gate_e_repro.R", "gates/gate_e_report.tsv"),
    ("row_count_and_tag", "wc -l < MANIFEST ; git describe --tags --exact-match",
     "MANIFEST + annotated tag"),
    ("no_fixed_counts_in_manuscript",
     "Counts in the manuscript are derived by "
     "draft/config/build_numeric_audit_trail.py from the live repository.",
     "draft/manuscript/numeric_audit_trail.tsv"),
]
with open(SUP / "tableS9_release_verification.tsv", "w",
          encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["item", "command_or_rule", "authoritative_source"])
    w.writerows(verify_rows)
# S9 is a verification PROTOCOL, not a copy of any artifact. Deliberately do
# NOT record a source hash here: make_manifest.sh changes whenever CORE is
# extended, and coupling the supplement to it would make sealing the release
# invalidate the supplement (a self-reference loop caught on 2026-11-09).
index_rows.append(dict(
    supplement_table="tableS9_release_verification.tsv",
    source_artifact="(protocol; no source artifact)",
    source_rows="", source_columns="",
    source_sha256="",
    derivation="STATIC_PROTOCOL_NO_RELEASE_NUMBERS",
    description="How to verify the release. Deliberately contains no MANIFEST "
                "row count, hash, tag, repository URL or source-file hash, so "
                "that sealing the supplement cannot invalidate itself."))

# --- index + numeric provenance --------------------------------------------
index_rows.sort(key=lambda r: (r["supplement_table"], r["source_artifact"]))
fields = ["supplement_table", "source_artifact", "source_rows",
          "source_columns", "source_sha256", "derivation", "description"]
with open(SUP / "supplement_index.tsv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(index_rows)

# Every numeric claim in the supplementary main document is one of these:
# a row count, a column count, or a count of deviations/tables. All are derived.
claims = []
for i, r in enumerate(index_rows, 1):
    if r["source_rows"]:
        claims.append(("S%02d" % i, r["source_rows"], r["supplement_table"],
                       "source_rows from %s" % r["source_artifact"], "DERIVED"))
    if r["source_columns"]:
        claims.append(("S%02d" % (i + 100), r["source_columns"], r["supplement_table"],
                       "source_columns from %s" % r["source_artifact"], "DERIVED"))
claims.append(("S900", str(len(AMENDMENTS)), "methodsS1_amendments.md",
               "len(AMENDMENTS) in build_supplement.py", "DERIVED"))
claims.append(("S901", str(len([r for r in index_rows
                               if r["supplement_table"].startswith("tableS")])),
               "supplementary_material.md",
               "count of tableS* entries in supplement_index.tsv", "DERIVED"))
# --- Prose numbers: derive every literal from an authoritative artifact -----
# The supplementary narrative must not contain an untyped, untraceable number.
def read_tsv(rel):
    return list(csv.DictReader(open(ROOT / rel, encoding="utf-8-sig",
                                   newline=""), delimiter="\t"))


panel = read_tsv("draft/layer1/derived_panel_multiplicity.tsv")
disease = [r for r in panel if r["tier"] == "DISEASE"]
n_disease = len(disease)
n_nominal_disease = sum(r["nominal_p_lt_0_05"] == "YES" for r in disease)
n_fdr_disease = sum(r["global_FDR_survival"] == "YES" for r in disease)

repl = read_tsv("draft/layer1/derived_replication_audit.tsv")
dup_rows = [r for r in repl
            if r["source_status"] == "DUPLICATE_SOURCE_NOT_A_REPLICATION"]
n_duplicate_rows = len(dup_rows)
# The project documents report the WITHDRAWN NOMINAL p-values, not the number
# of duplicate-source rows. Keep the two denominators separate.
n_withdrawn = sum(float(r["p"]) < 0.05 for r in dup_rows)
coloc_rows = read_tsv("layer1/decode_coloc.tsv")
n_coloc_rows = len(coloc_rows)
coloc_h4_min = min(float(r["PP_H4"]) for r in coloc_rows)
coloc_h4_max = max(float(r["PP_H4"]) for r in coloc_rows)
n_deviations = len(deviations)

pair = read_tsv("layer1/coloc_susie_official_pairdiff.tsv")
cxcl8_diff = "%.5f" % round(max(float(r["diff_H4"]) for r in pair), 5)

nonukb = read_tsv("layer1/decode_mr_nonukb.tsv")
main_hit = [r for r in nonukb if r["gene"] == "ENPP2"
            and r["outcome_label"] == "PLT_Gieger2011"]
assert len(main_hit) == 1, "primary non-UKB replication row is not unique"
nonukb_p = main_hit[0]["p"]
nonukb_verdict = main_hit[0]["verdict"]
n_nonukb_rows = len(nonukb)
nominal_rows = [r for r in nonukb if r["verdict"] == "NOMINAL_REPLICATION"]
n_nonukb_nominal = len(nominal_rows)
nom_gene_counts = {}
for r in nominal_rows:
    nom_gene_counts[r["gene"]] = nom_gene_counts.get(r["gene"], 0) + 1
nom_breakdown = ", ".join("%d %s" % (v, k)
                          for k, v in sorted(nom_gene_counts.items()))

perm = read_tsv("layer2/overlap_permutation.tsv")
n_perm = next(int(r["value"]) for r in perm if r["metric"] == "n_permutations")

style = {r["check"]: r["value"] for r in
         read_tsv("layer1/coloc_susie_official_vs_style.tsv")}
coloc_ver = style.get("official_coloc_version", "UNVERIFIED")
susie_ver = style.get("official_susieR_version", "UNVERIFIED")

rep_rows = read_tsv("layer1/decode_mr_replication.tsv")
n_bh64_survivors = sum(
    1 for r in rep_rows
    if r.get("p_BH64") and float(r["p_BH64"]) < 0.05)

# Prose literals are derived above, then injected into the text below; each
# audit row makes one literal traceable to a specific artifact column/rule.
claims += [
    ("S902", str(n_disease), "S1",
     "derived_panel_multiplicity.tsv: tier == DISEASE", "DERIVED"),
    ("S903", str(n_nominal_disease), "S1",
     "derived_panel_multiplicity.tsv: nominal_p_lt_0_05 == YES within DISEASE", "DERIVED"),
    ("S904", str(n_fdr_disease), "S1",
     "derived_panel_multiplicity.tsv: global_FDR_survival == YES within DISEASE", "DERIVED"),
    ("S905", str(n_withdrawn), "S2",
     "derived_replication_audit.tsv: duplicate-source rows with nominal p < 0.05 "
     "(the withdrawn spurious replications)", "DERIVED"),
    ("S917", str(n_duplicate_rows), "S2",
     "derived_replication_audit.tsv: source_status == DUPLICATE_SOURCE_NOT_A_REPLICATION", "DERIVED"),
    ("S918", "%.6g" % coloc_h4_min, "S3",
     "decode_coloc.tsv: min(PP_H4)", "DERIVED"),
    ("S919", "%.6g" % coloc_h4_max, "S3",
     "decode_coloc.tsv: max(PP_H4)", "DERIVED"),
    ("S920", nom_breakdown, "S7",
     "decode_mr_nonukb.tsv: NOMINAL_REPLICATION rows grouped by gene", "DERIVED"),
    ("S921", str(len(verify_rows)), "S9",
     "len(verify_rows) in build_supplement.py (a protocol, not an artifact)", "DERIVED"),
    ("S906", str(n_coloc_rows), "S3", "decode_coloc.tsv: data rows", "DERIVED"),
    ("S907", str(n_deviations), "S5",
     "W0_PROBE_RESULTS section 14.1 parsed deviation rows", "DERIVED"),
    ("S908", cxcl8_diff, "S5",
     "coloc_susie_official_pairdiff.tsv: max(diff_H4), rounded to 5 dp", "DERIVED"),
    ("S909", nonukb_p, "S7",
     "decode_mr_nonukb.tsv: ENPP2 x PLT_Gieger2011, column p", "DERIVED"),
    ("S910", nonukb_verdict, "S7",
     "decode_mr_nonukb.tsv: ENPP2 x PLT_Gieger2011, column verdict", "DERIVED"),
    ("S911", str(n_nonukb_rows), "S7", "decode_mr_nonukb.tsv: data rows", "DERIVED"),
    ("S912", str(n_nonukb_nominal), "S7",
     "decode_mr_nonukb.tsv: verdict == NOMINAL_REPLICATION", "DERIVED"),
    ("S913", "{:,}".format(n_perm), "S8",
     "overlap_permutation.tsv: metric == n_permutations", "DERIVED"),
    ("S914", str(n_bh64_survivors), "S2",
     "decode_mr_replication.tsv: count of p_BH64 < 0.05", "DERIVED"),
    ("S915", coloc_ver, "S5",
     "coloc_susie_official_vs_style.tsv: official_coloc_version", "DERIVED"),
    ("S916", susie_ver, "S5",
     "coloc_susie_official_vs_style.tsv: official_susieR_version", "DERIVED"),
]
with open(SUP / "supplementary_numeric_audit.tsv", "w",
          encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["claim_id", "value", "where_used", "source_of_value", "status"])
    w.writerows(claims)

# --- main supplementary document -------------------------------------------
by_name = {r["supplement_table"]: r for r in index_rows}
n_tables = len([r for r in index_rows if r["supplement_table"].startswith("tableS")])
lines = [
    "# Supplementary Material\n\n",
    "**Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in "
    "Perioperative Acute Lung Injury: A Hypothesis-Generating Multi-Layer "
    "Analysis** — Yongxin Yang, B.M. (single author).\n\n",
    "> **Status (2026-11-09).** Companion to the A-route manuscript v1.0. "
    "Every table below is either a byte-for-byte copy of a release-hashed "
    "artifact or a mechanical parse of a release-hashed audit document; "
    "`supplement_index.tsv` records the source path, shape and SHA-256 of "
    "each. No repository URL, version tag, Zenodo DOI, journal metric or "
    "journal-specific format is asserted here. Those fields remain open in "
    "`submission_checklist.md`.\n\n",
    "## Contents\n\n",
    "| Item | File | Rows | Source |\n|---|---|---|---|\n",
]
for r in sorted([r for r in index_rows if r["supplement_table"].startswith("tableS")],
                key=lambda x: x["supplement_table"]):
    lines.append("| %s | `%s` | %s | `%s` |\n" % (
        r["supplement_table"].split("_")[0].replace("table", "Table "),
        r["supplement_table"], r["source_rows"] or "n/a",
        r["source_artifact"] if not r["source_artifact"].startswith("(")
        else "n/a (verification protocol)"))
lines += [
    "| Methods S1 | `methodsS1_amendments.md` | %d amendment texts | "
    "`PROTOCOL_AMENDMENT_2026-11-07.md`, `PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md` |\n\n" %
    len(AMENDMENTS),
    "**%d supplementary tables** are supplied; each row count above is read "
    "from `supplement_index.tsv`, not typed by hand. Every **statistical** "
    "value in this document resolves to a row of "
    "`supplementary_numeric_audit.tsv`; dates, version identifiers, table "
    "numbers and the 1000 Genomes proper name are not statistical claims.\n\n" %
    n_tables,
    "## S1. Full MR panel (%s tests)\n\n" %
    by_name["tableS1_panel_112.tsv"]["source_rows"],
    ("`tableS1_panel_112.tsv` reports all %s tests without selection. The "
     "global multiplicity family is BH over the full panel; the "
     "within-tier families (CELL / DISEASE / INFLAMM / METAB) and the "
     "Bonferroni columns are retained so that no correction family is "
     "silently dropped. The %d DISEASE rows contain %d nominal hit(s) and "
     "%d FDR survivor(s).\n\n") %
    (by_name["tableS1_panel_112.tsv"]["source_rows"],
     n_disease, n_nominal_disease, n_fdr_disease),
    "## S2. Full replication panel (%s rows)\n\n" %
    by_name["tableS2_replication_64.tsv"]["source_rows"],
    ("`tableS2_replication_64.tsv` includes `source_overlap_snps`, "
     "`source_identical_pct` and `source_status`, which document the %d rows "
     "flagged as byte-identical duplicate sources; %d of them had nominal "
     "p < 0.05 and were withdrawn as spurious replications. The `p_BH64` "
     "column is the 2026-11-09 repaired version (index/write-back bug fixed "
     "upstream in `config/decode_mr_replication.py`); the per-row "
     "before/after evidence is in "
     "`layer1/replication_bh64_repair_audit.tsv`. %d BH(64) FDR survivor(s) "
     "remain UK-Biobank-overlapping technical replications, not independent "
     "replications.\n\n") % (n_duplicate_rows, n_withdrawn, n_bh64_survivors),
    "## S3. ARDS coloc rows (%d)\n\n" % n_coloc_rows,
    ("`tableS3_ards_coloc_9.tsv` gives all %d single-causal-model `coloc.abf` "
     "rows (PP.H4 from %.6g to %.6g). They are reported as INDETERMINATE in "
     "the main text; INDETERMINATE is not evidence of absence of "
     "colocalisation.\n\n") %
    (n_coloc_rows, coloc_h4_min, coloc_h4_max),
    "## S4. LD diagnostics (%s official-verification regions)\n\n" %
    by_name["tableS4_susie_ld_diagnostics.tsv"]["source_rows"],
    "`tableS4_susie_ld_diagnostics.tsv` reproduces the symmetry, eigenvalue "
    "and near-positive-semidefinite checks. The 1000 Genomes EUR panel is a "
    "shared limitation of both the SuSiE-style decomposition and the official "
    "package run.\n\n",
    "## S5. Implementation deviations (%d)\n\n" % n_deviations,
    ("`tableS5_coloc_style_deviations.tsv` is parsed from "
     "`W0_PROBE_RESULTS_2026-11-06.md` section 14.1 and asserted to contain "
     "exactly %d rows. The SuSiE-style results must therefore be described "
     "as assumption-dependent. All %s regions were subsequently re-run with "
     "the real official `coloc` %s / `susieR` %s packages; the official "
     "verdicts are in the main-text Table 2 and "
     "`layer1/coloc_susie_official_all_regions.tsv`. The %s CXCL8 "
     "difference between the two implementations must not be extrapolated to "
     "other regions.\n\n") %
    (n_deviations, by_name["tableS4_susie_ld_diagnostics.tsv"]["source_rows"],
     coloc_ver, susie_ver, cxcl8_diff),
    "## S6. Official-versus-style comparison checks\n\n",
    "`tableS6_official_vs_style.tsv` records the official package versions and "
    "the comparison checks.\n\n",
    "## S7. Genuinely non-UK-Biobank replication attempts (%d rows)\n\n" %
    n_nonukb_rows,
    ("`tableS7_nonukb_replication.tsv` reports **all %d rows without "
     "selection**. ENPP2 verdicts are heterogeneous across sources: the "
     "designated platelet replication target `PLT_Gieger2011` gives "
     "`p = %s`, `%s`, while %d other rows in the panel carry "
     "`NOMINAL_REPLICATION` (%s) for different platelet / white-cell / glycan "
     "sources. The complete table, not a single selected number, is the "
     "reportable unit; no independent replication of the colocalisation "
     "finding is claimed.\n\n") %
    (n_nonukb_rows, nonukb_p, nonukb_verdict, n_nonukb_nominal,
     nom_breakdown),
    "## S8. Layer 2 overlap, permutation and sensitivities\n\n",
    ("`tableS8_layer2_overlap.tsv` retains the primary Jaccard statistic, the "
     "%s-permutation result and every sensitivity row, including the "
     "NOT_EXECUTABLE ones. The permutation null distribution itself was not "
     "retained, so no null-density curve is supplied.\n\n") %
    "{:,}".format(n_perm),
    "## S9. Release verification protocol\n\n",
    "`tableS9_release_verification.tsv` lists the commands. It deliberately "
    "contains no row count, hash, tag or URL: those are release-time facts, "
    "and writing them into a hashed supplement would create a self-reference "
    "loop.\n\n",
    "## Supplementary Methods S1. Post-hoc amendments (verbatim)\n\n",
    "Both amendment texts are reproduced in full in "
    "`methodsS1_amendments.md`. The estimator contract amendment is dated "
    "2026-11-07; the primary-question re-registration is dated 2026-11-08. "
    "Both occurred after all analyses were complete and are disclosed in the "
    "main-text Methods and Limitations. Neither changes any estimate, "
    "threshold or gate logic.\n\n",
    "## Provenance and limitations of this supplement\n\n",
    "- Generated by `draft/config/build_supplement.py`; re-running it is "
    "byte-idempotent and never re-runs an analysis.\n",
    "- No individual-level MIMIC data are included (Layer 3 remained LOCKED "
    "and the zero-retention rule applies).\n",
    "- No journal-specific structure, word limit, reference style or "
    "similarity report is asserted; see `submission_checklist.md`.\n",
    "- The main manuscript deliberately contains no \"Figure X shows...\" "
    "claim; the figures are release-hashed drafting artefacts.\n",
]
(SUP / "supplementary_material.md").write_text(
    "".join(lines), encoding="utf-8", newline="")

print("supplementary tables : %d" % n_tables)
print("index rows           : %d" % len(index_rows))
print("numeric audit claims : %d" % len(claims))
print("amendment texts      : %d" % len(AMENDMENTS))
print("written              : %s" % SUP)
