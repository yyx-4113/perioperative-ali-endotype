# gates/gate_b_mr_quality.R
# Protocol: PROTOCOL.md section 9 — Gate B (causal-inference quality)
#
# TIGHTENED 2026-11-07 (see PROTOCOL_AMENDMENT_2026-11-07.md section 5).
# Previous implementation had two independent defects:
#   (1) an exact-string blacklist ["IVW","MR Egger","Weighted median","MR-PRESSO"]
#       that could never match the actual labels IVW_fixed / MR_Egger /
#       Weighted_median / MR_PRESSO;
#   (2) it only checked "single-IV proteins must not use multi-IV methods" and
#       NEVER checked the section 9 clause "primary == registered primary method",
#       so n_iv>=3 rows were entirely outside its field of view.
#
# Current implementation:
#   * the method contract is read from config/central_config.yaml
#     (thresholds.mr_primary_method_contract) — the SINGLE source of truth.
#     No method name, expected method, or threshold is hardcoded in this file.
#   * detection is FAMILY-BASED via the contract's regex, not string equality.
#   * EVERY row is checked: method x n_iv x analysis_role must agree with the
#     contract-derived expectation.
#   * significance is NEVER a pass condition.
#
# Output: gates/gate_b_report.tsv (written BEFORE any stop(), so a FAILED run
# still leaves an auditable report).
# ---------------------------------------------------------------------------

suppressPackageStartupMessages(library(data.table))

CFG <- "config/central_config.yaml"
ART <- "layer1/mr_pqtl_ards.tsv"
COLOC <- "layer1/coloc_eqtl_ards.tsv"

source("config/read_config.R")
cfg <- read_project_config(CFG)
min_iv <- if (!is.null(cfg)) as.integer(cfg$thresholds$mr_min_iv_for_ivw) else NA_integer_
pp4 <- if (!is.null(cfg)) as.numeric(cfg$thresholds$coloc_pp_h4) else NA_real_
ct <- cfg$thresholds$mr_primary_method_contract

if (is.na(min_iv) || is.na(pp4)) {
  stop("Gate B FAILED: could not derive mr_min_iv_for_ivw / coloc_pp_h4 from config (never hardcode).")
}
ct_fields <- c("single_iv_method", "multi_iv_method", "exploratory_iv_method",
               "exploratory_iv_role", "exploratory_role_label", "primary_role_label",
               "multi_iv_family_regex")
