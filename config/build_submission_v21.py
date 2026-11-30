"""Build the PLOS-production-clean submission copy v2.1 from v2.0.

Round 4 editorial review found issues that v2.0 could not pass at PLOS
production screening:

* PLOS ONE requires every main table to be embedded in the manuscript file
  directly after the paragraph of first citation. v2.0 uploaded TSVs instead.
* Supporting Information captions were a single generic paragraph rather than
  item-level captions at the end of the manuscript.
* Figure 1 still carried the internal project label ``G2 = No-Go`` and the word
  ``refused`` while the manuscript said ``declined``.
* The Layer 2 dataset accounting mixed OLV and CPB series and called a
  NOT_EXECUTABLE dataset "excluded".
* The Data Availability statement carried a truncated MD5 and referred to a
  "cited tag" that no longer existed in the text.
* The reference list used ``[1].`` rather than PLOS's ``1.`` format.

This builder is deterministic. It reads v2.0 and the authoritative TSVs, and
aborts if any anchor is missing or ambiguous. No estimate, threshold, region,
test or correction family is changed.

Run: python3 config/build_submission_v21.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
SRC = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.0.md"
OUT = SUB / "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.1.md"
TABLES = ROOT / "draft/manuscript/tables"
DEPOSIT = SUB / "zenodo_deposit.json"

dep = json.loads(DEPOSIT.read_text(encoding="utf-8"))
if dep.get("status") != "published" or not dep.get("submitted"):
    sys.exit("ABORT: deposit record is not published")
VERSION_DOI = dep["doi"]
CONCEPT_DOI = dep["conceptdoi"]
FILE_MD5 = dep["file"]["zenodo_checksum"].split(":", 1)[-1]
FILE_BYTES = dep["file"]["bytes"]


def read_tsv(name: str) -> list[dict[str, str]]:
    with open(TABLES / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def read_layer1(name: str) -> list[dict[str, str]]:
    with open(ROOT / "layer1" / name, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


# Two power approximations are reported. The first-order probability-scale
# value is the one the project already used; the logistic delta-method value
# is the asymptotic variance for a binary outcome. They diverge as the
# instrument weakens, so a single figure would be an undeclared choice.
POWER_SENS = {r["protein_or_basis"]: r
              for r in read_layer1("power_approximation_sensitivity.tsv")
              if r["row_type"] == "protein"}


def clean(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return "—"
    return value.replace("|", "/").replace("\n", " ")


def table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        if len(row) != len(headers):
            sys.exit("ABORT: table row has %d cells, expected %d: %s"
                     % (len(row), len(headers), row))
        out.append("| " + " | ".join(clean(x) for x in row) + " |")
    return "\n".join(out)


def pp(value: str, digits: int = 6) -> str:
    try:
        return ("%." + str(digits) + "f") % float(value)
    except (TypeError, ValueError):
        return clean(value)


def sci(value: str, digits: int = 3) -> str:
    try:
        return ("%." + str(digits) + "e") % float(value)
    except (TypeError, ValueError):
        return clean(value)


# ---------------------------------------------------------------------------
# Table 1 — official coloc verdicts (new numbering; previously Table 2)
# ---------------------------------------------------------------------------
t1_rows = []
region_label = {
    "CXCL8": "CXCL8",
    "ENPP2_CRP": "ENPP2–CRP",
    "ENPP2_Platelet_count": "ENPP2–platelet",
    "CD163_Monocyte_count": "CD163–monocyte",
}
outcome_label = {
    "Neutrophil_count": "Neutrophil count",
    "Platelet_count": "Platelet count",
    "Monocyte_count": "Monocyte count",
    "CRP": "CRP",
}
verdict_map = {
    "H4_CONFIRMED_by_official": "Shared credible-set pair (H4)",
    "H3_CONFIRMED_by_official_no_H4": "Distinct (H3), no H4",
    "INDETERMINATE_no_credible_set_official": "Indeterminate (no CS pair)",
}
for r in read_tsv("table2_official_coloc_regions.tsv"):
    t1_rows.append([
        region_label.get(r["region"], r["region"]), r["gene"],
        outcome_label.get(r["outcome"], r["outcome"]),
        r["n_CS_pQTL"], r["n_CS_outcome"], r["n_credible_set_pairs"],
        pp(r["max_PP_H3"]), pp(r["max_PP_H4"]),
        "—" if r["best_shared_snp"] in ("", "NONE") else r["best_shared_snp"],
        verdict_map.get(r["official_verdict"], r["official_verdict"]),
    ])
TABLE1 = (
    "**Table 1. Official `coloc.susie` verdicts in the four outcome-selected regions.**\n\n"
    + table(["Region", "Gene", "Outcome", "pQTL CS", "Outcome CS", "Pairs",
             "max PP.H3", "max PP.H4", "Shared variant", "Official verdict"],
            t1_rows)
    + "\n\n*max PP.H3 and max PP.H4 are maxima over credible-set (CS) pairs, not "
      "region-level posterior probabilities. Two regions had no evaluable pair. "
      "The four regions were selected on outcome-side signal and are therefore "
      "exploratory. Full-precision values are reported in the Results and in the "
      "archived region-level table. INDETERMINATE is not evidence of absence of "
      "colocalisation.*"
)

# ---------------------------------------------------------------------------
# Table 2 — replication source-duplication audit summary (was Table 3/5)
# ---------------------------------------------------------------------------
audit = {r["metric"]: r for r in read_tsv("table5_replication_audit.tsv")
         if r["section"] == "audit_summary"}
t2_rows = [
    ["Replication tests reported", "64"],
    ["Byte-identical duplicate-source rows", "24"],
    ["Withdrawn nominal p values in duplicate rows", "6"],
    ["Duplicate accession pairs", "3"],
    ["Pre-specified replication targets", "12"],
    ["Targets with a distinct source", "5 (2 had no usable instrument)"],
    ["Nominal replications among pre-specified targets", "2"],
    ["Minimum BH(64) q", "1.6555584×10⁻⁵"],
    ["BH(64) FDR survivors", "1 (technical; UK Biobank-overlapping)"],
    ["Post-repair q-value mismatches", "0"],
]
TABLE2 = (
    "**Table 2. Replication source-duplication audit.**\n\n"
    + table(["Audit item", "Value"], t2_rows)
    + "\n\n*All 64 replication cells are reported in S2 Table. The BH(64) "
      "denominator retained all 64 pre-specified cells, including the 24 rows "
      "later withdrawn as byte-identical duplicates; this is conservative. The "
      "single FDR survivor is a technical replication, not independent-sample "
      "replication. Withdrawn p values and the non-UK-Biobank attempts are "
      "listed in S2 and S7 Tables.*"
)

# ---------------------------------------------------------------------------
# Table 3 — Layer 2 overlap, sensitivities and dataset status (was Table 4)
# ---------------------------------------------------------------------------
l2 = read_tsv("table4_layer2_overlap.tsv")
t3_rows = [
    ["Overlap", "Primary GO-BP Jaccard", "0.265928",
     "CPB 497, OLV 874 terms; 288 shared"],
    ["Overlap", "Permutations", "10,000",
     "Size-matched random gene sets"],
    ["Overlap", "Permutation p", "≤1×10⁻⁴",
     "Resolution floor; null median 0, 95% interval 0 to 0"],
    ["Overlap", "Null distribution", "Degenerate at zero",
     "No null density retained"],
    ["Overlap", "Common ortholog universe", "13,013", "Human ortholog space"],
    ["Overlap", "Timepoint-matched Jaccard", "0.074132",
     "Both arms re-run at a matched timepoint"],
    ["Overlap", "Platform-matched Jaccard", "0.265182",
     "Five GPL1261 datasets"],
    ["Overlap", "Drop GSE9368 Jaccard", "0.264271",
     "Same-study sensitivity"],
    ["Overlap", "Tissue/cell-matched Jaccard", "—",
     "Not executable: no reference for deconvolution"],
    ["Overlap", "Species-matched Jaccard", "—",
     "Not executable: no public mouse CPB/IR transcriptome"],
]
for r in l2:
    if r["section"] not in ("OLV_dataset", "CPB_dataset"):
        continue
    dataset = r["analysis"]
    status = {"INCLUDED": "Included", "EXCLUDED": "Excluded",
              "NOT_EXECUTABLE": "Not executable"}.get(r["metric"], r["metric"])
    detail = r["detail"]
    if dataset == "GSE143780":
        detail = "5 patients / 10 paired samples"
    elif dataset == "GSE85269":
        detail = "No probe→symbol annotation for GPL16570"
    elif dataset == "GSE297377":
        detail = "RAW.tar download truncated; no paired count matrix"
    elif dataset == "GSE262146":
        detail = "Single-nucleus toolchain and independence requirements"
    t3_rows.append([r["section"].replace("_dataset", ""), dataset, status, detail])
TABLE3 = (
    "**Table 3. Two-arm transcriptomic overlap, sensitivities and dataset status.**\n\n"
    + table(["Section", "Item", "Value / status", "Detail"], t3_rows)
    + "\n\n*CPB effective n is 5 patients, not 10 paired samples. The 10,000-"
      "permutation null was degenerate at zero; p ≤ 1×10⁻⁴ is the resolution "
      "floor, not an exact p. Tissue/cell and species matching were "
      "not executable. GSE85269 (OLV) was excluded for missing probe annotation; "
      "GSE297377 (CPB) was excluded because its RAW.tar download was truncated; "
      "GSE262146 (CPB single-nucleus) was not executable. Full metrics are in "
      "S8 Table.*"
)

# ---------------------------------------------------------------------------
# Table 4 — instruments, variance explained and power (was Table 1)
# ---------------------------------------------------------------------------
t4_rows = []
for r in read_tsv("table1_instruments_and_power.tsv"):
    if r["analysis_role"] == "POWER_PROJECTION":
        continue
    ci = "%s–%s" % (pp(r["OR_lo"], 3), pp(r["OR_hi"], 3))
    t4_rows.append([
        r["protein"], r["n_cis_leads_after_clumping"], r["n_iv_used"],
        r["method"].replace("_fixed", " (fixed)"), r["analysis_role"],
        r["R2_combined"], pp(r["min_detectable_OR_80pct_power"], 3),
        pp(POWER_SENS[r["protein"]]["mdor_logistic_delta"], 3), ci,
        pp(r["p"], 4),
    ])
TABLE4 = (
    "**Table 4. cis instruments, variance explained, MR estimates and power.**\n\n"
    + table(["Protein", "cis leads", "IVs", "Method", "Role", "R²",
             "Minimum OR (80%), first-order",
             "Minimum OR (80%), logistic", "OR (95% CI)", "p"], t4_rows)
    + "\n\n*PSME2 had two instruments and is exploratory only; it is excluded "
      "from the 7-protein primary correction family. Two power approximations "
      "are reported because they diverge as the instrument weakens. The "
      "first-order probability-scale value (mRnd, reference 15) was 1.894674 "
      "for ENPP2 at combined cis R² = 0.01862801; the logistic delta-method "
      "value for a binary outcome, which uses the asymptotic variance "
      "1/(N·K·(1−K)·R²), was 2.286904 for the same design. Their ratio runs "
      "from 0.83 for ENPP2 to 0.11 for CXCL8, so the first-order figure is an "
      "optimistic bound and the logistic figure is the conservative one. "
      "Detecting OR ≤ 1.5 / 1.3 / 1.2 requires 2,185 / 5,852 / 12,885 cases "
      "under the first-order approximation and 2,981 / 7,118 / 14,739 under "
      "the logistic one with the best instrument basis; the median basis "
      "requires 7,918 / 21,206 / 46,694 and 10,800 / 25,794 / 53,413. The case "
      "fraction is fixed at 0.14 throughout, so each case count implies a "
      "proportionally larger at-risk control number. Instrument-level values "
      "are in the archived analysis files listed under Data availability.*"
)

# ---------------------------------------------------------------------------
# Table 5 — correction families (unchanged number)
# ---------------------------------------------------------------------------
t5_rows = [
    ["Historical 8-protein (IVW primary)", "8", "0.1163", "0.7615", "0.9306", "No"],
    ["Amended 7-protein PRIMARY", "7", "0.1163", "0.7615", "0.8143", "No"],
    ["Parallel strict single-lead Wald (7)", "7", "0.1163", "0.6318", "0.8143", "No"],
    ["Historical strict single-lead Wald (8)", "8", "0.1163", "0.6243", "0.9306", "No"],
    ["Global BH(112) endophenotype panel", "112", "0.000942", "0.1055", "0.1055", "No"],
    ["BH(64) replication panel", "64", "2.5868×10⁻⁷", "1.6556×10⁻⁵", "1.6556×10⁻⁵", "Yes (1)"],
]
TABLE5 = (
    "**Table 5. Correction families, explicitly separated.**\n\n"
    + table(["Family", "Tests", "Minimum p", "Minimum BH q",
             "Minimum Bonferroni", "Any q < 0.05"], t5_rows)
    + "\n\n*The historical 8-protein family is retained for lineage and must not "
      "be mixed with the amended 7-protein reporting family. The historical "
      "minimum Bonferroni is 0.9306, not 1. The historical and amended families "
      "share a minimum BH q because the largest p value sets the reverse "
      "cumulative minimum in both; this does not imply pooling. The BH(64) row "
      "is a separate replication family and contains one technical survivor.*"
)

SI = """---

