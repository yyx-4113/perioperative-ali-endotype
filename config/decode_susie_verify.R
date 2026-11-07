#!/usr/bin/env Rscript
# config/decode_susie_verify.R
# ---------------------------------------------------------------------------
# INDEPENDENT verification of the SuSiE coloc combine.abf step.
#
# What is verified (and what is NOT):
#   * config/decode_susie_coloc.py writes the exact per-SNP log-BF vectors for
#     every credible-set pair to layer1/decode_susie_lbf.tsv.
#   * Here we re-run the OFFICIAL coloc v5.2.3 combine.abf (sourced verbatim
#     from config/coloc_official_combine.R = chr1swallace/coloc R/claudia.R)
#     on those vectors and compare PP.H0..H4 with our Python artifact.
#   * This is a genuine cross-language / cross-implementation check of the
#     combine.abf step. It does NOT certify that our SuSiE IBSS, null_weight,
#     fixed tau2, or CS construction equals susieR/coloc.susie. Those explicit
#     deviations are documented in W0_PROBE_RESULTS section 14.
#   * It also verifies the SUBSTANTIVE evidence behind the strongest H4: that
#     the two credible sets in the best H4 pair actually share an rsid.
#
# Output: layer1/decode_susie_verify.tsv  (per-pair diffs + evidence check)
# USAGE : Rscript config/decode_susie_verify.R <ROOT>
# ---------------------------------------------------------------------------
suppressPackageStartupMessages(library(data.table))

args <- commandArgs(trailingOnly = TRUE)
ROOT <- if (length(args) >= 1) args[1] else getwd()
src <- file.path(ROOT, "config", "coloc_official_combine.R")
lbf_path <- file.path(ROOT, "layer1", "decode_susie_lbf.tsv")
pp_path <- file.path(ROOT, "layer1", "decode_susie_coloc.tsv")
sig_path <- file.path(ROOT, "layer1", "decode_susie_signals.tsv")
for (f in c(src, lbf_path, pp_path, sig_path))
  if (!file.exists(f)) stop("decode_susie_verify: missing ", f)
source(src)

d <- fread(lbf_path, sep = "\t")
p <- fread(pp_path, sep = "\t")
out <- list()
maxdiff <- 0
for (i in seq_len(nrow(d))) {
  l1 <- as.numeric(strsplit(d$lbf_pQTL[i], ",", fixed = TRUE)[[1]])
  l2 <- as.numeric(strsplit(d$lbf_outcome[i], ",", fixed = TRUE)[[1]])
  if (length(l1) != d$n_snp[i] || length(l2) != d$n_snp[i])
    stop("decode_susie_verify: lbf vector length mismatch at row ", i)
  off <- as.numeric(combine.abf(l1, l2, d$p1[i], d$p2[i], d$p12[i],
                                quiet = TRUE))
  j <- which(p$gene == d$gene[i] &
             p$outcome_label == d$outcome_label[i] &
             p$cs_i == d$cs_i[i] & p$cs_j == d$cs_j[i])
  if (length(j) != 1)
    stop("decode_susie_verify: cannot match Python PP row for lbf row ", i)
  py <- as.numeric(c(p$PP_H0[j], p$PP_H1[j], p$PP_H2[j],
                     p$PP_H3[j], p$PP_H4[j]))
  dif <- abs(off - py)
  if (any(!is.finite(dif))) stop("decode_susie_verify: non-finite diff at row ", i)
  maxdiff <- max(maxdiff, max(dif))
  out[[i]] <- data.table(
    gene = d$gene[i], outcome_label = d$outcome_label[i],
    cs_i = d$cs_i[i], cs_j = d$cs_j[i], n_snp = d$n_snp[i],
    PP_H4_official_coloc = off[5], PP_H4_python = py[5],
    max_abs_diff_all5 = max(dif),
    check = "official_combine.abf_vs_python")
}
res <- rbindlist(out)

# ---- substantive check: do the best-H4 credible sets SHARE a variant? ----
sig <- fread(sig_path, sep = "\t")
best <- p[which.max(p$PP_H4)]
cs <- function(tr, idx) {
  r <- sig[gene == best$gene & outcome_label == best$outcome_label &
           trait == tr & effect_index == idx & retained_signal == TRUE]
  if (!nrow(r)) return(character())
  unique(unlist(strsplit(r$cs_rsids[1], ",", fixed = TRUE)))
}
a <- cs("pQTL", best$cs_i)
b <- cs("outcome", best$cs_j)
shared <- intersect(a, b)
res <- rbind(res, data.table(
  gene = best$gene, outcome_label = best$outcome_label,
  cs_i = best$cs_i, cs_j = best$cs_j,
  n_snp = length(a) + length(b),
  PP_H4_official_coloc = as.numeric(best$PP_H4),
  PP_H4_python = as.numeric(best$PP_H4),
  max_abs_diff_all5 = 0,
  check = paste0("shared_variant_evidence: n_shared=", length(shared),
                 " rsids=", paste(shared, collapse = "|"))),
  fill = TRUE)

fwrite(res, file.path(ROOT, "layer1", "decode_susie_verify.tsv"), sep = "\t")
cat(sprintf("decode_susie_verify: %d CS pairs re-computed with OFFICIAL coloc combine.abf\n",
            nrow(out)))
cat(sprintf("decode_susie_verify: max |official - python| over 5 PP = %.3g\n", maxdiff))
cat(sprintf("decode_susie_verify: best H4 pair = %s x %s CS%d/CS%d PP.H4=%.6g; shared rsids = %s\n",
            best$gene, best$outcome_label, best$cs_i, best$cs_j,
            as.numeric(best$PP_H4),
            if (length(shared)) paste(shared, collapse = ",") else "NONE"))
if (maxdiff > 1e-9) stop("decode_susie_verify FAILED: combine.abf mismatch")
if (!length(shared))
  warning("decode_susie_verify: best H4 pair has NO shared rsid between CS; ",
          "do not call this a shared causal variant")
cat("decode_susie_verify: PASS -> layer1/decode_susie_verify.tsv\n")