if (is.null(ct) || any(!ct_fields %in% names(ct))) {
  stop("Gate B FAILED: mr_primary_method_contract missing from config or incomplete: ",
       paste(setdiff(ct_fields, names(ct)), collapse = ", "))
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

# ---- role: absent column -> every row treated as PRIMARY (pre-amendment view) --
if ("analysis_role" %in% names(d)) {
  role <- toupper(trimws(as.character(d$analysis_role)))
  role[is.na(role) | !nzchar(role)] <- ct$primary_role_label
  role_source <- "artifact column"
} else {
  role <- rep(ct$primary_role_label, nrow(d))
  role_source <- "ABSENT -> all PRIMARY"
}
valid_roles <- c(ct$primary_role_label, ct$exploratory_role_label)
bad_role_values <- which(!role %in% valid_roles)
if (length(bad_role_values)) {
  issues <- c(issues, sprintf("unknown analysis_role values: %s",
                              paste(unique(role[bad_role_values]), collapse = ", ")))
}

# ---- contract-derived expectations (never hardcoded) ------------------------
n <- d$n_iv
expected_method <- ifelse(n >= min_iv, ct$multi_iv_method,
                   ifelse(n == 1, ct$single_iv_method, ct$exploratory_iv_method))
expected_role <- ifelse(n >= min_iv | n == 1, ct$primary_role_label,
                        ct$exploratory_iv_role)
is_multi <- grepl(ct$multi_iv_family_regex, d$method)

bad_method <- which(role == ct$primary_role_label & d$method != expected_method)
if (length(bad_method)) {
  issues <- c(issues, sprintf("primary method contract violation (%d rows): %s",
    length(bad_method),
    paste(sprintf("%s[n_iv=%d] method=%s expected=%s",
                  d$protein[bad_method], n[bad_method],
                  d$method[bad_method], expected_method[bad_method]),
          collapse = "; ")))
}
bad_role <- which(role != expected_role)
if (length(bad_role)) {
  issues <- c(issues, sprintf("analysis_role contract violation (%d rows): %s",
    length(bad_role),
    paste(sprintf("%s[n_iv=%d] role=%s expected=%s",
                  d$protein[bad_role], n[bad_role], role[bad_role],
                  expected_role[bad_role]), collapse = "; ")))
}
# Family-based check: multi-IV estimator below min_iv is forbidden unless the
# contract explicitly demotes that row to EXPLORATORY_ONLY.
bad_below <- which(n < min_iv & is_multi & expected_role == ct$primary_role_label)
if (length(bad_below)) {
  issues <- c(issues, sprintf("multi-IV method applied below min_iv=%d without exploratory demotion: %s",
    min_iv, paste(d$protein[bad_below], collapse = ", ")))
}

# ---- multi-IV subset sensitivity columns ------------------------------------
multi <- d[n_iv >= min_iv]
if (nrow(multi)) {
  qcols <- c("q_p", "egger_int_p", "mrpresso_outlier")
  absent <- setdiff(qcols, names(d))
  if (length(absent)) issues <- c(issues, paste0("multi-IV subset lacks sensitivity columns: ",
                                                 paste(absent, collapse = ", ")))
}
single <- d[n_iv < min_iv]

# ---- coloc artifact ----------------------------------------------------------
coloc_state <- "present"
if (file.exists(COLOC)) {
  cc <- fread(COLOC)
  if (!"PP.H4" %in% names(cc)) issues <- c(issues, "coloc artifact lacks PP.H4")
  if (!"priors" %in% names(cc)) issues <- c(issues, "coloc artifact does not record the priors used")
} else {
  coloc_state <- "pending"
  cat("Gate B: coloc artifact not yet produced (informational, not a pass).\n")
}

report <- data.table(
  check = c("n_iv", "effect_size_ci", "multi_iv_sensitivity", "single_iv_methods",
            "primary_method_contract", "method_family_detection", "analysis_role",
            "coloc", "significance_gate"),
  value = c(sum(!is.na(d$n_iv)),
            sum(complete.cases(d[, .(beta, se, p, ci_low, ci_high)])),
            nrow(multi), nrow(single),
            sum(d$method == expected_method & role == expected_role),
            sum(is_multi),
            role_source,
            coloc_state,
            "NOT APPLICABLE — significance is never a gate condition"),
  note = c("all proteins", "complete rows",
           sprintf("subset eligible for IVW/Q/Egger/PRESSO (min_iv=%d)", min_iv),
           "rows below min_iv",
           sprintf("contract: 1->%s, >=%d->%s, 2..%d->%s (all from config)",
                   ct$single_iv_method, min_iv, ct$multi_iv_method,
                   min_iv - 1, ct$exploratory_iv_method),
           "regex-derived multi-IV family, not an exact-string blacklist",
           sprintf("PRIMARY / %s; %s", ct$exploratory_role_label, role_source),
           sprintf("PP.H4 threshold %s from config (never a pass condition)", pp4),
           "review F5"))
fwrite(report, "gates/gate_b_report.tsv", sep = "\t")

if (length(issues)) stop("Gate B FAILED:\n  - ", paste(issues, collapse = "\n  - "))
cat(sprintf("Gate B: PASS — %d proteins, %d in the multi-IV subset (>= %d), %d below. ",
            nrow(d), nrow(multi), min_iv, nrow(single)),
    sprintf("Contract: 1->%s, >=%d->%s, 2..%d->%s (%s). ",
            ct$single_iv_method, min_iv, ct$multi_iv_method,
            min_iv - 1, ct$exploratory_iv_method, role_source),
    "Report -> gates/gate_b_report.tsv\n", sep = "")