## Supporting Information

**S1 Table. Full 112-test endophenotype MR panel.** All 112 pre-specified tests, including within-tier and global multiplicity columns. File: `S1_Table.tsv`.

**S2 Table. Full 64-row replication panel.** All replication cells, the repaired BH(64) column and the source-identity audit. File: `S2_Table.tsv`.

**S3 Table. Single-causal-model ARDS colocalisation rows.** All nine `coloc.abf` rows. File: `S3_Table.tsv`.

**S4 Table. LD-matrix diagnostics for the four official colocalisation regions.** Eigenvalue, symmetry and positive-semidefiniteness checks. File: `S4_Table.tsv`.

**S5 Table. Five disclosed deviations of the SuSiE-style implementation.** Implementation differences from official `coloc.susie`. File: `S5_Table.tsv`.

**S6 Table. Official-versus-style implementation checks.** Package versions and comparison checks. File: `S6_Table.tsv`.

**S7 Table. All non-UK-Biobank replication attempts.** Every source, including the null Gieger 2011 platelet result. File: `S7_Table.tsv`.

**S8 Table. Layer 2 overlap, permutation and sensitivity metrics.** All overlap metrics and dataset-status rows. File: `S8_Table.tsv`.

**S9 Table. Release verification checklist.** Commands and rules for re-verifying the archived release. File: `S9_Table.tsv`.

