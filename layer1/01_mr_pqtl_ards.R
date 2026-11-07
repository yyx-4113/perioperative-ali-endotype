# layer1/01_mr_pqtl_ards.R
# Purpose : Two-sample MR of protein QTL instruments -> ARDS GWAS outcome,
#           PLUS locus-level colocalisation. This layer is a SHARED CAUSAL
#           BACKGROUND / target-screening layer: it has NO discriminating power
#           between the CPB and OLV surgical endotypes (review F4).
# Protocol: PROTOCOL.md sections 4 and 8 (v1.1)
# Inputs  : config/central_config.yaml, config/gwas_id_registry.tsv,
#           config/gwas_metadata_YYYYMMDD.csv (host verification artifact),
#           local GCST90700332 full summary statistics (FTP, CC0)
# Outputs : layer1/mr_pqtl_ards.tsv, layer1/mr_power.tsv,
#           layer1/coloc_eqtl_ards.tsv, layer1/fig_mr_forest.pdf
# Gate B/C: read these artifacts; assertions derived from them, NEVER hardcoded.
#
# DISCIPLINE (review M1/M2/F2/F3/F5):
#   * 'prot-a' / 'eqtl-a' are ID PREFIXES, NOT callable datasets. Never call
#     extract_exposures('prot-a'). Only IDs verified by POST /gwasinfo may enter.
#   * OpenGWAS v4 requires a JWT for EVERY read endpoint. The token is read from
#     the environment (OPENGWAS_JWT) and is NEVER written to disk or logged.
#   * Sun 2018 prot-a = 2995 proteins / 1927 pQTL: the PRIMARY analysis is a
#     single cis-instrument Wald ratio, not "IV-rich high-power IVW".
#   * Significance is NEVER a gate condition. Report effect size, 95% CI, power,
#     and multiple-testing correction regardless of direction.

suppressPackageStartupMessages({
  library(TwoSampleMR); library(ieugwasr); library(MRPRESSO)
  library(coloc); library(data.table); library(yaml)
})

source("config/read_config.R")
cfg <- read_project_config()

# ---- 0. JWT gate -----------------------------------------------------------
jwt <- Sys.getenv(cfg$api$opengwas_jwt_env, unset = "")
if (!nzchar(jwt)) {
  stop("OPENGWAS_JWT is not set. OpenGWAS v4 requires a JWT for every read endpoint. ",
       "Set it in the environment; never place a token in this repository.")
}
options(ieugwasr.api_root = cfg$api$opengwas_api_root)   # v4 host

# ---- 1. Exposure set: W0 probe gate + host-verified concrete IDs -----------
# DISCIPLINE (2026-11-06 host-verification pass):
#   * Enumerating 3282 prot-a-* IDs proves EXISTENCE only, NOT instrument
#     availability. Never treat the enumeration as the exposure set.
#   * API spot-check IDs (prot-a-1, eqtl-a-ENSG00000000003, ieu-a-2) and the
#     sepsis modifier ieu-b-4982 are evidence / covariates, NOT MR exposures.
#   * The exposure set must be selected by the W0 IV-count probe AND each
#     concrete ID host-verified via POST /gwasinfo before extraction.
reg <- fread("config/gwas_id_registry.tsv")
meta_files <- list.files("config", pattern = "^gwas_metadata_[0-9]{8}\\.csv$", full.names = TRUE)
if (!length(meta_files)) {
  stop("No config/gwas_metadata_YYYYMMDD.csv artifact. Run config/opengwas_verify.py ",
       "--from-registry first (Gate A: host verification is mandatory).")
}
meta <- rbindlist(lapply(meta_files, fread), fill = TRUE)

probe <- "layer1/iv_count_probe.tsv"
if (!file.exists(probe)) {
  stop("W0 IV-count feasibility probe NOT DONE: ", probe, " is missing. Run ",
       "config/pqtl_probe.py --count-instruments on a REAL downloaded pQTL ",
       "summary-statistics file first. Do NOT substitute enumerated IDs, ",
       "spot-check IDs, or a hard-coded protein list for the exposure set.")
}

exposure_ids <- reg[callable == "VERIFIED" & role %like% "^exposure" &
                      !grepl("spot|sample|sanity|check", role), id]
