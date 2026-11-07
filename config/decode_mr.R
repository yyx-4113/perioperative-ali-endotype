#!/usr/bin/env Rscript
# decode_mr.R
# ---------------------------------------------------------------------------
# Stage W0 -> actual MR estimation for the 8 MR-eligible proteins.
#
# INPUTS (produced by earlier stages, all local/reproducible):
#   layer1/decode_cis_instruments_harmonised.tsv  (per-instrument, direction-harmonised)
#   layer1/decode_cis_clumped.tsv                 (19 independent LD-clumped leads)
#
# MR design (per protein):
#   * Instruments = the gene's LD-clumped INDEPENDENT leads (removes LD dependence).
#   * Exposure    = deCODE pQTL, beta_exposure_harmonised (effect per 1 SD protein),
#                   aligned to the outcome's effect allele by decode_harmonise.py.
#   * Outcome     = ARDS (GCST90700332, Guillen-Guio 2025; 716 cases / 4399 controls,
#                   N=5115), beta_outcome = ln-OR per allele.
#   * IVW (fixed & random), MR-Egger (slope + intercept), weighted median via the
#     VALIDATED MendelianRandomization package (local, S4 result objects, no network).
#   * Manual MR-PRESSO-style distortion test + global test for genes with >=3 leads.
#
# Colocalisation is a SEPARATE stage: config/decode_coloc_region.py builds the
# full cis-regional SNP set (both traits, no p-value ascertainment) and
# config/decode_coloc_abf.R implements coloc.abf verbatim. Do NOT run coloc on
# the clumped instrument set alone (that is an ascertainment bias).
#
# OUTPUT: layer1/decode_mr_estimates.tsv
#
# USAGE: Rscript config/decode_mr.R [ROOT]
#   ROOT optional; pass an ASCII path when the real project path has non-ASCII
#   characters (R on this Windows build cannot fread a UTF-8 Chinese path).
# ---------------------------------------------------------------------------

suppressPackageStartupMessages({
  library(data.table)
  library(MendelianRandomization)
})

argv <- commandArgs(trailingOnly = TRUE)
ROOT <- if (length(argv) >= 1) argv[1] else getwd()
HARM   <- file.path(ROOT, "layer1", "decode_cis_instruments_harmonised.tsv")
CLUMP  <- file.path(ROOT, "layer1", "decode_cis_clumped.tsv")
OUT_MR  <- file.path(ROOT, "layer1", "decode_mr_estimates.tsv")

cat(sprintf("[load] harmonised: %s\n", HARM))
harm <- fread(HARM)
cat(sprintf("[load] clumped   : %s\n", CLUMP))
clump <- fread(CLUMP)

harm[, harmonised := as.logical(harmonised)]
H <- harm[harmonised == TRUE]   # 1966 harmonised instruments

# safe S4 slot accessor (hasSlot is not exported in R 4.4.3's methods namespace)
sl <- function(o, nm) tryCatch(methods::slot(o, nm), error = function(e) NA)

# ---------------------------------------------------------------------------
# 1) MR ESTIMATION (per gene, instruments = clumped leads of that gene)
# ---------------------------------------------------------------------------
mr_rows <- list()
genes <- sort(unique(clump$gene))

add_row <- function(g, method, k, b, se, p,
                    Q = NA, Qp = NA, int = NA, intp = NA,
                    presso_b = NA, presso_se = NA, presso_p = NA, outliers = "") {
  mr_rows[[length(mr_rows) + 1]] <<- data.table(
    gene = g, method = method, n_iv = k,
    b = b, se = se, z = b / se, p = p,
    OR = exp(b), OR_lo = exp(b - 1.96 * se), OR_hi = exp(b + 1.96 * se),
    Q = Q, Q_p = Qp, egger_intercept = int, egger_intercept_p = intp,
    mr_presso_b = presso_b, mr_presso_se = presso_se, mr_presso_p = presso_p,
    mr_presso_outliers = outliers)
}

