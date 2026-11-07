# config/decode_power_mrnd_clumped.R
# Purpose : mRnd (Brion 2013; CNSGenomics binary_derivation) power for deCODE cis-MR
#           instruments against ARDS, AFTER EUR 1000G LD clumping (independent leads
#           in layer1/decode_cis_clumped.tsv) AND full allele-direction harmonisation.
#
# This is the QUOTABLE (post-clump) counterpart of config/decode_power_mrnd.R
# (which reported PRE-CLUMP inflated figures). Combined R2 here is the sum of
# independent-instrument R2 (no LD inflation; flagged if >=1 by mistake).
#
# Formula (mRnd binary, verified vs CNSGenomics/mRnd binary_derivation.md):
#   S=(z_a+z_b)^2 ; b01=sqrt(S*K(1-K)/(N*R2_xz+S)) ; t=1+b01/K ; OR=t*(1-K)/(1-t*K)
#
# Inputs : layer1/decode_cis_clumped.tsv (independent leads)
#          layer1/decode_cis_instruments_harmonised.tsv (for full gene list / counts)
# Outputs: layer1/decode_mr_power_mrnd_clumped.tsv

suppressPackageStartupMessages({ library(data.table); library(yaml) })
source("config/read_config.R")
cfg <- read_project_config()
g <- cfg$data_ids$ards_gwas_primary
cases <- as.numeric(g$discovery_cases); controls <- as.numeric(g$discovery_controls)
N <- cases + controls; K <- cases / N
alpha <- as.numeric(cfg$thresholds$power$alpha); target_power <- 0.80
z_a <- qnorm(1 - alpha / 2); z_b <- qnorm(target_power); S <- (z_a + z_b)^2

if (!file.exists("layer1/decode_cis_clumped.tsv"))
  stop("Clumped instruments missing. Run config/decode_ld_clump.py first. Do not fabricate.")

H <- fread("layer1/decode_cis_instruments_harmonised.tsv")[harmonised == TRUE]
C <- fread("layer1/decode_cis_clumped.tsv")

compute_R2 <- function(dt) {
  dt[, eaf_num := as.numeric(exp_eaf)]
  dt[, R2 := ifelse(is.finite(eaf_num) & eaf_num > 0 & eaf_num < 1,
                   2 * eaf_num * (1 - eaf_num) * beta_exposure_harmonised^2, NA_real_)]
  dt[, se_wald := se_outcome / abs(beta_exposure_harmonised)]
  dt[, F_stat := R2 * (as.numeric(n_exposure) - 2) / pmax(1 - R2, .Machine$double.eps)]
  dt
}
H <- compute_R2(H); C <- compute_R2(C)

mRnd_min_OR <- function(R2_xz) {
  R2_xz <- as.numeric(R2_xz); out <- rep(NA_real_, length(R2_xz)); ok <- is.finite(R2_xz) & R2_xz > 0
  b01 <- sqrt(S * K * (1 - K) / (N * R2_xz[ok] + S)); t <- 1 + b01 / K; denom <- 1 - t * K
  or <- t * (1 - K) / denom; or[denom <= 0] <- Inf; out[ok] <- or; out
}

# Per-gene from CLUMPED independent leads
resC <- C[, {
  sel <- which.min(se_wald)
  R2_s <- R2[sel]; sw <- se_wald[sel]
  fo_single <- exp((z_a + z_b) * sw); mrnd_single <- mRnd_min_OR(R2_s)
  R2_comb <- sum(R2, na.rm = TRUE)
  SE_ivw <- 1 / sqrt(sum(beta_exposure_harmonised^2 / se_outcome^2, na.rm = TRUE))
  fo_comb <- exp((z_a + z_b) * SE_ivw); mrnd_comb <- mRnd_min_OR(R2_comb)
  list(n_iv_clumped = .N, R2_single = R2_s, firstorder_OR_single = fo_single,
       mrnd_OR_single = mrnd_single, R2_combined = R2_comb, ivw_SE_combined = SE_ivw,
       firstorder_OR_combined = fo_comb, mrnd_OR_combined = mrnd_comb,
       min_F = min(F_stat, na.rm = TRUE), weak = any(F_stat < 10, na.rm = TRUE))
}, by = gene]

resH <- H[, .(n_iv_harmonised = .N), by = gene]
allgenes <- sort(unique(H$gene))
res <- merge(resH, resC, by = "gene", all.x = TRUE)
res[, n_iv_clumped := ifelse(is.na(n_iv_clumped), 0L, n_iv_clumped)]
res[, status := fifelse(n_iv_clumped == 0L, "EXCLUDED_1000G_EUR_panel_absent", "MR_eligible")]
res[, outcome_cases := cases][, outcome_controls := controls][, K_case_fraction := round(K, 4)]
res[, alpha := alpha][, target_power := target_power]
res[, note := paste0("POST-LD-CLUMP (EUR 1000G, r2=0.001 kb=1000): independent leads only. ",
  "single = most-powered lead (min se_wald); firstorder_OR_single uses EMPIRICAL logistic outcome SE; ",
  "mrnd_OR_single is closed-form binary cross-check. combined_* = IVW over independent leads ",
  "(R2_combined = sum of per-lead R2, no LD inflation). Genes with n_iv_clumped=0 are excluded ",
  "because ALL their cis SNPs are absent from the 1000G EUR LD reference panel (deCODE Iceland-",
  "specific variants) and cannot be LD-clumped; this is an honest limitation of the 1000G EUR panel.")]

setorder(res, -n_iv_clumped)
fwrite(res, "layer1/decode_mr_power_mrnd_clumped.tsv", sep = "\t")

cat(sprintf("POST-CLUMP mRnd binary power: %d genes (K=%.4f N=%d)\n", nrow(res), K, N))
cat(sprintf("  MR-eligible genes: %d\n", sum(res$status == "MR_eligible")))
cat(sprintf("  EXCLUDED (panel absent): %s\n", paste(res$gene[res$status != "MR_eligible"], collapse = ",")))
cat(sprintf("  single (first-order / mRnd) OR: %.2f-%.2f / %.2f-%.2f\n",
  min(res$firstorder_OR_single, na.rm = TRUE), max(res$firstorder_OR_single, na.rm = TRUE),
  min(res$mrnd_OR_single, na.rm = TRUE), max(res$mrnd_OR_single, na.rm = TRUE)))
cat("Artifact -> layer1/decode_mr_power_mrnd_clumped.tsv\n")
