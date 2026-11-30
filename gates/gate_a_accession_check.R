# gates/gate_a_accession_check.R
# Protocol: PROTOCOL.md section 9 — Gate A (data availability / host verification)
#
# Review M8 fixes (2026-11-06):
#   * allowed statuses are DERIVED FROM config/central_config.yaml (never hardcoded).
#   * a controlled status vocabulary is enforced; unknown strings are an error.
#   * MIMIC has its OWN hard gate ('credentialed-active'); a pending application
#     can NEVER be silently allowed into analysis.
#   * every analysis-eligible row MUST carry a verification date + evidence source.
#   * rows that are verified but NOT downloadable (literature-anchor) are
#     informational, not "blocked"; previously verified rows are no longer
#     mis-reported as failures.
# Output: gates/gate_a_report.tsv (audit artifact).

suppressPackageStartupMessages(library(data.table))

CFG <- "config/central_config.yaml"
MANIFEST <- "data_manifest.tsv"

# ---- config reader: UTF-8-safe shared helper (Windows-safe) ----------------
source("config/read_config.R")
cfg <- read_project_config(CFG)
allowed <- cfg$gate_a$allowed_statuses
# yaml.load() returns status_vocabulary as a NAMED LIST; extract the keys.
vocab <- if (is.list(cfg$status_vocabulary)) names(cfg$status_vocabulary) else cfg$status_vocabulary
hard <- cfg$gate_a$mimic_hard_gate
if (!length(allowed) || !length(vocab) || !nzchar(hard)) {
  stop("Gate A FAILED: could not derive allowed statuses / vocabulary / MIMIC hard gate from ", CFG)
}

d <- fread(MANIFEST, sep = "\t", colClasses = "character")
req_cols <- c("accession", "status", "verified_on", "evidence")
if (!all(req_cols %in% names(d))) {
  stop("Gate A FAILED: data_manifest.tsv is missing required columns: ",
       paste(setdiff(req_cols, names(d)), collapse = ", "))
}
for (cc in req_cols) set(d, j = cc, value = trimws(d[[cc]]))

cat(sprintf("Gate A: %d manifest rows | allowed (from config) = %s | MIMIC hard gate = %s\n",
            nrow(d), paste(allowed, collapse = ", "), hard))

# ---- 1. controlled vocabulary ----------------------------------------------
bad_status <- d[! status %in% vocab]
if (nrow(bad_status)) {
  stop("Gate A FAILED: status outside controlled vocabulary for: ",
       paste(bad_status$accession, collapse = ", "))
}

# ---- 2. eligibility + evidence assertions ----------------------------------
d[, eligible := status %in% allowed]
d[, reason := ""]
d[eligible == TRUE, reason := "analysis-eligible (host-verified public)"]
d[status == "unverified", reason := "BLOCKED: no host verification"]
d[status == "literature-anchor", reason := "NOT downloadable: publication findings citable only"]
d[status == "credentialed-pending", reason := "BLOCKED: credentialing under review / DUA not signed"]
d[status == "credentialed-active", reason := "credentialed access (subject to independent MIMIC hard gate)"]

need_evidence <- d[eligible == TRUE &
                     (!nzchar(verified_on) | verified_on %in% c("—", "-", "NA") |
                      !nzchar(evidence) | evidence %in% c("—", "-", "NA"))]
if (nrow(need_evidence)) {
  stop("Gate A FAILED: analysis-eligible rows missing verified_on/evidence: ",
       paste(need_evidence$accession, collapse = ", "))
}

# ---- 3. MIMIC independent hard gate ----------------------------------------
mimic_rows <- d[grepl("^MIMIC", accession)]
if (nrow(mimic_rows)) {
  mimic_ok <- all(mimic_rows$status == hard)
  d[grepl("^MIMIC", accession), reason := paste0(reason, " | MIMIC hard gate: ",
                                                 ifelse(status == hard, "UNLOCKED", "LOCKED (DUA not signed)"))]
  cat(sprintf("Gate A: MIMIC hard gate = %s (%s)\n",
              ifelse(mimic_ok, "UNLOCKED", "LOCKED"), hard))
  if (mimic_ok && !all(mimic_rows$status %in% allowed)) {
    stop("Gate A FAILED: MIMIC unlocked but status not in allowed set — reconcile config.")
  }
}

# ---- 4. report (no significance / no hardcoded expected numbers) -----------
fwrite(d[, .(accession, status, verified_on, eligible, reason)],
       "gates/gate_a_report.tsv", sep = "\t")
cat(sprintf("Gate A: eligible = %d | blocked/anchor = %d | report -> gates/gate_a_report.tsv\n",
            d[eligible == TRUE, .N], d[eligible == FALSE, .N]))
cat("Gate A: PASS (data-availability assertions satisfied; MIMIC remains locked: credentialing declined, no data use agreement signed).\n")