for (g in genes) {
  rs <- clump[gene == g]$rsid
  sub <- H[rsid %in% rs]
  k <- nrow(sub)
  if (k == 0) next

  bx   <- sub$beta_exposure_harmonised
  bxse <- sub$se_exposure
  by   <- sub$beta_outcome
  byse <- sub$se_outcome
  snp  <- sub$rsid

  # ---- Wald (single-SNP genes) ----
  if (k == 1) {
    b <- by / bx; se <- byse / abs(bx)
    z <- b / se; p <- 2 * pnorm(abs(z), lower.tail = FALSE)
    add_row(g, "Wald", k, b, se, p)
    cat(sprintf("  %-8s n=%d  Wald OR=%.3f (%.3f-%.3f) p=%.2e\n",
                g, k, exp(b), exp(b - 1.96*se), exp(b + 1.96*se), p))
    next
  }

  dat <- mr_input(bx = bx, bxse = bxse, by = by, byse = byse, snps = snp)

  ivw_fix <- tryCatch(mr_ivw(dat, model = "fixed"),  error = function(e) NULL)
  ivw_rnd <- tryCatch(mr_ivw(dat, model = "random"), error = function(e) NULL)
  egger   <- tryCatch(mr_egger(dat), error = function(e) NULL)
  med     <- tryCatch(mr_median(dat, weighting = "weighted"), error = function(e) NULL)

  # IVW fixed / random: Heter.Stat = c(Q_stat, Q_pval)
  for (iv in list(list("IVW_fixed", ivw_fix), list("IVW_random", ivw_rnd))) {
    nm <- iv[[1]]; o <- iv[[2]]
    if (is.null(o)) next
    hs <- sl(o, "Heter.Stat")
    Q <- if (length(hs) >= 1 && !is.na(hs[1])) hs[1] else NA
    Qp <- if (length(hs) >= 2 && !is.na(hs[2])) hs[2] else NA
    add_row(g, nm, k, sl(o, "Estimate"), sl(o, "StdError"), sl(o, "Pvalue"),
            Q = Q, Qp = Qp)
  }

  # MR-Egger (slope + pleiotropy intercept)
  if (!is.null(egger)) {
    add_row(g, "MR_Egger", k,
            sl(egger, "Estimate"), sl(egger, "StdError.Est"), sl(egger, "Pvalue.Est"),
            int = sl(egger, "Intercept"), intp = sl(egger, "Pvalue.Int"))
  }

  # Weighted median
  if (!is.null(med)) {
    add_row(g, "Weighted_median", k,
            sl(med, "Estimate"), sl(med, "StdError"), sl(med, "Pvalue"))
  }

  # ---- MR-PRESSO-style distortion + global test (needs >=3 SNPs) ----
  if (k >= 3) {
    w <- 1 / byse^2
    X <- cbind(1, bx); Wm <- diag(w)
    XtWX_inv <- solve(t(X) %*% Wm %*% X)
    fit <- lm.wfit(X, by, w)
    res <- fit$residuals
    sigma2 <- sum(w * res^2) / (k - 2)
    cov_mat <- sigma2 * XtWX_inv
    se_b0 <- sqrt(cov_mat[1,1]); se_b1 <- sqrt(cov_mat[2,2]); cov_b0b1 <- cov_mat[1,2]
    b0 <- coef(fit)[1]; b1 <- coef(fit)[2]
    e_i <- by - (b0 + b1 * bx)
    se_e_i <- sqrt(byse^2 + bx^2 * se_b1^2 + se_b0^2 + 2 * bx * cov_b0b1)
    stud <- e_i / se_e_i
    crit <- qt(1 - 0.05 / (2 * k), df = k - 2)
    outliers <- which(abs(stud) > crit)
    if (length(outliers) > 0) {
      keep <- setdiff(seq_len(k), outliers)
      b_pr <- sum(by[keep]*bx[keep]/byse[keep]^2) / sum(bx[keep]^2/byse[keep]^2)
      se_pr <- sqrt(1 / sum(bx[keep]^2/byse[keep]^2))
      p_pr <- 2 * pnorm(abs(b_pr/se_pr), lower.tail = FALSE)
      RSS_all <- sum((e_i / se_e_i)^2)
      w_k <- 1 / byse[keep]^2; X_k <- cbind(1, bx[keep]); W_k <- diag(w_k)
      fit_k <- lm.wfit(X_k, by[keep], w_k)
      res_k <- fit_k$residuals
      sigma2_k <- sum(w_k * res_k^2) / (length(keep) - 2)
      cov_k <- sigma2_k * solve(t(X_k) %*% W_k %*% X_k)
      b0_k <- coef(fit_k)[1]; b1_k <- coef(fit_k)[2]
      e_k <- by[keep] - (b0_k + b1_k * bx[keep])
      se_e_k <- sqrt(byse[keep]^2 + bx[keep]^2*cov_k[2,2] + cov_k[1,1] +
                     2*bx[keep]*cov_k[1,2])
      RSS_keep <- sum((e_k / se_e_k)^2)
      n_out <- length(outliers)
      Fstat <- ((RSS_all - RSS_keep)/n_out) / (RSS_keep/(k - n_out - 2))
      global_p <- pf(Fstat, n_out, k - n_out - 2, lower.tail = FALSE)
      add_row(g, "MR_PRESSO", k, b_pr, se_pr, p_pr,
              presso_b = b_pr, presso_se = se_pr, presso_p = p_pr,
              outliers = paste(snp[outliers], collapse = ";"))
      cat(sprintf("  %-8s n=%d  MR-PRESSO OR=%.3f (%.3f-%.3f) p=%.2e outliers=%s global_p=%.3f\n",
                  g, k, exp(b_pr), exp(b_pr-1.96*se_pr), exp(b_pr+1.96*se_pr), p_pr,
                  paste(snp[outliers], collapse=";"), global_p))
    } else {
      cat(sprintf("  %-8s n=%d  MR-PRESSO: no outlier (crit=%.2f)\n", g, k, crit))
    }
  }

  if (!is.null(ivw_fix)) {
    cat(sprintf("  %-8s n=%d  IVW_fixed OR=%.3f (%.3f-%.3f) p=%.2e Q_p=%.3f\n",
                g, k, exp(sl(ivw_fix,"Estimate")),
                exp(sl(ivw_fix,"Estimate") - 1.96*sl(ivw_fix,"StdError")),
                exp(sl(ivw_fix,"Estimate") + 1.96*sl(ivw_fix,"StdError")),
                sl(ivw_fix,"Pvalue"),
                { h <- sl(ivw_fix,"Heter.Stat"); ifelse(length(h)>=2, h[2], NA) }))
  }
}

