# DRAFT 2026-11-08 — independent R verification of the derived numbers.
# Uses base R p.adjust() (a DIFFERENT implementation from the Python step-up
# in draft/config/recompute_derived_numbers.py) so agreement is not circular.
# Run from the project root: Rscript draft/config/verify_derived_numbers.R
# If the project path contains non-ASCII characters, set W0_ROOT to an ASCII
# junction pointing at the same directory (fread cannot open UTF-8 paths on
# this Windows build).
suppressPackageStartupMessages(library(data.table))
ROOT <- Sys.getenv("W0_ROOT", unset = getwd())
if (!dir.exists(file.path(ROOT, "layer1"))) stop("Run from the project root.")

rd <- function(f) fread(file.path(ROOT, f), sep = "\t", colClasses = "character")

mr   <- rd("layer1/mr_pqtl_ards.tsv")
pan  <- rd("layer1/decode_mr_panel_estimates.tsv")
rep  <- rd("layer1/decode_mr_replication.tsv")
summ <- rd("layer1/mr_primary_amended_family_summary.tsv")
fam  <- rd("draft/layer1/derived_family_bonferroni_reconciliation.tsv")
panD <- rd("draft/layer1/derived_panel_multiplicity.tsv")
repD <- rd("draft/layer1/derived_replication_audit.tsv")

checks <- list()
add <- function(label, r, python, n) {
  r <- as.numeric(r); python <- as.numeric(python)
  stopifnot(length(r) == length(python))
  d <- max(abs(r - python), na.rm = TRUE)
  checks[[length(checks) + 1L]] <<- data.table(
    check = label, n_values = length(r), correction_n = n,
    max_abs_diff = sprintf("%.3g", d),
    status = if (d < 1e-12) "PASS" else "FAIL")
}

# --- 8-protein / 7-protein family ---
p8 <- as.numeric(mr$p)
add("family_BH_8",     p.adjust(p8, "BH"),         fam$p_fdr_recomputed_8, 8)
add("family_Bonf_8",   p.adjust(p8, "bonferroni"), fam$p_bonferroni_recomputed_8, 8)
p7 <- as.numeric(mr$p[mr$analysis_role == "PRIMARY"])
add("family_Bonf_7",   p.adjust(p7, "bonferroni"),
    fam$p_bonferroni_recomputed_7[fam$in_amended_7_family == "YES"], 7)
checks[[length(checks) + 1L]] <- data.table(
  check = "family_BH_7_min_vs_summary", n_values = 1L, correction_n = 7,
  max_abs_diff = sprintf("%.3g", abs(min(p.adjust(p7, "BH")) -
                                      as.numeric(summ$min_bh_q_amended[1]))),
  status = if (abs(min(p.adjust(p7, "BH")) -
                   as.numeric(summ$min_bh_q_amended[1])) < 1e-12) "PASS" else "FAIL")

# --- 112-test panel (m = 112, 109 tested) ---
pan_tested  <- pan[!is.na(p) & p != ""]
panD_tested <- panD[!is.na(p) & p != ""]
pp <- as.numeric(pan_tested$p)
add("panel_BH_112",   p.adjust(pp, "BH", n = 112),         panD_tested$p_BH112_recomputed, 112)
add("panel_Bonf_112", p.adjust(pp, "bonferroni", n = 112), panD_tested$p_Bonf112_recomputed, 112)

# --- 64-test replication (m = 64, 55 tested) ---
rep_tested  <- rep[!is.na(p) & p != ""]
repD_tested <- repD[!is.na(p) & p != ""]
rp <- as.numeric(rep_tested$p)
rbh <- p.adjust(rp, "BH", n = 64)
add("replication_BH_64", rbh, repD_tested$p_BH64_RECOMPUTED, 64)

# --- stored p_BH64 MUST now reproduce R BH(64) after the 2026-11-09 repair ---
# Before the repair this check asserted mism > 0 ("BUG_CONFIRMED", 40/55 rows).
# config/decode_mr_replication.py now writes bh[i] by original index and
# config/repair_replication_bh64.py rebuilt only the p_BH64 column from p.
# Equality is judged with the six-significant-digit formatting tolerance used
# by the artifact ("%.6g"); a hard 1e-12 tolerance would falsely fail on the
# 4.8e-07 absolute rounding difference.
stored <- suppressWarnings(as.numeric(rep_tested$p_BH64))
mism <- sum(abs(stored - rbh) > pmax(1e-12, 1e-5 * rbh), na.rm = TRUE)
checks[[length(checks) + 1L]] <- data.table(
  check = "stored_p_BH64_matches_R_BH64_after_repair", n_values = length(rp),
  correction_n = 64,
  max_abs_diff = sprintf("%.3g", max(abs(stored - rbh), na.rm = TRUE)),
  status = if (mism == 0) "PASS" else "FAIL")

out <- rbindlist(checks)
fwrite(out, file.path(ROOT, "draft/layer1/derived_numbers_rcheck.tsv"), sep = "\t")
print(out)
cat(sprintf("\nRCHECK: %d/%d PASS, %d FAIL, stored-column mismatches = %d\n",
            sum(out$status == "PASS"), nrow(out),
            sum(out$status == "FAIL"), mism))
if (any(out$status == "FAIL")) stop("RCHECK FAILED: Python/R disagreement")
