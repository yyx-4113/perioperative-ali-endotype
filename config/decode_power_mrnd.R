# config/decode_power_mrnd.R
# Purpose : mRnd (Brion 2013; CNSGenomics binary_derivation) power recalculation for the
#           deCODE cis-MR instruments against the ARDS outcome, AFTER full allele-direction
#           harmonisation (layer1/decode_cis_instruments_harmonised.tsv).
#
# Two complementary views, both reported:
#   SINGLE instrument (most-powered individual SNP, min se_wald):
#     - empirical first-order: min_detectable_OR = exp((z_a+z_b) * se_wald_min)
#       where se_wald = se_outcome / |beta_exposure_harmonised|, se_outcome = EMPIRICAL
#       logistic SE of the ARDS outcome (so the binary nature is already in the SE).
#     - mRnd binary cross-check: mRnd_min_OR(R2_xz) with R2_xz of that same SNP.
#   COMBINED IVW (all harmonised IVs):
#     - empirical IVW SE = 1 / sqrt(sum(beta_exposure^2 / se_outcome^2)); OR = exp((z_a+z_b)*SE).
#     - mRnd combined = mRnd_min_OR(sum of per-SNP R2).
#   BOTH combined figures are PRE-LD-CLUMP and therefore INFLATED (correlated SNPs are
#   counted as independent); they are reported ONLY to show the direction and MUST NOT be
#   quoted until EUR 1000G clumping is applied. If R2_combined >= 1 it is physically
#   impossible (LD inflation) and is flagged INVALID.
#
# Formula (mRnd binary, verified against CNSGenomics/mRnd binary_derivation.md):
#   S = (z_a + z_b)^2
#   b01 = sqrt( S * K(1-K) / (N*R2_xz + S) )
#   OR  = t*(1-K)/(1 - t*K),  t = 1 + b01/K
#
# Inputs : layer1/decode_cis_instruments_harmonised.tsv ; config/central_config.yaml
# Outputs: layer1/decode_mr_power_mrnd.tsv

suppressPackageStartupMessages({ library(data.table); library(yaml) })
source("config/read_config.R")
cfg <- read_project_config()
g <- cfg$data_ids$ards_gwas_primary
cases <- as.numeric(g$discovery_cases)
controls <- as.numeric(g$discovery_controls)
N <- cases + controls
K <- cases / N
alpha <- as.numeric(cfg$thresholds$power$alpha)
target_power <- 0.80
z_a <- qnorm(1 - alpha / 2)
z_b <- qnorm(target_power)
S <- (z_a + z_b)^2

H <- "layer1/decode_cis_instruments_harmonised.tsv"
if (!file.exists(H)) stop("Harmonised instruments missing: ", H,
                          ". Run config/decode_harmonise.py first. Do not fabricate.")
d <- fread(H)
d <- d[harmonised == TRUE]
if (nrow(d) == 0) stop("No harmonised instruments. Check decode_harmonise.py output.")

d[, eaf_num := as.numeric(exp_eaf)]
d[, R2 := ifelse(is.finite(eaf_num) & eaf_num > 0 & eaf_num < 1,
                 2 * eaf_num * (1 - eaf_num) * beta_exposure_harmonised^2, NA_real_)]
d[, se_wald := se_outcome / abs(beta_exposure_harmonised)]
d[, F_stat := R2 * (as.numeric(n_exposure) - 2) / pmax(1 - R2, .Machine$double.eps)]
d[, eaf_ok := is.finite(R2)]

mRnd_min_OR <- function(R2_xz) {
  R2_xz <- as.numeric(R2_xz)
  out <- rep(NA_real_, length(R2_xz))
  ok <- is.finite(R2_xz) & R2_xz > 0
  b01 <- sqrt(S * K * (1 - K) / (N * R2_xz[ok] + S))
  t <- 1 + b01 / K
  denom <- 1 - t * K
  or <- t * (1 - K) / denom
  or[denom <= 0] <- Inf
  out[ok] <- or
  out
}

res <- d[, {
  sel <- which.min(se_wald)                 # most-powered single instrument
  R2_s <- R2[sel]
  sw <- se_wald[sel]
  fo_OR_single <- exp((z_a + z_b) * sw)     # empirical first-order (binary via real SE)
  mrnd_OR_single <- mRnd_min_OR(R2_s)
  R2_comb <- sum(R2, na.rm = TRUE)
  SE_ivw <- 1 / sqrt(sum(beta_exposure_harmonised^2 / se_outcome^2, na.rm = TRUE))
  fo_OR_combined <- exp((z_a + z_b) * SE_ivw)
  mrnd_OR_combined <- mRnd_min_OR(R2_comb)
  list(
    n_iv_harmonised = .N,
    n_missing_eaf = sum(!eaf_ok),
    R2_single = R2_s,
    se_wald_single = sw,
    firstorder_OR_single = fo_OR_single,
    mrnd_OR_single = mrnd_OR_single,
    R2_combined_raw = R2_comb,
    ivw_SE_combined = SE_ivw,
    firstorder_OR_combined = fo_OR_combined,
    mrnd_OR_combined = mrnd_OR_combined,
    combined_R2_invalid = R2_comb >= 1,    # LD-inflated -> not quotable pre-clump
    min_F = min(F_stat, na.rm = TRUE),
    weak_instrument = any(F_stat < 10, na.rm = TRUE)
  )
}, by = gene]

res[, outcome_cases := cases]
res[, outcome_controls := controls]
res[, K_case_fraction := round(K, 4)]
res[, alpha := alpha]
res[, target_power := target_power]
res[, note := paste0(
  "mRnd BINARY-outcome power (Brion 2013; K=", round(K, 4), ", N=", N,
  "). single = most-powered individual SNP (min se_wald); firstorder_OR_single uses the EMPIRICAL ",
  "logistic outcome SE (binary already in SE); mrnd_OR_single is the closed-form cross-check. ",
  "combined_* are PRE-LD-CLUMP (correlated SNPs counted as independent) -> INFLATED; combined_R2_invalid=TRUE ",
  "means R2_combined>=1 (LD inflation) and that column is NOT quotable. ",
  "PRE-Excluded-variants (deCODE excluded file token-gated, not yet applied).")]

setorder(res, -n_iv_harmonised)
fwrite(res, "layer1/decode_mr_power_mrnd.tsv", sep = "\t")

cat(sprintf("mRnd binary power: %d genes | K=%.4f N=%d\n", nrow(res), K, N))
cat(sprintf("  single (first-order / mRnd): OR %.2f-%.2f / %.2f-%.2f\n",
            min(res$firstorder_OR_single, na.rm = TRUE), max(res$firstorder_OR_single, na.rm = TRUE),
            min(res$mrnd_OR_single, na.rm = TRUE), max(res$mrnd_OR_single, na.rm = TRUE)))
cat("Artifact -> layer1/decode_mr_power_mrnd.tsv\n")
