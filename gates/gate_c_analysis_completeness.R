# gates/gate_c_analysis_completeness.R
# Protocol: PROTOCOL.md section 9 — Gate C (ANALYSIS COMPLETENESS, NOT "positive backbone")
#
# Review F5 fix (2026-11-06): the old Gate C made "contains significant results"
# a PASS CONDITION. That is an outcome-driven gate and conflicts with the
# pre-registration neutrality declared in PROTOCOL section 0.16. This gate now
# asserts ONLY that the analysis was fully executed, that ALL results (positive,
# null, or negative) were written to artifacts, and that effect sizes / 95% CI /
# power / multiple-testing correction are reported regardless of direction.
#
# "Actively design an independent, adequately powered analysis" (user discipline:
# consecutive all-negative results must not end in a null conclusion) is a DESIGN
# requirement, NOT a pre-set conclusion. It is checked at the W0 power probe,
# never here.
# Output: gates/gate_c_report.tsv.

suppressPackageStartupMessages(library(data.table))

inv <- fread("config/artifact_inventory.tsv")
man <- fread("data_manifest.tsv", sep = "\t", colClasses = "character")
mimic_unlocked <- man[grepl("^MIMIC", accession), any(status == "credentialed-active")]

check <- inv[required_when == "always" | (required_when == "post-DUA" & mimic_unlocked)]
# date-stamped verification artifact: accept any matching file
check[artifact == "config/gwas_metadata_YYYYMMDD.csv", present :=
        length(list.files("config", pattern = "^gwas_metadata_[0-9]{8}\\.csv$")) > 0]
check[artifact != "config/gwas_metadata_YYYYMMDD.csv", present := file.exists(artifact)]
check[is.na(present), present := FALSE]

cat(sprintf("Gate C: MIMIC unlocked = %s | required artifacts = %d | present = %d\n",
            mimic_unlocked, nrow(check), check[present == TRUE, .N]))
check[, note := ifelse(present, "OK", "NOT YET PRODUCED")]
check[, significance_required := "NO — significance is NEVER a pass condition (review F5)"]
fwrite(check, "gates/gate_c_report.tsv", sep = "\t")

if (any(!check$present)) {
  cat("Gate C: NOT YET COMPLETE — missing: ",
      paste(check[present == FALSE, artifact], collapse = ", "), "\n", sep = "")
  cat("This is a completeness status, not a scientific result. Do NOT treat as pass/fail of any hypothesis.\n")
  quit(status = 0)
}

# Complementary neutrality assertions once Layer 1 artifacts exist.
mr <- "layer1/mr_pqtl_ards.tsv"
if (file.exists(mr)) {
  d <- fread(mr)
  for (cc in c("beta", "se", "p", "ci_low", "ci_high", "n_iv")) {
    if (!cc %in% names(d)) stop("Gate C FAILED: ", mr, " missing column ", cc)
  }
  if (anyNA(d$p)) stop("Gate C FAILED: null/NA p-values — ALL results must be written, regardless of direction.")
  if (!file.exists("layer1/mr_power.tsv")) {
    stop("Gate C FAILED: power artifact missing — the detectable effect-size lower bound must be reported.")
  }
  cat("Gate C: all MR results retained (positive AND null), effect sizes/CI/power reported.\n")
}
cat("Gate C: PASS — analysis fully executed and completely reported. ",
    "Report -> gates/gate_c_report.tsv\n")