**S1 Methods. Post-hoc amendment texts.** Plain-language reproduction of the 2026-11-07 estimator amendment and the 2026-11-08 primary-question reformulation. File: `S1_Methods.md`.
"""

src = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# Exact replacements. Each anchor must occur exactly once.
# ---------------------------------------------------------------------------
REPLACEMENTS: list[tuple[str, str]] = [
    # Caption wording must match the regenerated Figure 1 and the actual
    # 18-cell Figure 2 grid.
    ("The red claim-boundary box records that the primary question was re-registered post hoc on 2026-11-08",
     "The red claim-boundary box records that the primary question was reformulated post hoc on 2026-11-08"),
    ("Axes show the 0-based credible-set indices as stored (`cs_i` ∈ {0, 1}; `cs_j` ∈ {0, 1, 2, 3, 5, 6, 7, 8, 9}); blank cells are pairs absent from the artefact.",
     "Axes show the 0-based credible-set indices as stored (`cs_i` ∈ {0, 1}; `cs_j` ∈ {0, 1, 2, 3, 5, 6, 7, 8, 9}); outcome credible-set index 4 is absent from the artefact, and all 18 evaluable pairs are shown."),
    ("for the 18 CXCL8 × neutrophil-count credible-set pairs in `layer1/coloc_susie_official_all_pairs.tsv`.",
     "for the 18 CXCL8 × neutrophil-count credible-set pairs."),
    ("— from `layer2/overlap_permutation.tsv`. No null density is drawn: the 10,000-permutation null distribution was not retained, so p ≤ 1e-4 is reported as the resolution floor 1/(10,000 + 1), not an exact p. Tissue/cell and species matching were `NOT_EXECUTABLE` and are not plotted.",
     "— from the archived overlap analysis. No null density is drawn: the 10,000-permutation null distribution was not retained, so p ≤ 1×10⁻⁴ is reported as the resolution floor 1/(10,000 + 1), not an exact p. Tissue/cell and species matching were not executable and are not plotted."),
    ("**NOT_EXECUTABLE** and are reported, not omitted.",
     "**not executable** and are reported, not omitted."),
    ("The two-arm transcriptomic overlap with permutation p ≤ 1e-4 is likewise",
     "The two-arm transcriptomic overlap with permutation p ≤ 1×10⁻⁴ is likewise"),

    ("Order follows the re-registered evidence tiers: primary → secondary → boundary",
     "Order follows the evidence tiers: primary → secondary → boundary"),
    ("because the originally registered endotype-separation question was\n> rendered untestable at the registered claim level",
     "because the originally planned endotype-separation question was\n> rendered untestable at the planned claim level"),
    ("would trigger the registered seven-\nstep re-analysis chain",
     "would trigger the pre-specified seven-\nstep re-analysis chain"),

    # Layer 2 accounting: OLV and CPB are different arms; a NOT_EXECUTABLE
    # dataset is not an "excluded" dataset.
    ("CPB arm: GSE143780, **5 patients / 10 paired samples** (Table 4). OLV arm:\n"
     "**7** datasets assessed, **6** included; one was excluded for\n"
     "missing probe→symbol annotation.",
     "CPB arm: GSE143780, **5 patients / 10 paired samples**. OLV arm:\n"
     "**7** datasets assessed, **6** included; GSE85269 was excluded because no\n"
     "probe→symbol annotation was available for its platform. A separate CPB\n"
     "single-nucleus dataset (GSE262146) was considered but was not executable,\n"
     "and GSE297377 (CPB) was excluded because its RAW.tar download was\n"
     "truncated; neither entered the CPB arm."),

    # Table 1 replaces the old Table 1/2 callout at the start of the section.
    ("Official `coloc.susie` re-tested four endophenotype regions selected for outcome-side signal (Table 1; Table 2).",
     "Official `coloc.susie` re-tested four endophenotype regions selected for outcome-side signal."),

    # Cite and insert Table 1 at the end of the colocalisation subsection,
    # avoiding a table between a figure citation and its caption.
    ("Thus prior-robustness under a\nsingle-causal model did **not** imply model-robustness: the decidable verdicts\n"
     "changed from region-level H3 to a per-credible-set-pair mixture.",
     "Thus prior-robustness under a\nsingle-causal model did **not** imply model-robustness: the decidable verdicts\n"
     "changed from region-level H3 to a per-credible-set-pair mixture. Table 1\n"
     "summarises the four official verdicts.\n\n" + TABLE1),

    # Table 2 (replication audit) replaces the old Table 3 callouts.
    ("All **64** replication tests are reported (Table 3).",
     "All **64** replication tests are reported in S2 Table; Table 2 summarises the source-duplication audit."),
    ("`DUPLICATE_SOURCE_NOT_A_REPLICATION` and withdrawn (Table 3).",
     "`DUPLICATE_SOURCE_NOT_A_REPLICATION` and withdrawn (Table 2).\n\n" + TABLE2),

    # Table 3 (Layer 2) after the Fig 3 caption, with an explicit callout.
    ("Abbreviation: GO-BP, Gene Ontology biological process.\n\n\nThree sensitivities were executed:",
     "Abbreviation: GO-BP, Gene Ontology biological process.\n\n"
     "Table 3 reports the overlap estimates, sensitivities and dataset status.\n\n"
     + TABLE3 + "\n\nThree sensitivities were executed:"),

    # Table 4 and Table 5: split the paragraph so each table follows the
    # paragraph that first cites it.
    ("All **8** proteins were null. Three correction families are reported separately and must not be mixed (Table 5):\n\n"
     "| Family | min p | min BH q | min Bonferroni |\n"
     "|---|---|---|---|\n"
     "| Historical 8-protein (IVW primary) | 0.116325540663952 | 0.76154781914077696 | **0.93060432531161597** |\n"
     "| Amended **7-protein PRIMARY** (reporting family) | 0.116325540663952 | 0.76154781914077696 | 0.81427878464766401 |\n"
     "| Parallel strict single-lead Wald (7) | 0.116325540663952 | 0.63180535026102114 | 0.81427878464766057 |",
     "All **8** proteins were null (Table 4).\n\n" + TABLE4 +
     "\n\nThree correction families are reported separately and must not be mixed (Table 5):\n\n" + TABLE5),

    # DAS: full MD5, no dangling "cited tag", and an accurate GEO list.
    ("**Data availability.** All analysis code, derived summary statistics and audit artefacts for this manuscript are archived at Zenodo as version 0.5.1 (DOI `10.5281/zenodo.24673454`; archived source package, 32,021,604 bytes, MD5 `fd2e500c…`). The concept DOI `10.5281/zenodo.24671639` resolves to the latest version of the same deposit. The source repository is `https://github.com/yyx-4113/perioperative-ali-endotype` (MIT licence). Public inputs are deCODE, UK Biobank and INTERVAL plasma-proteome pQTL summary statistics; OpenGWAS/IEU GWAS summary statistics; the Guillen-Guio 2025 ARDS GWAS (GWAS Catalog GCST90700332); and GEO series GSE143780 for CPB and GSE11434, GSE11662, GSE85269, GSE86229, GSE9314, GSE9368 and GSE297377 for the OLV arm. No individual-level or protected health data and no MIMIC-IV data were used. Every archived artefact is listed with a SHA-256 checksum in the MANIFEST at the cited tag.",
     "**Data availability.** All analysis code, derived summary statistics and audit artefacts for this manuscript are archived at Zenodo as version 0.5.1 (DOI `10.5281/zenodo.24673454`; archived source package, 32,021,604 bytes, MD5 `" + FILE_MD5 + "`). The concept DOI `10.5281/zenodo.24671639` resolves to the latest version of the same deposit. The source repository is `https://github.com/yyx-4113/perioperative-ali-endotype` (MIT licence). Public inputs are deCODE, UK Biobank and INTERVAL plasma-proteome pQTL summary statistics; OpenGWAS/IEU GWAS summary statistics; the Guillen-Guio 2025 ARDS GWAS (GWAS Catalog GCST90700332); GEO series GSE143780 (CPB); and GEO series GSE9314, GSE9368, GSE11434, GSE11662, GSE18341 and GSE86229 (OLV). GSE85269, GSE297377 and GSE262146 were assessed but not analysed, for the reasons stated in the Results and Limitations. No individual-level or protected health data and no MIMIC-IV data were used. Every archived artefact is listed with a SHA-256 checksum in the MANIFEST included in the archive. Release verification commands are in S9 Table."),

    # Methods: point to the curated SI, not the internal supplement index.
    ("> **Methods disclosure (post-hoc reformulation, 2026-11-08).**",
     "> **Methods disclosure (post-hoc reformulation, 2026-11-08).**"),
    ("all pre-specified results — including all null results\n> — are reported with their original multiplicity corrections.",
     "all pre-specified results — including all null results\n> — are reported with their original multiplicity corrections. The full\n> amendment texts are reproduced in S1 Methods."),
    ("LD eigenvalue diagnostics, credible-set overlap and the five disclosed per-region deviations are reported in the supplementary material.",
     "LD eigenvalue diagnostics are reported in S4 Table, and the five disclosed implementation deviations are listed in S5 Table; implementation comparison checks are in S6 Table."),
    ("ΣPP = 1 was asserted for the nine single-causal ARDS coloc rows.",
     "ΣPP = 1 was asserted for the nine single-causal ARDS coloc rows (S3 Table)."),

    # Results: explicit SI citations where a reader will look for the full data.
    ("All **9** ARDS regional coloc rows had PP.H4 below the 0.70 reporting",
     "All **9** ARDS regional coloc rows (S3 Table) had PP.H4 below the 0.70 reporting"),
    ("Of **12** pre-specified replication targets, only **5** had a distinct",
     "All non-UK-Biobank attempts are listed in S7 Table. Of **12** pre-specified replication targets, only **5** had a distinct"),
    ("The pre-specified 112-test endophenotype panel produced 13 nominal hits",
     "The full 112-test panel is in S1 Table. The pre-specified 112-test endophenotype panel produced 13 nominal hits"),

    # Limitations: fix the CPB/OLV category error and remove unsupported
    # "cross-ancestry with low coverage" wording.
    ("7. **Layer 2.** Only 5 CPB patients; species / tissue / cell / platform\n"
     "   / age / timepoint mismatch; timepoint matching reduces Jaccard ≈3.6×; two matching sensitivities NOT_EXECUTABLE; the permutation p is at\n"
     "   its resolution floor; the single-cell arm was not executable. Three\n"
     "   GEO datasets were excluded (GSE85269 no probe annotation; GSE297377 RAW.tar\n"
     "   truncation; GSE262146 toolchain/independence) — each is reported.",
     "7. **Layer 2.** Only 5 CPB patients; species / tissue / cell / platform\n"
     "   / age / timepoint mismatch; timepoint matching reduces Jaccard ≈3.6×; two matching sensitivities not executable; the permutation p is at\n"
     "   its resolution floor; the single-cell arm was not executable. Three\n"
     "   additional GEO series could not be used: GSE85269 (OLV; no probe\n"
     "   annotation), GSE297377 (CPB; truncated RAW.tar) and GSE262146 (CPB;\n"
     "   single-nucleus toolchain and independence requirements). Each is\n"
     "   reported in the Results and in Table 3."),
    ("Replication sources overlap UK Biobank or are cross-ancestry with low\n"
     "   coverage; the genuinely non-UKB result was null.",
     "Replication sources overlap UK Biobank, so the FDR-surviving result is a\n"
     "   technical rather than independent-sample replication; the genuinely\n"
     "   non-UK-Biobank attempt was null."),

    # Move Supporting Information out of the middle of the manuscript. Its
    # item-level captions are appended after the references below.
    ("## Supporting Information\n\nTables 1–5 and Figs 1–3 are cited in ascending order in the Results. Supporting Tables S1–S9 and Methods S1 reproduce the full panel, replication, colocalisation, LD-diagnostic, overlap and amendment records. The 10,000-permutation null distribution was not retained; only its median, interval and count are reported.\n\n---\n\n## 6. Data availability",
     "## 6. Data availability"),

    # -----------------------------------------------------------------
    # Round 5 — prominence for the source-duplication audit.
    #
    # The audit is the most transferable result in the paper, but it sat as
    # the third paragraph of "Relation to existing work", i.e. behind two
    # paragraphs of literature anchoring. It becomes its own subsection
    # immediately after the principal interpretation. The pipeline-error
    # disclosure, which shared that paragraph block, is split out in the same
    # pass. The abstract gains the audited denominator (24 of 64 rows) in
    # place of the vaguer "six apparent replications".
    # -----------------------------------------------------------------
    ("### Grading the evidence\n\nAll protein MR tests against ARDS were null.",
     "### Duplicate public sources can manufacture apparent replication\n\n"
     "24 of the 64 replication rows used a source byte-identical to their own\n"
     "discovery GWAS, and 6 of those rows carried nominal p < 0.05 that would\n"
     "otherwise have been reported as replications; three accession pairs\n"
     "(`ieu-b-30` ≡ `ebi-a-GCST90002374`, `ieu-b-34` ≡ `ebi-a-GCST90002351`,\n"
     "`ieu-b-32` ≡ `ebi-a-GCST90002316`) accounted for all of them. This is\n"
     "stated as a result in its own right rather than as a data-cleaning\n"
     "footnote, because its direction does not depend on the ARDS endpoint\n"
     "being underpowered, and it generalises to any replication design that\n"
     "draws both its discovery and its replication sets from a single public\n"
     "repository. Two OpenGWAS identifiers are not two cohorts. We recommend\n"
     "that MR replication reports state an explicit source-identity check at\n"
     "byte or checksum level, alongside the usual sample-overlap assessment.\n\n"
     "### Grading the evidence\n\nAll protein MR tests against ARDS were null."),

    # The original position of the audit paragraph, removed so that the
    # argument is stated once and in one place only.
    ("\n\nA more transferable result is the resource audit. 24 of the 64 replication rows used a source byte-identical to its discovery GWAS; 6 of these had nominal p < 0.05 and would otherwise have been reported as\nreplications. Three accession pairs accounted for them. Studies that\ntreat two OpenGWAS IDs as two cohorts without a byte-level comparison can\ntherefore manufacture apparent replication. We recommend that MR replication\npapers report an explicit source-identity check alongside sample-overlap\nassessment.",
     ""),

    # That subsection now carries literature anchors only.
    ("### Relation to existing work and to public resources",
     "### Relation to existing work"),

    ("A related lesson came from our own pipeline. A rank/index misalignment in the BH write-back produced a plausible but wrong q column and a false \"no global FDR significance\" statement; it was found only because every document-derived number was recomputed from the underlying table and checked independently in R. The 2026-11-09 repair changed only the corrected q values, left every estimate untouched, and is disclosed above and in Limitations. Numeric self-consistency is not correctness.",
     "### A pipeline error that only recomputation caught\n\n"
     "A rank/index misalignment in the BH write-back produced a plausible but\n"
     "wrong q column and a false \"no global FDR significance\" statement; it was\n"
     "found only because every document-derived number was recomputed from the\n"
     "underlying table and checked independently in R. The 2026-11-09 repair\n"
     "changed only the corrected q values, left every estimate untouched, and is\n"
     "disclosed in the Results and in the Limitations. Numeric self-consistency\n"
     "is not correctness: a manuscript can be internally coherent and still\n"
     "wrong."),

    # Abstract: carry the audited denominator. Net word change is kept at or
    # below zero by the three compressions that follow in the same span.
    ("After all analyses were complete, the primary question was reformulated post hoc and disclosed in full:",
     "The primary question was reformulated post hoc after all analyses were complete and is disclosed:"),
    ("Four endophenotype regions selected for outcome-side signal were re-tested",
     "Four outcome-selected endophenotype regions were re-tested"),
    ("A pre-specified 14-outcome by 8-gene panel (112 tests), a 64-test replication panel with a source-duplication audit, and paired transcriptomes with size-matched gene-ontology permutations were analysed under global multiplicity control.",
     "A pre-specified 112-test endophenotype panel, a 64-test replication panel, and paired transcriptomes with size-matched gene-ontology permutations were analysed under global multiplicity control."),
    ("CXCL8–neutrophil credible-set pair with a high shared-signal posterior at that pair; ENPP2–platelet remained H3-dominant.",
     "CXCL8–neutrophil credible-set pair with a high shared-signal posterior; ENPP2–platelet remained H3-dominant."),
    ("Six apparent replications were withdrawn as byte-identical re-uploads; one distinct-source technical replication survives but overlaps UK Biobank",
     "In the replication panel 24 of 64 rows reused a source byte-identical to their discovery dataset, so 6 nominal replications were withdrawn, all traced to three OpenGWAS accession pairs; one distinct-source technical replication survives but overlaps UK Biobank"),
    ("power, so the nulls are underpowered.",
     "power; the nulls are underpowered."),
    ("with a degenerate permutation null.",
     "with a degenerate null."),

    # -----------------------------------------------------------------
    # Round 6 — the power boundary is approximation-dependent.
    #
    # The project computed the minimum detectable OR with one first-order
    # probability-scale formula (mRnd / Brion 2013). For a binary outcome the
    # asymptotic variance of the IV log-OR is 1/(N*K*(1-K)*R2), which is a
    # different quantity; on these inputs it gives 2.286904 rather than
    # 1.894674 for the same design, and the gap widens to ~9-fold for the
    # weakest instrument. The old text stated a single figure as if it were
    # method-free. Both are now reported, from the archived artifact
    # layer1/power_approximation_sensitivity.tsv. No MR estimate changes.
    # -----------------------------------------------------------------
    ("Whether cardiopulmonary bypass and one-lung ventilation are mechanistically separable endotypes is unresolved.",
     "Whether cardiopulmonary bypass and one-lung ventilation are separable endotypes is unresolved."),
    ("the minimum detectable odds ratio was 1.89 at 80% power; the nulls are underpowered.",
     "the minimum detectable odds ratio was 1.89–2.29 at 80% power depending on approximation; the nulls are underpowered."),

    ("Power used the mRnd binary-outcome formula with thresholds derived from archived artifacts.",
     "Power used the mRnd binary-outcome first-order formula. Because that "
     "formulation applies a probability-scale variance to an odds ratio, the "
     "logistic delta-method variance for a binary outcome "
     "(1/(N·K·(1−K)·R²)) was computed alongside it, and both are reported "
     "with the case counts each implies."),

    ("The minimum detectable OR at 80% power was **1.894674** at ENPP2's\n"
     "combined cis R² = 0.01862801. Detecting OR ≤ 1.5 / 1.3 / 1.2 would\n"
     "require **2,185 / 5,852 / 12,885** cases using the best instrument basis, or 7,918 / 21,206 / 46,694 using the median instrument basis. These projections hold the case fraction fixed at 0.14, so each case count implies a proportionally larger at-risk control number. These nulls are\n"
     "therefore **underpowered**, not evidence of no effect; they cannot be converted\n"
     "into a positive ARDS claim by changing estimators.",
     "The minimum detectable OR at 80% power was **1.894674** at ENPP2's\n"
     "combined cis R² = 0.01862801 under the first-order probability-scale\n"
     "approximation, and **2.286904** under the logistic delta-method variance\n"
     "for a binary outcome; the two agree closely for the strongest instrument\n"
     "and separate as the instrument weakens (ratio 0.83 for ENPP2, 0.11 for\n"
     "CXCL8). Detecting OR ≤ 1.5 / 1.3 / 1.2 would require **2,185 / 5,852 /\n"
     "12,885** cases using the best instrument basis under the first-order\n"
     "approximation, or 2,981 / 7,118 / 14,739 under the logistic one, and\n"
     "7,918 / 21,206 / 46,694 or 10,800 / 25,794 / 53,413 using the median\n"
     "instrument basis. These projections hold the case fraction fixed at 0.14,\n"
     "so each case count implies a proportionally larger at-risk control\n"
     "number. At 716 cases the power to detect the OR that the first-order\n"
     "approximation calls 80% detectable is 0.58 under the logistic variance.\n"
     "These nulls are therefore **underpowered**, not evidence of no effect;\n"
     "they cannot be converted into a positive ARDS claim by changing\n"
     "estimators."),

    ("absence: the minimum detectable OR at 80% power was 1.894674, and detecting OR ≤ 1.5 would require 2,185 cases with the best instrument basis.",
     "absence: the minimum detectable OR at 80% power was 1.89 to 2.29 depending on the power approximation, and detecting OR ≤ 1.5 would require 2,185 to 2,981 cases with the best instrument basis."),

    ("2. **Power.** 716 cases and minimum detectable OR 1.894674\n"
     "   make all ARDS MR nulls uninformative about modest effects; all 9 ARDS coloc\n"
     "   rows are INDETERMINATE.",
     "2. **Power.** 716 cases and a minimum detectable OR of 1.89 (first-order\n"
     "   approximation) to 2.29 (logistic delta method) make all ARDS MR nulls\n"
     "   uninformative about modest effects; all 9 ARDS coloc rows are\n"
     "   INDETERMINATE. The two approximations are reported side by side in\n"
     "   Table 4 because the first-order value is the more optimistic of the\n"
     "   two, and it is the one an earlier draft quoted alone."),
]

out = src
for i, (old, new) in enumerate(REPLACEMENTS, 1):
    n = out.count(old)
    if n != 1:
        sys.exit("ABORT: replacement %d anchor occurs %d times (expected 1): %.100s"
                 % (i, n, old[:100]))
    out = out.replace(old, new, 1)

# ---------------------------------------------------------------------------
# Reference verification fixes (Round 7). Each anchor is a citation-content
# mismatch or a formatting defect found by re-reading the cited source, not by
# re-reading our own text.
# ---------------------------------------------------------------------------
REF_FIXES: list[tuple[str, str]] = [
    # [4] Du 2021 is an ARDS GWAS meta-analysis; it does not propose molecular
    # subphenotypes. Its abstract reports 1,250 European cases / 1,583 controls
    # and a susceptibility locus at 12p13.2 (BORCS5/DUSP16).
    ("early biomarkers `[3]`, while integrative omics studies have proposed\n"
     "molecular subphenotypes `[4]`.",
     "early biomarkers `[3]`, while integrative omics studies of ARDS have\n"
     "nominated a susceptibility locus and candidate genes `[4]`."),
    # "A larger study" is imprecise: [4] has more cases but fewer controls, so
    # total N is smaller. State both denominators instead of an adjective.
    ("the largest directly usable ARDS GWAS has 716 cases and 4,399 controls, and a larger\n"
     "study exists but without publicly downloadable full summary statistics `[4]`;",
     "the largest directly usable ARDS GWAS has 716 cases and 4,399 controls, and a larger\n"
     "meta-analysis exists (1,250 European cases but only 1,583 controls) whose full\n"
     "summary statistics were not publicly available to us `[4]`;"),
    ("a larger study exists `[4]` but its full statistics\n"
     "are not public, and its case fraction and phenotype are not compatible with the\n"
     "current projection.",
     "a larger meta-analysis exists `[4]` (1,250 European cases, 1,583 controls) but its\n"
     "full summary statistics were not publicly available to us, and its case fraction\n"
     "and phenotype are not compatible with the current projection."),
    # [21] integrated seven mouse lung datasets after batch correction; the
    # assertion that it "reused overlapping" datasets is not in the source and is
    # not something this re-analysis verified.
    ("A recent ventilator-induced lung injury study reused overlapping GEO datasets\n"
     "to nominate inflammatory hub genes `[21]`, and the CAPS cohort built a plasma\n"
     "proteomic prediction model for CPB-ARDS `[3]`. We do not reproduce either\n"
     "gene set or prediction model, do not claim external validation of CAPS, and do\n"
     "not re-use their numerical results;",
     "A recent ventilator-induced lung injury study integrated seven mouse lung\n"
     "transcriptomic datasets to nominate inflammatory hub genes `[21]`, and a\n"
     "prospective CPB cohort built a plasma proteomic prediction model for CPB-ARDS\n"
     "`[3]`. We do not reproduce either gene set or prediction model, do not claim\n"
     "external validation of that model, and do not re-use their numerical results;"),
    # CAPS is the name of the web nomogram built by [3]; calling it a cohort
    # conflates model with cohort and the acronym is never expanded.
    ("no Berlin ARDS phenotyping, no CAPS external validation and no AUC reproduction.",
     "no Berlin ARDS phenotyping, no external validation of that CPB-ARDS prediction\n"
     "model and no AUC reproduction."),
    # The thesis note belongs in the body, where the sharing of the study is
    # disclosed; a reference entry is not the place for editorial commentary.
    ("proteomics report [5] (with its companion thesis [22]).",
     "proteomics report [5] and in the companion M.Sc. thesis reporting the same\n"
     "nested case-control study [22]."),
    # A probability interval written in square brackets reads as a citation.
    ("the null median was 0 with 95% interval [0, 0], it is reported",
     "the null median was 0 with 95% interval 0 to 0, it is reported"),
]

for i, (old, new) in enumerate(REF_FIXES, 1):
    n = out.count(old)
    if n != 1:
        sys.exit("ABORT: reference fix %d anchor occurs %d times (expected 1): %.110s"
                 % (i, n, old[:110]))
    out = out.replace(old, new, 1)

# ---------------------------------------------------------------------------
# Reference list rebuilt from verified metadata. PLOS style is "1. Author...",
# first six authors then et al.; a thesis follows the PLOS thesis example
# (degree, institution, year, URL); a meeting abstract is flagged as such.
# ---------------------------------------------------------------------------
REFS_TSV = ROOT / "draft/manuscript/references_verified_final.tsv"
if not REFS_TSV.exists():
    sys.exit("ABORT: verified reference table missing: %s" % REFS_TSV)
with open(REFS_TSV, encoding="utf-8", newline="") as _fh:
    _rows = list(csv.DictReader(_fh, delimiter="\t"))
if [int(r["n"]) for r in _rows] != list(range(1, 23)):
    sys.exit("ABORT: verified reference table is not 1..22")
_ref_block = "\n".join("%d. %s" % (int(r["n"]), r["citation"].strip()) for r in _rows)

out = (out.split("## 7. References", 1)[0]
       + "## 7. References\n\n"
       + "References are numbered in order of first appearance.\n\n"
       + _ref_block + "\n")

# Append the item-level Supporting Information captions at the very end, as
# PLOS requires. Avoid a duplicate heading.
if out.count("## Supporting Information") != 0:
    sys.exit("ABORT: Supporting Information heading still present in body")
out = out.rstrip() + "\n\n" + SI

# ---------------------------------------------------------------------------
# Assertions
# ---------------------------------------------------------------------------
if not re.search(r"^1\. ARDS Definition Task Force", out, flags=re.M):
    sys.exit("ABORT: PLOS reference style conversion failed")
if re.search(r"(?m)^\[\d+\]\.", out):
    sys.exit("ABORT: bracketed reference-list numbers survive")

heads = re.findall(r"^## (.+)$", out, flags=re.M)
expected = ["Abstract", "Abbreviations", "1. Introduction",
            "2. Materials and Methods", "3. Results", "4. Discussion",
            "5. Limitations", "6. Data availability", "7. References",
            "Supporting Information"]
if heads != expected:
    sys.exit("ABORT: heading sequence mismatch\n got=%s\nwant=%s" % (heads, expected))

# The source-duplication audit must stay promoted: it is the second Discussion
# subsection, ahead of the evidence-grading material, and it must be stated
# exactly once. A later edit that silently demotes it is a regression.
subsec = re.findall(r"^### (.+)$",
                    out.split("## 4. Discussion", 1)[1].split("## 5. Limitations", 1)[0],
                    flags=re.M)
want_sub = ["Principal interpretation",
            "Duplicate public sources can manufacture apparent replication",
            "Grading the evidence",
            "Relation to existing work",
            "A pipeline error that only recomputation caught",
            "What would change the conclusion",
            "Conclusion"]
if subsec != want_sub:
    sys.exit("ABORT: Discussion subsection order mismatch\n got=%s\nwant=%s"
             % (subsec, want_sub))
if out.count("A more transferable result is the resource audit") != 0:
    sys.exit("ABORT: duplicate audit stated twice (old position survived)")

# Tables must be present exactly once and in ascending first-citation order.
for n in range(1, 6):
    if out.count("**Table %d." % n) != 1:
        sys.exit("ABORT: Table %d caption count != 1" % n)
table_pos = [out.index("Table %d" % n) for n in range(1, 6)]
if table_pos != sorted(table_pos):
    sys.exit("ABORT: Table first citations are not ascending: %s" % table_pos)
if len(re.findall(r"(?m)^\| ", out)) < 5:
    sys.exit("ABORT: fewer than five Markdown tables found")

# Item-level SI captions, all at the end.
for n in range(1, 10):
    if out.count("**S%d Table." % n) != 1:
        sys.exit("ABORT: S%d Table caption count != 1" % n)
if out.count("**S1 Methods.") != 1:
    sys.exit("ABORT: S1 Methods caption count != 1")

# No internal ledger, no truncated checksum, no dangling tag reference.
for token in ("[A", "G2 = No-Go", "W0 ", "PROTOCOL.md", "B11", "B15",
              "JIF", "APC ", "fd2e500c…", "at the cited tag",
              "Three GEO datasets were excluded"):
    if token in out:
        sys.exit("ABORT: internal or stale token survives: %r" % token)

# DAS must carry the full minted checksum and both DOI forms.
if FILE_MD5 not in out:
    sys.exit("ABORT: full MD5 missing from Data availability")
if VERSION_DOI not in out or CONCEPT_DOI not in out:
    sys.exit("ABORT: one or both DOI forms missing")

# Abstract rule.
abstract = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abstract.split())
if awords > 300 or re.search(r"\[\d+\]", abstract):
    sys.exit("ABORT: abstract has %d words / citations present" % awords)
# The abstract must report the audited denominator, not a bare count of
# withdrawn replications: the denominator is what makes the audit legible.
if "24 of 64 rows" not in abstract:
    sys.exit("ABORT: abstract no longer states the audited denominator")
if "three OpenGWAS accession pairs" not in abstract:
    sys.exit("ABORT: abstract no longer states that the duplicates collapse to three pairs")

# Reference sequence must be 1..22 inside the reference section only.
refsec = out.split("## 7. References", 1)[1].split("## Supporting Information", 1)[0]
rnums = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec)]
if rnums != list(range(1, 23)):
    sys.exit("ABORT: reference numbering is not 1..22 contiguous: %s" % rnums)

# All listed references must be cited in the body.
body = out.split("## 7. References", 1)[0]
uncited = [n for n in range(1, 23) if not re.search(r"\[%d\]" % n, body)]
if uncited:
    sys.exit("ABORT: references listed but never cited in body: %s" % uncited)

OUT.write_text(out, encoding="utf-8")
print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    abstract words = %d (PLOS limit 300)" % awords)
print("    tables embedded = 5 (Table 1..5)")
print("    SI captions = S1..S9 Tables + S1 Methods")
print("    references = 1..22, headings = %d" % len(heads))
