# gates/gate_b_mr_quality.R
# Protocol: PROTOCOL.md section 9 — Gate B (causal-inference quality)
#
# Design (review F2/F5/G1): the PRIMARY Layer 1 analysis is a single cis-instrument
# Wald ratio (Sun 2018 prot-a has <1 instrument per protein on average). Multi-IV
# methods are therefore SENSITIVITY ANALYSES restricted to the n_iv >= 3 subset,
# not a filter that silently deletes most proteins. Significance is NEVER a
# pass condition.
# Output: gates/gate_b_report.tsv (audit artifact).

suppressPackageStartupMessages(library(data.table))

CFG <- "config/central_config.yaml"
ART <- "layer1/mr_pqtl_ards.tsv"
COLOC <- "layer1/coloc_eqtl_ards.tsv"

source("config/read_config.R")
cfg <- read_project_config(CFG)
min_iv <- if (!is.null(cfg)) as.integer(cfg$thresholds$mr_min_iv_for_ivw) else NA_integer_
pp4 <- if (!is.null(cfg)) as.numeric(cfg$thresholds$coloc_pp_h4) else NA_real_
if (is.na(min_iv) || is.na(pp4)) {
  stop("Gate B FAILED: could not derive mr_min_iv_for_ivw / coloc_pp_h4 from config (never hardcode).")
}

if (!file.exists(ART)) {
  cat("Gate B: NOT RUN — ", ART, " does not exist yet. ",
      "This is NOT a pass. Run layer1/01_mr_pqtl_ards.R after the W0 IV-count probe.\n", sep = "")
  quit(status = 0)
}

d <- fread(ART)
needed <- c("protein", "n_iv", "beta", "se", "p", "ci_low", "ci_high", "method")
miss <- setdiff(needed, names(d))
if (length(miss)) stop("Gate B FAILED: missing required columns: ", paste(miss, collapse = ", "))

issues <- character()
if (anyNA(d$n_iv) || any(d$n_iv < 1)) issues <- c(issues, "non-positive / missing n_iv")
if (anyNA(d[, .(beta, se, p, ci_low, ci_high)])) issues <- c(issues, "missing effect size / CI / p")

multi <- d[n_iv >= min_iv]
if (nrow(multi)) {
  qcols <- c("q_p", "egger_int_p", "mrpresso_outlier")
  absent <- setdiff(qcols, names(d))
  if (length(absent)) issues <- c(issues, paste0("multi-IV subset lacks sensitivity columns: ",
                                                 paste(absent, collapse = ", ")))
}
single <- d[n_iv < min_iv]
if (nrow(single)) {
  bad <- single[method %in% c("IVW", "MR Egger", "Weighted median", "MR-PRESSO")]
  if (nrow(bad)) issues <- c(issues, "multi-IV method applied to a single-instrument protein")
}

if (file.exists(COLOC)) {
  cc <- fread(COLOC)
  if (!"PP.H4" %in% names(cc)) issues <- c(issues, "coloc artifact lacks PP.H4")
  if (!"priors" %in% names(cc)) issues <- c(issues, "coloc artifact does not record the priors used")
} else {
  cat("Gate B: coloc artifact not yet produced (informational, not a pass).\n")
}

report <- data.table(check = c("n_iv", "effect_size_ci", "multi_iv_sensitivity",
                               "single_iv_methods", "coloc", "significance_gate"),
                     value = c(sum(!is.na(d$n_iv)), sum(complete.cases(d[, .(beta, se, p, ci_low, ci_high)])),
                               nrow(multi), nrow(single),
                               ifelse(file.exists(COLOC), "present", "pending"), "NOT APPLICABLE — significance is never a gate condition"),
                     note = c("all proteins", "complete rows", "subset eligible for IVW/Q/Egger/PRESSO",
                              "primary Wald-ratio proteins", "PP.H4 threshold from config", "review F5"))
fwrite(report, "gates/gate_b_report.tsv", sep = "\t")

if (length(issues)) stop("Gate B FAILED:\n  - ", paste(issues, collapse = "\n  - "))
cat(sprintf("Gate B: PASS — %d proteins, %d in the multi-IV subset (>= %d), %d single-cis primary. ",
            nrow(d), nrow(multi), min_iv, nrow(single)),
    "Report -> gates/gate_b_report.tsv\n", sep = "")
