#!/usr/bin/env Rscript
# decode_coloc_abf.R
# ---------------------------------------------------------------------------
# Colocalisation (coloc.abf) for 9 cis regions: deCODE pQTL (trait 1, quant)
# vs ARDS GCST90700332 (trait 2, cc).
#
# The coloc package is NOT installable in this sandbox (CRAN index unreachable,
# no Rtools). We therefore implement the coloc.abf math VERBATIM from the
# published source (chr1swallace/coloc R/claudia.R, master), i.e.:
#
#   approx.bf.estimates(z, V, type, sdY=1):
#     sd.prior = 0.15*sdY  if type=="quant"
#                0.2       if type=="cc"
#     r  = sd.prior^2 / (sd.prior^2 + V)
#     lABF = 0.5 * ( log(1-r) + r * z^2 )        [NATURAL log]
#   with z = beta/sqrt(V), V = varbeta = SE^2.
#
#   logsum(x)  = max(x) + log(sum(exp(x-max(x))))
#   logdiff(x,y) = m + log(exp(x-m) - exp(y-m)),  m = max(x,y)
#
#   combine.abf(l1, l2, p1, p2, p12):
#     lsum  = l1 + l2
#     lH0   = 0
#     lH1   = log(p1) + logsum(l1)
#     lH2   = log(p2) + logsum(l2)
#     lH3   = log(p1) + log(p2) + logdiff(logsum(l1)+logsum(l2), logsum(lsum))
#     lH4   = log(p12) + logsum(lsum)
#     pp    = exp(all - logsum(all))
#
# Defaults (coloc.abf): p1=1e-4, p2=1e-4, p12=1e-5.
#
# INPUT : layer1/decode_coloc_regions.tsv (full cis regional +/-1Mb SNP set,
#         both traits, allele-harmonised; built by decode_coloc_region.py)
# OUTPUT: layer1/decode_coloc.tsv            (primary PP.H0..H4 + SNP.PP.H4)
#         layer1/decode_coloc_sensitivity.tsv (prior grid)
#
# USAGE: Rscript config/decode_coloc_abf.R [ROOT]
# ---------------------------------------------------------------------------

suppressPackageStartupMessages({ library(data.table) })

argv <- commandArgs(trailingOnly = TRUE)
ROOT <- if (length(argv) >= 1) argv[1] else getwd()
IN   <- file.path(ROOT, "layer1", "decode_coloc_regions.tsv")
OUT  <- file.path(ROOT, "layer1", "decode_coloc.tsv")
OUTS <- file.path(ROOT, "layer1", "decode_coloc_sensitivity.tsv")

# ---- verbatim coloc helpers ----
logsum <- function(x) {
  my.max <- max(x)
  my.max + log(sum(exp(x - my.max)))
}
logdiff <- function(x, y) {
  my.max <- max(x, y)
  my.max + log(exp(x - my.max) - exp(y - my.max))
}
approx_bf <- function(beta, varbeta, type, sdY = 1) {
  sd.prior <- if (type == "quant") 0.15 * sdY else 0.2
  V <- varbeta
  z <- beta / sqrt(V)
  r <- sd.prior^2 / (sd.prior^2 + V)
  0.5 * (log(1 - r) + r * z^2)
}
combine_abf <- function(l1, l2, p1 = 1e-4, p2 = 1e-4, p12 = 1e-5) {
  lsum <- l1 + l2
  lH0 <- 0
  lH1 <- log(p1) + logsum(l1)
  lH2 <- log(p2) + logsum(l2)
  lH3 <- log(p1) + log(p2) + logdiff(logsum(l1) + logsum(l2), logsum(lsum))
  lH4 <- log(p12) + logsum(lsum)
  all <- c(lH0, lH1, lH2, lH3, lH4)
  exp(all - logsum(all))
}

reg <- fread(IN)
cat(sprintf("[load] %s : %d rows, %d genes\n", IN, nrow(reg), uniqueN(reg$gene)))

# sdY = 1: deCODE Ferkingstad 2021 betas are in SD units of the
# rank-inverse-normal-transformed protein level. Documented assumption.
SDY <- 1

primary <- list()
sens <- list()
genes <- sort(unique(reg$gene))

for (g in genes) {
  d <- reg[gene == g]
  n <- nrow(d)
  # per-SNP lABF (natural log)
  l1 <- approx_bf(d$beta_exp, d$varbeta_exp, "quant", SDY)  # pQTL
  l2 <- approx_bf(d$beta_out, d$varbeta_out, "cc")          # ARDS
  pp <- combine_abf(l1, l2)                                 # default priors

  # SNP.PP.H4: posterior that each SNP is THE shared causal variant | H4
  lsum <- l1 + l2
  snp.pp <- exp(lsum - logsum(lsum))
  top <- which.max(snp.pp)

  primary[[length(primary) + 1]] <- data.table(
    gene = g, n_snp = n,
    PP_H0 = pp[1], PP_H1 = pp[2], PP_H2 = pp[3], PP_H3 = pp[4], PP_H4 = pp[5],
    top_snp = d$rsid[top], top_snp_PP_H4 = snp.pp[top],
    sum_lABF_trait1 = logsum(l1), sum_lABF_trait2 = logsum(l2),
    max_lABF_trait1 = max(l1), max_lABF_trait2 = max(l2))

  # prior-sensitivity grid (analogous to coloc::sensitivity)
  for (p12 in c(1e-6, 1e-5, 1e-4, 1e-3)) {
    for (p1 in c(1e-5, 1e-4, 1e-3)) {
      q <- combine_abf(l1, l2, p1 = p1, p2 = p1, p12 = p12)
      sens[[length(sens) + 1]] <- data.table(
        gene = g, p1 = p1, p2 = p1, p12 = p12, PP_H4 = q[5], PP_H3 = q[4])
    }
  }
  cat(sprintf("  %-8s n=%5d  PP.H0=%.3g PP.H1=%.3g PP.H2=%.3g PP.H3=%.3g PP.H4=%.3g  top=%s\n",
              g, n, pp[1], pp[2], pp[3], pp[4], pp[5], d$rsid[top]))
}

dt <- rbindlist(primary)
fwrite(dt, OUT, sep = "\t")
cat(sprintf("\n[write] %s (%d rows)\n", OUT, nrow(dt)))
sd <- rbindlist(sens)
fwrite(sd, OUTS, sep = "\t")
cat(sprintf("[write] %s (%d rows)\n", OUTS, nrow(sd)))
cat("\nDONE.\n")
