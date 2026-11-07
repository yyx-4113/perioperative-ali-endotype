#!/usr/bin/env Rscript
# Verify the hand-reproduced SuSiE / coloc.susie results against the REAL
# CRAN coloc 5.2.3 + susieR 0.14.2 packages installed by
# config/install_coloc_susie.R.
#
#   A. official coloc:::combine.abf  vs  layer1/decode_susie_coloc.tsv (38 CS pairs)
#   B. official coloc.susie          vs  SuSiE-style CXCL8 H4 = 0.963915
#
# Usage
#   Rscript config/verify_official_coloc_susie.R C:/Users/Administrator/pa \
#           C:/Users/Administrator/w0_rlib

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 1) stop("usage: verify_official_coloc_susie.R <root> [env-dir]")
root <- args[1]
envdir <- if (length(args) >= 2) args[2] else "C:/Users/Administrator/w0_rlib"
.libPaths(c(file.path(envdir, "lib"), .libPaths()))
suppressPackageStartupMessages({ library(coloc); library(susieR); library(data.table) })
L1 <- file.path(root, "layer1")
cat("[verify] coloc ", as.character(packageVersion("coloc")),
    " / susieR ", as.character(packageVersion("susieR")), "\n", sep = "")

###############################################################################
# A. official combine.abf vs Python SuSiE-style posterior probabilities
###############################################################################
combine <- get("combine.abf", asNamespace("coloc"))
lbf <- fread(file.path(L1, "decode_susie_lbf.tsv"))
pp <- fread(file.path(L1, "decode_susie_coloc.tsv"))
key <- c("gene", "outcome_label", "outcome_id", "cs_i", "cs_j")
setkeyv(pp, key)
rows <- vector("list", nrow(lbf))
for (i in seq_len(nrow(lbf))) {
  r <- lbf[i]
  l1 <- as.numeric(strsplit(r$lbf_pQTL, ",", fixed = TRUE)[[1]])
  l2 <- as.numeric(strsplit(r$lbf_outcome, ",", fixed = TRUE)[[1]])
  o <- as.numeric(combine(l1, l2, p1 = r$p1, p2 = r$p2, p12 = r$p12, quiet = TRUE))
  m <- pp[.(r$gene, r$outcome_label, r$outcome_id, r$cs_i, r$cs_j)]
  if (nrow(m) != 1) stop("cannot join CS pair at row ", i)
  mine <- as.numeric(m[, .(PP_H0, PP_H1, PP_H2, PP_H3, PP_H4)])
  rows[[i]] <- data.table(
    gene = r$gene, outcome_label = r$outcome_label,
    cs_i = r$cs_i, cs_j = r$cs_j, n_snp = r$n_snp,
    PP_H4_official = o[5], PP_H4_python = mine[5],
    max_abs_diff_all5 = max(abs(o - mine)))
}
va <- rbindlist(rows)
fwrite(va, file.path(L1, "coloc_susie_official_verify.tsv"), sep = "\t")
maxdiff <- max(va$max_abs_diff_all5)
maxh4diff <- max(abs(va$PP_H4_official - va$PP_H4_python))
cat("[verify] A: official combine.abf vs python, ", nrow(va), " CS pairs\n", sep = "")
cat("[verify] A: max |diff| over PP.H0..H4 = ", format(maxdiff, digits = 6),
    " ; max |diff| over PP.H4 = ", format(maxh4diff, digits = 6), "\n", sep = "")
if (maxdiff > 1e-9) stop("A FAILED: combine.abf mismatch")
cat("[verify] A: PASS\n")

###############################################################################
# B. official coloc.susie on CXCL8 x Neutrophil_count (the H4 claim)
###############################################################################
prefix <- file.path(L1, "official_susie_CXCL8")
d <- fread(paste0(prefix, "_data.tsv"))
p <- nrow(d)
raw <- readBin(paste0(prefix, "_LD.bin"), what = "double", n = p * p)
if (length(raw) != p * p) stop("LD.bin truncated: ", length(raw), " vs ", p * p)
LD <- matrix(raw, nrow = p, byrow = TRUE)
dimnames(LD) <- list(d$snp, d$snp)
cat("[verify] B: p=", p, " diag=[", format(min(diag(LD)), digits = 8), ",",
    format(max(diag(LD)), digits = 8), "] N1=", d$n1[1], " N2=", d$n2[1], "\n", sep = "")

mk <- function(b, v, N) list(beta = b, varbeta = v, LD = LD, snp = d$snp,
                            N = N, type = "quant", sdY = 1)
susie.args <- list(L = 10, coverage = 0.95, max_iter = 100)
runsusie <- get("runsusie", asNamespace("coloc"))
cat("[verify] B: running official runsusie on pQTL ...\n")
s1 <- do.call(runsusie, c(list(d = mk(d$beta1, d$varbeta1, d$n1[1]), suffix = 1), susie.args))
cat("[verify] B: running official runsusie on outcome ...\n")
s2 <- do.call(runsusie, c(list(d = mk(d$beta2, d$varbeta2, d$n2[1]), suffix = 2), susie.args))
ncs1 <- length(s1$sets$cs)
ncs2 <- length(s2$sets$cs)
cat("[verify] B: credible sets  pQTL=", ncs1, "  outcome=", ncs2,
    "  (SuSiE-style reimplementation: 2 / 9)\n", sep = "")

res <- coloc::coloc.susie(s1, s2, p1 = 1e-4, p2 = 1e-4, p12 = 5e-6)
if (is.null(res) || is.null(res$summary)) stop("coloc.susie returned nothing")
sm <- as.data.table(res$summary)
fwrite(sm, file.path(L1, "coloc_susie_official_cxcl8.tsv"), sep = "\t")
h4col <- "PP.H4.abf"
if (!(h4col %in% names(sm))) stop("missing ", h4col, " in coloc.susie summary: ",
                                  paste(names(sm), collapse = ","))