if (!length(exposure_ids)) {
  stop("No host-VERIFIED concrete exposure IDs. After the W0 probe selects a pQTL ",
       "resource, verify EACH concrete ID via POST /gwasinfo and mark it VERIFIED ",
       "in config/gwas_id_registry.tsv before running MR. (The no-JWT local-file ",
       "path reads exposure summary stats from disk and is a separate script.)")
}
if ("host_status" %in% names(meta)) {
  bad <- setdiff(exposure_ids, meta[host_status == "RETURNED", requested_id])
  if (length(bad)) {
    stop("Exposure IDs not returned by POST /gwasinfo: ", paste(bad, collapse = ", "))
  }
}

# ---- 2. Outcome: local GCST90700332 file with an EXPLICIT column map -------
# 716 discovery cases / 4399 AT-RISK controls (NOT 395, NOT general population).
# TwoSampleMR default column names MUST NOT be assumed for a downloaded GWAS
# Catalog file: fill cfg$data_ids$ards_gwas_primary$local_column_map and pass it here.
cm <- cfg$data_ids$ards_gwas_primary$local_column_map
cm_chr <- if (is.null(cm)) "" else as.character(cm)[1]
if (!nzchar(cm_chr) || startsWith(cm_chr, "UNSET")) {
  stop("Outcome column map is unset. Specify beta/OR, se, p, effect_allele, ",
       "other_allele, eaf, chr, pos, SNPs explicitly in central_config.yaml.")
}
outcome_file <- cfg$data_ids$ards_gwas_primary$local_file
stopifnot(file.exists(outcome_file))
outcome_raw <- fread(outcome_file)
# TODO(data): apply the explicit column map, then format_data() with
#   type = "outcome", snps / beta / se / p / effect_allele / other_allele / eaf / chr / pos
#   and retain genome build + ancestry fields for harmonisation.

# ---- 3. Primary analysis: single cis-instrument Wald ratio -----------------
# For each verified protein ID: extract cis instruments (clump as pre-specified),
# harmonise against the outcome, then Wald ratio (or mr() with method = "Wald ratio").
# Multi-IV sensitivity (IVW / Cochran Q / MR-Egger / weighted median / MR-PRESSO /
# LOO) is run ONLY for proteins with >= cfg$thresholds$mr_min_iv_for_ivw instruments;
# the size of that subset MUST be reported explicitly, not silently dropped.
mr_rows <- list()
for (eid in exposure_ids) {
  exp_dat <- ieugwasr::extract_instruments(eid)     # concrete, verified ID only
  # TODO(data): harmonise -> TwoSampleMR::harmonise_data()
  # TODO(data): mr() with Wald ratio primary; multi-IV methods gated on n_iv >= 3
  # TODO(data): append list(protein = eid, n_iv = ..., beta, se, p, ci_low, ci_high,
  #             method, q_p, egger_int_p, mrpresso_outlier, in_multi_iv_subset)
}
# mr <- rbindlist(mr_rows); fwrite(mr, "layer1/mr_pqtl_ards.tsv", sep = "\t")

# ---- 4. Power: minimum detectable OR for the REAL design -------------------
# Use mRnd / TwoSampleMR power utilities with the true 716 cases and the ACTUAL
# usable instrument count (incl. R^2 / variance explained). Report the detectable
# effect-size LOWER BOUND, not a promise of a positive result.
# TODO(power): fwrite(power_table, "layer1/mr_power.tsv", sep = "\t")

# ---- 5. Colocalisation: candidate LOCI only ---------------------------------
# eqtl-a-ENSG* IDs for the pre-specified H1 anchor gene list; NEVER a genome-wide
# cis/trans set. Report PP.H0-H4 with the coloc priors used.
# TODO(data): fwrite(coloc_table, "layer1/coloc_eqtl_ards.tsv", sep = "\t")

# ---- 6. Multiple testing: ONE pre-registered primary rule ------------------
# BH-FDR over the pre-specified primary protein set; all-protein scan is labelled
# exploratory (BH-FDR), Bonferroni reported as sensitivity only. See config$thresholds.
# NO result is filtered by significance before being written to the artifact.

message("layer1/01_mr_pqtl_ards.R: JWT + ID registry gated. Data-dependent TODOs remain; ",
        "run config/opengwas_verify.py and fill the outcome column map first.")