mr_dt <- rbindlist(mr_rows)
# Multiple-testing: 8 proteins, primary = IVW_fixed (or Wald for single-SNP genes).
#
# HISTORICAL OUTPUT NOTICE (2026-11-07, PROTOCOL_AMENDMENT_2026-11-07.md):
#   The primary estimator was amended AFTER this run. The hard-coded selector
#   below and the resulting family-level BH/Bonferroni correction still include
#   PSME2 (n_iv=2, IVW_fixed), which the amended protocol demotes to
#   EXPLORATORY_ONLY. The historical artifacts are intentionally NOT re-run or
#   overwritten; the canonical view layer1/mr_pqtl_ards.tsv carries an explicit
#   analysis_role column and config/method_label_errata_20261107.tsv records the
#   mismatch. FUTURE RUNS MUST derive the selector and the role assignment from
#   central_config.yaml:thresholds.mr_primary_method_contract instead of this
#   hard-coded vector, and must exclude EXPLORATORY_ONLY rows from the primary
#   multiple-testing family. No estimate was silently recomputed.
#   3rd round 2026-11-07: the amended 7-protein family BH/Bonferroni IS now
#   derived (NOT by re-running this script) in
#   config/recompute_primary_family_correction.py and independently checked
#   against R p.adjust in config/verify_amended_family_correction.R. This
#   script's own output remains the historical 8-protein run.
primary <- mr_dt[method %in% c("IVW_fixed", "Wald")]
primary[, p_bonferroni := pmin(1, p * .N)]
primary[, p_fdr := p.adjust(p, method = "BH")]
fwrite(primary[, .(gene, method, n_iv, OR, OR_lo, OR_hi, p, p_bonferroni, p_fdr)],
       file.path(ROOT, "layer1", "decode_mr_primary_summary.tsv"), sep = "\t")
fwrite(mr_dt, OUT_MR, sep = "\t")
cat(sprintf("\n[write] MR estimates -> %s (%d rows)\n", OUT_MR, nrow(mr_dt)))
cat("[write] primary summary (Bonferroni + BH FDR over 8 proteins) -> layer1/decode_mr_primary_summary.tsv\n")
cat("DONE. MR complete. Coloc is a separate stage (decode_coloc_region.py -> decode_coloc_abf.R).\n")