h4 <- as.numeric(sm[[h4col]])
best <- which.max(h4)
cat("[verify] B: ", nrow(sm), " CS pairs; official max PP.H4.abf = ",
    format(h4[best], digits = 8), "\n", sep = "")
cat("[verify] B: best pair hit1=", as.character(sm$hit1[best]),
    " hit2=", as.character(sm$hit2[best]), "\n", sep = "")

style <- fread(file.path(L1, "decode_susie_summary.tsv"))
sty <- style[gene == "CXCL8" & grepl("Neutrophil", outcome_label)]
sty_h4 <- if (nrow(sty) > 0) as.numeric(sty[1]$PP_H4_susie_max) else NA_real_
cmp <- data.table(
  check = c("official_coloc_version", "official_susieR_version",
            "official_n_CS_pQTL", "official_n_CS_outcome",
            "official_max_PP_H4", "susie_style_max_PP_H4",
            "abs_difference", "official_best_hit1", "official_best_hit2",
            "verdict"),
  value = c(as.character(packageVersion("coloc")), as.character(packageVersion("susieR")),
            as.character(ncs1), as.character(ncs2),
            format(h4[best], digits = 10), format(sty_h4, digits = 10),
            format(abs(h4[best] - sty_h4), digits = 6),
            as.character(sm$hit1[best]), as.character(sm$hit2[best]),
            if (is.na(sty_h4)) "NO_STYLE_REFERENCE"
            else if (h4[best] >= 0.5 && sty_h4 >= 0.5) "H4_CONFIRMED_by_official_coloc_susie"
            else if (h4[best] < 0.5 && sty_h4 >= 0.5) "H4_NOT_CONFIRMED_revision_required"
            else "NO_H4_IN_EITHER"))
###############################################################################
# C. pair-level alignment + credible-set intersection evidence
###############################################################################
# Official idx1/idx2 are 1-based cs_index values; the Python artifact uses
# 0-based effect indices. Align by (idx-1) and require the top hits to agree.
off <- sm[, .(idx1, idx2, hit1, hit2, PP.H3.abf, PP.H4.abf)]
off[, `:=`(cs_i = idx1 - 1L, cs_j = idx2 - 1L)]
styall <- pp[gene == "CXCL8" & grepl("Neutrophil", outcome_label),
             .(cs_i, cs_j, PP_H3, PP_H4, hit1_s = hit1, hit2_s = hit2)]
pair <- merge(off, styall, by = c("cs_i", "cs_j"))
pair[, `:=`(diff_H4 = PP.H4.abf - PP_H4,
            hit1_match = hit1 == hit1_s, hit2_match = hit2 == hit2_s)]
setorder(pair, -PP.H4.abf)
fwrite(pair, file.path(L1, "coloc_susie_official_pairdiff.tsv"), sep = "\t")
cat("[verify] C: aligned ", nrow(pair), "/", nrow(sm),
    " CS pairs; max |diff_H4| = ", format(max(abs(pair$diff_H4)), digits = 6),
    "; hit1 all match = ", all(pair$hit1_match),
    "; hit2 all match = ", all(pair$hit2_match), "\n", sep = "")
if (nrow(pair) != nrow(sm)) stop("C FAILED: CS-pair alignment incomplete")
if (!all(pair$hit1_match) || !all(pair$hit2_match)) stop("C FAILED: hit mismatch")

# Dump official credible sets and check whether the best H4 pair shares a SNP.
norm_snp <- function(x) {
  s <- as.character(x)
  ii <- suppressWarnings(as.integer(s))
  if (!anyNA(ii) && all(ii >= 1L) && all(ii <= p)) d$snp[ii] else s
}
cs1 <- lapply(s1$sets$cs, norm_snp)
cs2 <- lapply(s2$sets$cs, norm_snp)
csdump <- rbindlist(c(
  lapply(seq_along(cs1), function(i) data.table(
    trait = "pQTL", cs_index = s1$sets$cs_index[i], size = length(cs1[[i]]),
    snps = paste(cs1[[i]], collapse = ","))),
  lapply(seq_along(cs2), function(i) data.table(
    trait = "outcome", cs_index = s2$sets$cs_index[i], size = length(cs2[[i]]),
    snps = paste(cs2[[i]], collapse = ",")))))
fwrite(csdump, file.path(L1, "coloc_susie_official_cs.tsv"), sep = "\t")
bi <- which(s1$sets$cs_index == sm$idx1[best])
bj <- which(s2$sets$cs_index == sm$idx2[best])
shared <- if (length(bi) == 1 && length(bj) == 1) intersect(cs1[[bi]], cs2[[bj]]) else character(0)
cat("[verify] C: official best pair CS sizes = ",
    if (length(bi)) length(cs1[[bi]]) else NA, " / ",
    if (length(bj)) length(cs2[[bj]]) else NA,
    "; shared SNPs = ", if (length(shared)) paste(shared, collapse = ",") else "NONE", "\n", sep = "")
cmp <- rbind(cmp, data.table(
  check = c("aligned_CS_pairs", "max_abs_diff_H4_pair",
            "official_best_pair_shared_snps", "official_best_pair_intersection_size"),
  value = c(as.character(nrow(pair)), format(max(abs(pair$diff_H4)), digits = 6),
            if (length(shared)) paste(shared, collapse = ",") else "NONE",
            as.character(length(shared)))))
fwrite(cmp, file.path(L1, "coloc_susie_official_vs_style.tsv"), sep = "\t")
cat("\n[verify] official vs SuSiE-style comparison\n")
print(cmp)
cat("[verify] DONE\n")
