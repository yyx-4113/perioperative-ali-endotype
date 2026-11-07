# gates/gate_e_repro.R
# Protocol: PROTOCOL.md section 9 — Gate E (reproducibility / audit)
#
# Review M9 fixes (2026-11-06):
#   * ACTUALLY recompute SHA-256 for every listed artifact and compare with
#     MANIFEST (the old script only called file.exists()).
#   * Parse MANIFEST with a regex that tolerates (and reports) the legacy
#     '*filename' binary marker instead of silently treating files as missing.
#   * Check whether MANIFEST itself is git-tracked; if not, state explicitly
#     that "reproducible via MANIFEST" CANNOT yet be claimed.
#   * Expected values come from MANIFEST (the authoritative artifact), never
#     from hardcoded strings; observed values are computed independently.
# Output: gates/gate_e_report.tsv (audit artifact).

suppressPackageStartupMessages(library(data.table))

MANIFEST <- "MANIFEST"
if (!file.exists(MANIFEST)) stop("Gate E FAILED: MANIFEST missing — reproducibility cannot be claimed.")

sha256_file <- function(f) {
  if (requireNamespace("digest", quietly = TRUE)) {
    return(tolower(digest::digest(file = f, algo = "sha256")))
  }
  # dependency-free fallbacks (Git Bash / Linux / macOS / Windows certutil)
  out <- tryCatch(suppressWarnings(system2("sha256sum", shQuote(f), stdout = TRUE)),
                  error = function(e) character())
  if (length(out) && grepl("[0-9a-fA-F]{64}", out[1])) {
    return(tolower(sub("^\\s*\\*?([0-9a-fA-F]{64}).*$", "\\1", out[1])))
  }
  out <- tryCatch(suppressWarnings(system2("openssl", c("dgst", "-sha256", shQuote(f)), stdout = TRUE)),
                  error = function(e) character())
  if (length(out) && grepl("[0-9a-fA-F]{64}", out[1])) {
    return(tolower(sub("^.*= ?\\*?([0-9a-fA-F]{64}).*$", "\\1", out[1])))
  }
  stop("Gate E FAILED: no SHA-256 implementation available. Install R package 'digest' ",
       "or ensure sha256sum / openssl is on PATH.")
}

lines <- readLines(MANIFEST, warn = FALSE)
lines <- lines[nzchar(trimws(lines))]
pat <- "^\\s*\\*?([0-9a-fA-F]{64})\\s+\\*?(.+?)\\s*$"
ok <- grepl(pat, lines)
if (!all(ok)) {
  stop("Gate E FAILED: unparseable MANIFEST line(s): ", paste(lines[!ok], collapse = " | "))
}
expected <- tolower(sub(pat, "\\1", lines))
files <- sub(pat, "\\2", lines)
legacy_star <- grepl("^\\s*\\*", lines)
if (any(legacy_star)) {
  warning("Gate E: ", sum(legacy_star), " legacy '*' binary marker(s) found in MANIFEST. ",
          "Regenerate with scripts/make_manifest.sh (star-free format).")
}

res <- data.table(file = files, expected_sha256 = expected)
res[, exists := file.exists(file)]
res[, observed_sha256 := NA_character_]
for (i in which(res$exists)) res$observed_sha256[i] <- sha256_file(res$file[i])
res[, match := !is.na(observed_sha256) & observed_sha256 == expected_sha256]

cat(sprintf("Gate E: MANIFEST rows = %d | present = %d | hash-verified = %d\n",
            nrow(res), res[exists == TRUE, .N], res[match == TRUE, .N]))

# git-tracking check (informational while repository status is 'planned')
tracked <- tryCatch({
  o <- suppressWarnings(system2("git", c("ls-files", "--error-unmatch", "MANIFEST"),
                                stdout = TRUE, stderr = TRUE))
  !inherits(o, "try-error") && is.null(attr(o, "status")) && length(o) > 0
}, error = function(e) FALSE)
if (!tracked) {
  cat("Gate E: MANIFEST is NOT git-tracked (repository not yet created). ",
      "Do NOT claim 'reproducible via MANIFEST' until it is committed and tagged.\n")
} else {
  cat("Gate E: MANIFEST is git-tracked.\n")
}
res[, git_tracked := tracked]

fwrite(res, "gates/gate_e_report.tsv", sep = "\t")

if (any(!res$exists)) {
  stop("Gate E FAILED: missing artifacts: ", paste(res[exists == FALSE, file], collapse = ", "))
}
if (any(!res$match)) {
  stop("Gate E FAILED: SHA-256 mismatch for: ", paste(res[match == FALSE, file], collapse = ", "))
}
cat("Gate E: PASS — every listed artifact independently re-hashed and matched. ",
    "Report -> gates/gate_e_report.tsv\n")
