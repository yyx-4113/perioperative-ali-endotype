# layer2/01_cpb_deg.R
# Purpose : CPB-arm signature + two-arm comparison (patient-level), for the
#           hypothesis-GENERATING contrast described in PROTOCOL.md 5.2-5.5.
# Protocol: PROTOCOL.md sections 5.2 / 5.3 / 5.4 / 5.5
# Inputs  : GSE143780 (leukocytes, 35 = 5 patients x 7 timepoints),
#           GSE297377 (neutrophils, 10),
#           GSE262146 (PBMC snRNA+snATAC, 48 = few patients x 4 timepoints)
# Outputs : layer2/endotype_signature_cpb.tsv, layer2/endotype_signature_olv.tsv,
#           layer2/overlap_permutation.tsv, layer2/fig_pathway_compare.pdf
#
# DISCIPLINE (review M6/M7/F1/G9):
#   * PSEUDOREPLICATION: the effective n is the NUMBER OF PATIENTS (5 for
#     GSE143780), not 35 samples and not the number of cells. Use limma
#     duplicateCorrelation + block = patient, or a within-patient paired model.
#   * DOUBLE-DIPPING: aggregate single cells to PSEUDOBULK per patient and keep
#     clustering/annotation and DEG on independent splits.
#   * TWO ARMS ARE NOT DIRECTLY COMPARABLE (six dimensions: species, tissue,
#     cell composition, platform, age, timepoint). A pathway difference may be
#     confounding, NOT biology. Report a pre-registered Jaccard + permutation
#     null and the four matching sensitivity analyses. Never claim "validation".
#   * MAIN ROUTE = within-dataset DEG -> effect-size meta. ComBat on merged
#     matrices is SENSITIVITY ONLY (G9).

suppressPackageStartupMessages({
  library(GEOquery); library(limma); library(edgeR)
  library(clusterProfiler); library(Seurat); library(Signac); library(GSVA)
  library(data.table); library(yaml)
})

source("config/read_config.R")
cfg <- read_project_config()
n_perm <- as.integer(cfg$thresholds$overlap_permutation_n)   # derived, never hardcoded

# TODO(1): GEOquery download GSE143780 / GSE297377 / GSE262146 (Gate A verified).
# TODO(2): bulk DEG with patient blocking:
#          design <- model.matrix(~ timepoint + patient_id)  (or paired within-patient)
#          duplicateCorrelation(expr, design, block = patient_id) -> lmFit -> eBayes
#          report BOTH n_patients and n_samples; adj.p < 0.05, |log2FC| > 0.5.
# TODO(3): GSE262146 -> Seurat/Signac annotation on a SPLIT used only for
#          annotation; DEG on PSEUDOBULK per patient from an independent split.
# TODO(4): clusterProfiler GO / KEGG / Reactome enrichment per arm.
# TODO(5): independent recompute of CD163/IL10/PPARG (do NOT copy Liu preprint numbers).
# TODO(6): OLV arm = within-dataset DEG for the 7 mouse GSE -> effect-size meta;
#          ortholog-map human <-> mouse to a common gene set; ComBat only as sensitivity.
# TODO(7): PRE-REGISTERED falsifiable two-arm statistic:
#          observed Jaccard of enriched pathway sets; null = n_perm random
#          gene-set draws matched on size; report percentile, permutation p, 95% CI
#          -> layer2/overlap_permutation.tsv.
# TODO(8): four matching sensitivity analyses (tissue/cell, species, timepoint,
#          platform); if any flips the conclusion, report that explicitly.
# TODO(9): write layer2/endotype_signature_cpb.tsv / _olv.tsv / fig_pathway_compare.pdf.

message("layer2/01_cpb_deg.R: patient-level + permutation-null skeleton. ",
        "n_perm = ", n_perm, " (from config). Data-dependent TODOs remain.")
