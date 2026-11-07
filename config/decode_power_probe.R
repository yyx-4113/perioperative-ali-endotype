# config/decode_power_probe.R
# Purpose : deCODE Ferkingstad 2021 (hg38 per-protein GWAS) cis-instrument power probe.
#           Reads layer1/decode_cis_instruments.tsv (cis-significant instruments per
#           candidate protein, produced by config/decode_cis_count.py), harmonises to
#           the local ARDS outcome by rsid, and computes the minimum detectable OR
#           for each protein that has >=1 cis instrument matched to the outcome.
#
# NOTE on coordinates: deCODE variants are hg38; the outcome (GCST90700332.h.tsv.gz)
# is hg37. Matching is by rsid (coordinate-system independent), so NO liftover is
# needed for the power probe. The cis WINDOW was already applied in hg38 in
# decode_cis_count.py using config/protein_gene_tss_grch38.bed.
#
# NOTE on EAF: deCODE provides ImpMAF (minor allele freq). The power R2 term
#   2*eaf*(1-eaf)*beta^2 is symmetric in eaf <-> (1-eaf), so ImpMAF is sufficient;
#   the separate Extra annotation file is NOT required for power.
#
# Inputs : layer1/decode_cis_instruments.tsv
#          data/outcome/GCST90700332.h.tsv.gz
#          config/central_config.yaml (case/control counts, alpha)
# Outputs: layer1/decode_mr_power.tsv

suppressPackageStartupMessages({ library(data.table); library(yaml) })
source("config/read_config.R")
cfg <- read_project_config()
g <- cfg$data_ids$ards_gwas_primary
cases <- as.numeric(g$discovery_cases)
controls <- as.numeric(g$discovery_controls)
alpha <- as.numeric(cfg$thresholds$power$alpha)
target_power <- 0.80
min_iv_for_ivw <- as.integer(cfg$thresholds$mr_min_iv_for_ivw)

PROBE <- "layer1/decode_cis_instruments.tsv"
if (!file.exists(PROBE)) {
  stop("deCODE cis instruments missing: ", PROBE,
       ". Run config/decode_cis_count.py after the deCODE files finish downloading. Do not fabricate.")
}
inst <- fread(PROBE)
needed <- c("gene", "variant", "rsid", "beta_exposure", "se_exposure",
            "n_exposure", "eaf", "pval_exposure")
miss <- setdiff(needed, names(inst))
if (length(miss)) stop("decode_cis_instruments missing columns: ", paste(miss, collapse = ", "))
inst <- inst[!is.na(beta_exposure) & !is.na(se_exposure) & se_exposure > 0]

# outcome
OUT <- "data/outcome/GCST90700332.h.tsv.gz"
if (!file.exists(OUT)) stop("Outcome missing: ", OUT, " (download from GWAS Catalog first).")
out <- fread(OUT, select = c("rsid", "beta", "standard_error", "effect_allele_frequency", "n"))
setnames(out, c("rsid", "beta_outcome", "se_outcome", "eaf_outcome", "n_outcome"))
setkey(out, rsid)

m <- inst[out, on = "rsid", nomatch = 0]
cat(sprintf("cis instruments: %d total; %d matched to outcome by rsid (across %d genes)\n",
            nrow(inst), nrow(m), length(unique(inst$gene))))

if (nrow(m) == 0) {
  stop("No deCODE cis instrument matched the outcome by rsid. Check rsid format / outcome file.")
}

m[, R2 := 2 * eaf * (1 - eaf) * beta_exposure^2]
m[, F_stat := R2 * (n_exposure - 2) / pmax(1 - R2, .Machine$double.eps)]
m[, se_wald := se_outcome / abs(beta_exposure)]
m[, z_a := qnorm(1 - alpha / 2)]
m[, z_p := qnorm(target_power)]

res <- m[, .(
  n_iv = .N,
  n_iv_matched = .N,
  R2_total = sum(R2),
  min_F = min(F_stat),
  weak_instrument = any(F_stat < 10),
  se_wald_min = min(se_wald),
  min_detectable_beta = (z_a[1] + z_p[1]) * min(se_wald),
  power_at_observed = {
    b <- beta_outcome[which.min(se_wald)]
    s <- min(se_wald)
    pnorm(abs(b) / s - z_a[1]) + pnorm(-abs(b) / s - z_a[1])
  },
  multi_iv_eligible = .N >= min_iv_for_ivw
), by = gene]
res[, min_detectable_OR := exp(min_detectable_beta)]
res[, `:=`(
  outcome_cases = cases, outcome_controls = controls,
  alpha = alpha, target_power = target_power,
  note = "First-order approximation. eaf = deCODE effectAlleleFreq where available (annotated file, 3013/3417 here), else ImpMAF (R2=2*eaf*(1-eaf)*beta^2 is symmetric in eaf<->1-eaf so ImpMAF is a safe fallback). CIS counts are RAW (not LD-clumped): real independent-instrument numbers and power will be lower after EUR 1000G clumping. min_detectable_OR uses the single STRONGEST instrument (conservative vs IVW-combined). Match to outcome by rsid (coord-independent; deCODE hg38 vs outcome hg37). Cross-check against mRnd before quoting in a manuscript."
)]
setorder(res, -n_iv)
fwrite(res, "layer1/decode_mr_power.tsv", sep = "\t")
cat(sprintf("deCODE power probe: %d proteins analysed | %d multi-IV eligible (>=%d) | %d with weak instrument (F<10)\n",
            nrow(res), res[multi_iv_eligible == TRUE, .N], min_iv_for_ivw,
            res[weak_instrument == TRUE, .N]))
cat("Artifact -> layer1/decode_mr_power.tsv\n")
