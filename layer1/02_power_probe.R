# layer1/02_power_probe.R
# Purpose : W0 IV-count feasibility probe + MINIMUM DETECTABLE EFFECT SIZE.
#           Replaces the disproven claim "pQTL has many instruments / high power".
# Protocol: PROTOCOL.md section 8 (v1.1), review F2/F3/G2
#
# WHY: Sun 2018 prot-a = 2995 proteins / 1927 pQTL (<1 instrument per protein).
# The old protocol promised a "positive backbone" on the assumption of rich
# instruments. Here we MEASURE the actual instrument count per protein and
# compute the effect-size lower bound that the REAL ARDS GWAS can detect.
# No result is filtered by significance; power is reported regardless of direction.
#
# Inputs : layer1/iv_count_probe.tsv  (authoritative W0 artifact; see generator below)
#          columns: protein, snp, beta_exposure, se_exposure, eaf, n_exposure,
#                   beta_outcome, se_outcome
#          config/central_config.yaml (case counts, alpha; NEVER hardcoded here)
# Outputs: layer1/mr_power.tsv  (per protein: n_iv, R2, F, se_wald, min detectable OR,
#                                power at observed effect, multiple-testing note)
#
# GENERATE THE W0 ARTIFACT (after config/opengwas_verify.py has verified the IDs):
#   For each VERIFIED concrete exposure ID: ieugwasr::extract_instruments(id)
#   -> harmonise with the local GCST90700332 outcome file (explicit column map)
#   -> write one row per instrument to layer1/iv_count_probe.tsv
#   Do NOT invent instrument counts. If the file is absent, this script STOPS.

suppressPackageStartupMessages({ library(data.table); library(yaml) })

source("config/read_config.R")
cfg <- read_project_config()
g <- cfg$data_ids$ards_gwas_primary
cases <- as.numeric(g$discovery_cases)
controls <- as.numeric(g$discovery_controls)
alpha <- as.numeric(cfg$thresholds$power$alpha)
target_power <- 0.80
min_iv_for_ivw <- as.integer(cfg$thresholds$mr_min_iv_for_ivw)

PROBE <- "layer1/iv_count_probe.tsv"
if (!file.exists(PROBE)) {
  stop("W0 feasibility probe NOT COMPLETE: ", PROBE, " is missing. ",
       "Enumerate verified exposure IDs, extract instruments, harmonise with the ",
       "outcome GWAS, and write the probe artifact FIRST. Do not assume IV counts.")
}
d <- fread(PROBE)
needed <- c("protein", "snp", "beta_exposure", "se_exposure", "eaf",
            "n_exposure", "beta_outcome", "se_outcome")
miss <- setdiff(needed, names(d))
if (length(miss)) stop("Probe artifact missing columns: ", paste(miss, collapse = ", "))

# ---- First-order approximations (documented; cross-check with mRnd before
#      quoting ANY numeric power value in a manuscript) ----------------------
# R2 per instrument for a standardised quantitative exposure (Burgess-type
# approximation): 2*EAF*(1-EAF)*beta_exposure^2. If the exposure is not
# standardised, supply a variance column and replace this line.
d[, R2 := 2 * eaf * (1 - eaf) * beta_exposure^2]
# F statistic for a single instrument; F < 10 flags a weak instrument.
d[, F_stat := R2 * (n_exposure - 2) / pmax(1 - R2, .Machine$double.eps)]
# Wald-ratio SE by the delta method: SE_outcome / |beta_exposure|.
d[, se_wald := se_outcome / abs(beta_exposure)]

z_a <- qnorm(1 - alpha / 2)
z_p <- qnorm(target_power)
out <- d[, .(
  n_iv = .N,
  R2_total = sum(R2),
  min_F = min(F_stat),
  weak_instrument = any(F_stat < 10),
  se_wald_min = min(se_wald),
  min_detectable_beta = (z_a + z_p) * min(se_wald),
  power_at_observed = {
    b <- beta_outcome[which.min(se_wald)]
    s <- min(se_wald)
    pnorm(abs(b) / s - z_a) + pnorm(-abs(b) / s - z_a)
  },
  multi_iv_eligible = .N >= min_iv_for_ivw
), by = protein]
out[, min_detectable_OR := exp(min_detectable_beta)]
out[, `:=`(
  outcome_cases = cases,
  outcome_controls = controls,
  control_definition = g$control_definition,
  alpha = alpha,
  target_power = target_power,
  multiple_testing = cfg$thresholds$primary_multiple_testing,
  note = "First-order approximation; cross-check against mRnd / TwoSampleMR power utilities before quoting in a manuscript. Report regardless of direction or significance."
)]

fwrite(out, "layer1/mr_power.tsv", sep = "\t")
cat(sprintf("Power probe: %d proteins | %d with >= %d instruments (multi-IV subset) | %d with a weak instrument (F<10)\n",
            nrow(out), out[multi_iv_eligible == TRUE, .N], min_iv_for_ivw,
            out[weak_instrument == TRUE, .N]))
cat(sprintf("Outcome: %d cases / %d at-risk controls (alpha=%.2f, target power=%.2f). ",
            cases, controls, alpha, target_power),
    "Artifact -> layer1/mr_power.tsv\n", sep = "")
cat("Gate C is a COMPLETENESS gate: significance is never a pass condition.\n")
