#!/usr/bin/env Rscript
# Install a REAL coloc / susieR environment into a project-local library.
#
# Why this exists
# ---------------
# W0 (2026-11-06) hand-reproduced SuSiE / coloc.susie maths because the R
# packages "could not be installed". Re-probe 2026-11-07: CRAN mirrors reachable
# from Python, CRAN Windows binary zips for R 4.4 (ucrt) need NO compiler.
# The zips are fetched by config/fetch_coloc_susie_bins.py into .rlib_pkgs/.
#
# Isolation: everything goes into a REAL ASCII directory, NEVER into the
# user's base library D:/apps/R/R-4.4.3/library.
#
# WINDOWS PATH TRAP (found 2026-11-07): C:/Users/Administrator/pa is a junction
# to a Chinese-named directory. R's .libPaths() calls normalizePath(), resolves
# the junction back to D:/<Chinese>/..., and package lookup then fails globally
# (digest 0.6.39 is installed yet requireNamespace("digest") returns FALSE).
# Hence <env-dir> must NOT be inside the junction. Only the env record is
# written back into the project via the (unnormalized) ASCII root string.
#
# Usage
#   "/c/Program Files/R/R-4.4.3/bin/Rscript.exe" \
#       config/install_coloc_susie.R C:/Users/Administrator/pa \
#       C:/Users/Administrator/w0_rlib

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1) stop("usage: install_coloc_susie.R <ASCII project root> [env-dir]")
root <- args[1]
envdir <- if (length(args) >= 2) args[2] else "C:/Users/Administrator/w0_rlib"
lib <- file.path(envdir, "lib")
pkgdir <- file.path(envdir, "pkgs")
dir.create(lib, recursive = TRUE, showWarnings = FALSE)
.libPaths(c(lib, .libPaths()))

cat("[install] R            : ", R.version.string, "\n", sep = "")
cat("[install] base library : ", .libPaths()[2], "\n", sep = "")
cat("[install] target library: ", lib, "\n", sep = "")

# ---- 1. verify downloaded zips against SHA256SUMS (no silent corruption) ----
sumfile <- file.path(pkgdir, "SHA256SUMS")
if (!file.exists(sumfile)) stop("missing ", sumfile, " - run fetch_coloc_susie_bins.py first")
sums <- readLines(sumfile, warn = FALSE)
sums <- sums[nzchar(sums)]
if (!requireNamespace("digest", quietly = TRUE)) stop("digest package required for sha256 check")
for (ln in sums) {
  f <- strsplit(trimws(ln), "\\s+")[[1]]
  path <- file.path(pkgdir, f[2])
  if (!file.exists(path)) stop("missing zip: ", path)
  got <- digest::digest(path, algo = "sha256", file = TRUE)
  if (!identical(got, f[1])) stop("SHA256 MISMATCH for ", f[2], ": ", got)
}
cat("[install] SHA256       : ", length(sums), "/", length(sums), " zips OK\n", sep = "")

# ---- 2. install in dependency-topological order, skip already-installed ----
ORDER <- c("mixsqp", "reshape", "viridis", "susieR", "coloc")
for (p in ORDER) {
  inst <- rownames(installed.packages())
  if (p %in% inst) {
    cat("[install] skip      ", sprintf("%-10s", p),
        " already present v", as.character(installed.packages()[p, "Version"]), "\n", sep = "")
    next
  }
  hits <- Sys.glob(file.path(pkgdir, paste0(p, "_*.zip")))
  if (length(hits) != 1) stop("expected exactly one zip for ", p, ", got ", length(hits))
  cat("[install] installing ", sprintf("%-10s", p), basename(hits), " ... ", sep = "")
  install.packages(hits, repos = NULL, type = "binary", lib = lib, quiet = TRUE)
  ok <- p %in% rownames(installed.packages())
  cat(if (ok) "OK\n" else "FAILED\n")
  if (!ok) stop("installation failed for ", p)
}

# ---- 3. real functional checks (not just "package loads") ----
stopifnot(requireNamespace("susieR", lib.loc = lib, quietly = TRUE))
stopifnot(requireNamespace("coloc", lib.loc = lib, quietly = TRUE))
suppressPackageStartupMessages({ library(susieR); library(coloc) })
exports <- getNamespaceExports("coloc")
checks <- list(
  coloc_susie_exported = "coloc.susie" %in% exports,
  coloc_abf_exported   = "coloc.abf" %in% exports,
  coloc_bf_bf_exported = "coloc.bf_bf" %in% exports,
  runsusie_present     = exists("runsusie", envir = asNamespace("coloc"), inherits = FALSE),
  combine_abf_present  = exists("combine.abf", envir = asNamespace("coloc"), inherits = FALSE),
  susie_rss_exported   = "susie_rss" %in% getNamespaceExports("susieR"),
  susie_get_cs         = "susie_get_cs" %in% getNamespaceExports("susieR")
)
cat("\n[install] functional checks\n")
for (nm in names(checks)) cat(sprintf("  %-24s %s\n", nm, if (isTRUE(checks[[nm]])) "OK" else "MISSING"))
if (!all(unlist(checks))) stop("real coloc.susie environment NOT functional")

# ---- 4. smoke test: real coloc.abf on a tiny synthetic dataset ----
set.seed(1)
d1 <- list(beta = c(0.1, 0.4, -0.2), varbeta = rep(0.01, 3),
           snp = paste0("s", 1:3), type = "quant", N = 1000, sdY = 1)
d2 <- list(beta = c(0.12, 0.35, -0.18), varbeta = rep(0.01, 3),
           snp = paste0("s", 1:3), type = "quant", N = 1000, sdY = 1)
ab <- coloc.abf(dataset1 = d1, dataset2 = d2)
# NOTE: summary[1] is "nsnps", not a posterior probability. Select by name.
pp <- ab$summary[paste0("PP.H", 0:4, ".abf")]
if (anyNA(pp) || length(pp) != 5) stop("unexpected coloc.abf summary names: ",
                                       paste(names(ab$summary), collapse = ","))
smoke <- sum(as.numeric(pp))
cat("\n[install] coloc.abf smoke: sum(PP.H0..H4) = ", format(smoke, digits = 12),
    " (expect 1)\n", sep = "")
if (abs(smoke - 1) > 1e-8) stop("coloc.abf smoke test failed")

# ---- 5. auditable environment record ----
out <- file.path(root, "layer1", "coloc_susie_env.tsv")
rec <- data.frame(
  check = c("R_version", "platform", "library_path", "coloc_version", "susieR_version",
            "install_source", "compiler_required", "zips_sha256_verified",
            names(checks), "coloc_abf_smoke_sum_PP"),
  value = c(R.version.string, R.version$platform, lib,
            as.character(packageVersion("coloc")), as.character(packageVersion("susieR")),
            "CRAN Windows binary / bin/windows/contrib/4.4", "NO",
            paste0(length(sums), "/", length(sums)),
            vapply(checks, function(x) if (isTRUE(x)) "OK" else "MISSING", ""),
            format(smoke, digits = 12))
)
dir.create(dirname(out), showWarnings = FALSE, recursive = TRUE)
utils::write.table(rec, out, sep = "\t", quote = FALSE, row.names = FALSE)
cat("[install] env record   : ", out, "\n", sep = "")
cat("[install] RESULT       : PASS - real coloc.susie environment available\n")
