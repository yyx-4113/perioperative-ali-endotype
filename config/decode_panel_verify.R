#!/usr/bin/env Rscript
# decode_panel_verify.R
# ---------------------------------------------------------------------------
# Independent verification (user audit discipline: "独立重算至少一处关键统计量").
# Recomputes panel MR estimates with the VALIDATED MendelianRandomization
# package, deliberately NOT reusing the Python estimator, then compares with
# the artifacts produced by config/decode_mr_panel.py.
#
# 1) ENPP2 x CRP  : IVW fixed b/se/p/Q/Q_p vs decode_mr_panel_estimates.tsv
# 2) ENPP2 x PLT  : full robustness panel (IVW fixed/random, MR-Egger,
#                   weighted median, heterogeneity) for the replicated hit.
#
# USAGE: Rscript config/decode_panel_verify.R <ROOT>
#   ROOT should be an ASCII path on this Windows R-4.4.3 build (R cannot
#   fread() a UTF-8 Chinese path here); pass C:/Users/Administrator/pa.
# ---------------------------------------------------------------------------
args <- commandArgs(trailingOnly = TRUE)
ROOT <- if (length(args) >= 1) args[1] else "."
L1 <- file.path(ROOT, "layer1")
suppressPackageStartupMessages(library(MendelianRandomization))

a <- read.delim(file.path(L1, "decode_mr_panel_associations.tsv"))
e <- read.delim(file.path(L1, "decode_mr_panel_estimates.tsv"))
r <- read.delim(file.path(L1, "decode_mr_replication.tsv"))

getset <- function(oid, gene = "ENPP2") {
  s <- subset(a, gene == gene & outcome_id == oid & harmonised == "TRUE")
  for (v in c("beta_exp", "se_exp", "beta_out_harmonised", "se_out"))
    s[[v]] <- as.numeric(s[[v]])
  s
}

cat("=== 1) INDEPENDENT IVW CROSS-CHECK: ENPP2 x CRP ===\n")
s <- getset("ebi-a-GCST90018950")
d <- mr_input(bx = s$beta_exp, bxse = s$se_exp,
              by = s$beta_out_harmonised, byse = s$se_out, snps = s$rsid)
f <- mr_ivw(d, model = "fixed")
p <- subset(e, gene == "ENPP2" & outcome_id == "ebi-a-GCST90018950")
cat(sprintf("  R   n=%d b=%.6f se=%.6f p=%.6g Q=%.6f Q_p=%.6g\n",
            nrow(s), f@Estimate, f@StdError, f@Pvalue,
            f@Heter.Stat[1], f@Heter.Stat[2]))
cat(sprintf("  Py  n=%s b=%.6f se=%.6f p=%.6g Q=%.6f Q_p=%.6g\n",
            p$n_iv, as.numeric(p$b), as.numeric(p$se), as.numeric(p$p),
            as.numeric(p$Q), as.numeric(p$Q_p)))
cat(sprintf("  max abs diff = %.3g\n",
            max(abs(c(f@Estimate, f@StdError, f@Pvalue, f@Heter.Stat[1],
                      f@Heter.Stat[2]) -
                    c(as.numeric(p$b), as.numeric(p$se), as.numeric(p$p),
                      as.numeric(p$Q), as.numeric(p$Q_p))))))

cat("\n=== 2) ROBUSTNESS: ENPP2 x Platelet_count ===\n")
s2 <- getset("ebi-a-GCST90028999")
d2 <- mr_input(bx = s2$beta_exp, bxse = s2$se_exp,
               by = s2$beta_out_harmonised, byse = s2$se_out, snps = s2$rsid)
fx <- mr_ivw(d2, model = "fixed"); rd <- mr_ivw(d2, model = "random")
eg <- mr_egger(d2); md <- mr_median(d2)
cat(sprintf("  IVW_fixed   b=% .6f se=%.6f p=%.4g  Q=%.3f Q_p=%.4g\n",
            fx@Estimate, fx@StdError, fx@Pvalue, fx@Heter.Stat[1], fx@Heter.Stat[2]))
cat(sprintf("  IVW_random  b=% .6f se=%.6f p=%.4g\n",
            rd@Estimate, rd@StdError, rd@Pvalue))
cat(sprintf("  MR_Egger    b=% .6f se=%.6f p=%.4g intercept=%.5f (p=%.4g)\n",
            eg@Estimate, eg@StdError.Est, eg@Pvalue.Est,
            eg@Intercept, eg@Pvalue.Int))
cat(sprintf("  Wt_median   b=% .6f se=%.6f p=%.4g\n",
            md@Estimate, md@StdError, md@Pvalue))
cat(sprintf("  per-SNP Wald: %s\n",
            paste(sprintf("%s=%.4f", s2$rsid,
                          s2$beta_out_harmonised / s2$beta_exp), collapse = " ")))
rp <- subset(r, gene == "ENPP2" & outcome_label == "Platelet_repl")
cat(sprintf("  REPLICATION: b=%s se=%s p=%s Q_p=%s n_iv=%s source=%s\n",
            rp$b, rp$se, rp$p, rp$Q_p, rp$n_iv, rp$source_status))
cat("\nDONE.\n")
