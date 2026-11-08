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

# git-tracking check.
# 2026-11-08 fix (ROADMAP section 7.9): the old code ran
#   git ls-files --error-unmatch MANIFEST
# ONCE (i.e. only asked whether MANIFEST itself is tracked) and then assigned
# that single boolean to EVERY row via `res[, git_tracked := tracked]`. That
# made all 170 report rows read TRUE even when two listed artifacts were
# .gitignore'd and absent from the index -- a false green. Release correctness
# requires each LISTED ARTIFACT to be tracked, because a fresh checkout (and
# release.yml's committed-vs-regenerated diff) only sees tracked files.
# Resolve the whole index once and check per file.
git_ls <- tryCatch(
  suppressWarnings(system2("git", "ls-files", stdout = TRUE, stderr = TRUE)),
  error = function(e) character()
)
git_available <- !inherits(git_ls, "try-error") &&
                 is.null(attr(git_ls, "status")) && length(git_ls) > 0L
tracked_files <- if (git_available) as.character(git_ls) else character()
is_manifest_tracked <- git_available && ("MANIFEST" %in% tracked_files)

if (!git_available) {
  cat("Gate E: git index NOT readable (not a git work tree). Per-file git ",
      "tracking is UNVERIFIABLE here; do NOT claim 'reproducible via MANIFEST'.\n")
} else if (!is_manifest_tracked) {
  cat("Gate E: MANIFEST itself is NOT git-tracked. Do NOT claim ",
      "'reproducible via MANIFEST' until it is committed and tagged.\n")
} else {
  cat("Gate E: MANIFEST is git-tracked; verifying every listed artifact ",
      "against the git index.\n")
}
res[, manifest_tracked := is_manifest_tracked]
res[, git_tracked := if (git_available) file %chin% tracked_files else NA]

fwrite(res, "gates/gate_e_report.tsv", sep = "\t")

if (any(!res$exists)) {
  stop("Gate E FAILED: missing artifacts: ", paste(res[exists == FALSE, file], collapse = ", "))
}
if (any(!res$match)) {
  stop("Gate E FAILED: SHA-256 mismatch for: ", paste(res[match == FALSE, file], collapse = ", "))
}
if (git_available && any(!res$git_tracked)) {
  stop("Gate E FAILED: MANIFEST lists ", sum(!res$git_tracked),
       " file(s) that are NOT git-tracked: ",
       paste(res[git_tracked == FALSE, file], collapse = ", "),
       ". A fresh checkout / release.yml diff would fail; do NOT claim reproducibility.")
}
if (!git_available || !is_manifest_tracked) {
  cat("Gate E: PASS on hashes, but git-tracked reproducibility is NOT yet claimable.\n")
} else {
  cat("Gate E: PASS — every listed artifact independently re-hashed, matched, ",
      "and confirmed git-tracked. Report -> gates/gate_e_report.tsv\n")
}
