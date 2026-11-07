# ---------------------------------------------------------------------------
# Independent R verification of the post-amendment primary-family corrections.
#
# Uses base R p.adjust(method = "BH") -- a DIFFERENT implementation from the
# Python bh_adjust() in config/recompute_primary_family_correction.py -- and
# re-reads p values from the ORIGINAL source artifacts, so this checks both
# the arithmetic AND that no p value was silently altered.
#
# USAGE (from project root):
#   Rscript config/verify_amended_family_correction.R
# OUTPUT: layer1/mr_primary_amended_family_rcheck.tsv
# ---------------------------------------------------------------------------
options(stringsAsFactors = FALSE)

cor  <- read.delim("layer1/mr_primary_amended_family_correction.tsv", check.names = FALSE)
base <- read.delim("layer1/mr_pqtl_ards.tsv", check.names = FALSE)
stri <- read.delim("layer1/mr_primary_strict_wald.tsv", check.names = FALSE)
summ <- read.delim("layer1/mr_primary_amended_family_summary.tsv", check.names = FALSE)

out <- list()
for (tn in unique(cor$track)) {
  d <- cor[cor$track == tn, ]
  src <- if (tn == "amended_ivw_primary") base else stri
  p_from_source <- src$p[match(d$protein, src$protein)]
  if (anyNA(p_from_source))
    stop("RCHECK FAILED: missing source p for track ", tn)
  max_p_diff <- max(abs(as.numeric(d$p) - as.numeric(p_from_source)))
  if (max_p_diff > 1e-14)
    stop("RCHECK FAILED: p values differ from the source artifact in ", tn)

  p <- as.numeric(d$p)
  r_bh  <- p.adjust(p, method = "BH")            # independent implementation
  r_bo  <- pmin(1, p * length(p))
  py_bh <- as.numeric(d$p_fdr_amended)
  py_bo <- as.numeric(d$p_bonferroni_amended)

  out[[tn]] <- data.frame(
    track = tn,
    protein = d$protein,
    n_family = length(p),
    p = d$p,
    r_bh = sprintf("%.17g", r_bh),
    python_bh = sprintf("%.17g", py_bh),
    abs_diff_bh = sprintf("%.3g", abs(r_bh - py_bh)),
    r_bonferroni = sprintf("%.17g", r_bo),
    python_bonferroni = sprintf("%.17g", py_bo),
    abs_diff_bonferroni = sprintf("%.3g", abs(r_bo - py_bo)),
    p_source_artifact = if (tn == "amended_ivw_primary")
      "layer1/mr_pqtl_ards.tsv" else "layer1/mr_primary_strict_wald.tsv",
    max_abs_p_diff_vs_source = sprintf("%.3g", max_p_diff),
    status = if (max(abs(r_bh - py_bh), abs(r_bo - py_bo)) < 1e-12)
      "PASS" else "FAIL"
  )
}
res <- do.call(rbind, out)
write.table(res, "layer1/mr_primary_amended_family_rcheck.tsv", sep = "\t",
            quote = FALSE, row.names = FALSE)

# Family-level independent cross-check against the Python summary.
for (i in seq_len(nrow(summ))) {
  s <- summ[i, ]
  d <- cor[cor$track == s$track, ]
  p <- as.numeric(d$p)
  q <- p.adjust(p, method = "BH")
  bo <- pmin(1, p * length(p))
  if (abs(min(q) - as.numeric(s$min_bh_q_amended)) > 1e-12 ||
      abs(min(bo) - as.numeric(s$min_bonferroni_amended)) > 1e-12)
    stop("RCHECK FAILED: family summary mismatch for ", s$track)
  if (!identical(s$any_p_below_0_05, if (min(p) < 0.05) "YES" else "NO"))
    stop("RCHECK FAILED: significance flag mismatch for ", s$track)
}

if (any(res$status != "PASS"))
  stop("RCHECK FAILED: see layer1/mr_primary_amended_family_rcheck.tsv")
cat(sprintf("RCHECK PASS: %d rows / %d tracks, max |R BH - Python BH| = %.3g, max |R Bonf - Python Bonf| = %.3g\n", nrow(res), length(out), max(as.numeric(res$abs_diff_bh)), max(as.numeric(res$abs_diff_bonferroni))))
