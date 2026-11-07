# layer3/02_endotype_cluster.R
# Purpose : Endotype clustering + DIRECTIONAL CONSISTENCY CHECK of CAPS-reported
#           risk factors + an internal ML risk model (MIMIC-IV, runs AFTER DUA).
# Protocol: PROTOCOL.md sections 6.4 / 6.5 / 5.5 (v1.1, post-review F6/M7/M4)
# Inputs  : layer3/cohort_summary.tsv + derived feature matrix (structured tables)
# Outputs : layer3/endotype_clusters.tsv
#           layer3/caps_direction_check.tsv
#           layer3/fig_cluster.pdf
#
# DISCIPLINE (review F6): THERE IS NO CAPS EXTERNAL VALIDATION HERE.
#   * CAPS (Wang/Yao, Int J Surg 2023) original proteomics matrix is NOT
#     publicly deposited; only a marker list (TXNDC5/CTSL/NPC2) is public.
#   * MIMIC-IV has NO measurements of those three proteins.
#   * A marker list is NOT a set of model coefficients. Re-fitting a model on
#     proxy clinical variables is a NEW model, not an external validation, and
#     cannot "reproduce" the AUC reported by CAPS. That number has been removed
#     from the protocol entirely (no artifact traceability, review G8).
#   * What IS defensible: (a) a DIRECTIONAL CONSISTENCY CHECK of the risk factors
#     CAPS reported, against the P/F-based hypoxaemia phenotype in this cohort;
#     (b) an independently fitted INTERNAL clinical analogue model with its own
#     AUC. Both must be labelled as new analyses, never as validation.
#
# COMPLIANCE: zero retention. Run only inside the credentialed environment;
# never export individual-level rows; derivative set name carries "Ext".

suppressPackageStartupMessages({
  library(ConsensusClusterPlus); library(NMF); library(glmnet)
  library(data.table); library(yaml)
})

source("config/read_config.R")
cfg <- read_project_config()
min_sil <- as.numeric(cfg$thresholds$cluster_min_silhouette)
n_boot <- as.integer(cfg$thresholds$cluster_bootstrap_n)
min_ari <- as.numeric(cfg$thresholds$cluster_min_ari)
k_range <- as.integer(unlist(cfg$thresholds$cluster_k_range))

# TODO(1): build feature matrix from MIMIC structured tables (lactate, transfusion,
#          ventilation params, inflammatory labs, Elixhauser) PLUS a MISSINGNESS
#          INDICATOR for extracorporeal-circulation documentation.
#          NO "CPB duration" feature: not a routine MIMIC-IV field, and a missing
#          procedureevents row does NOT mean CPB was not performed (review M4).
# TODO(2): ConsensusClusterPlus over k_range; stability judged by the PRE-REGISTERED
#          thresholds from config (PAC, mean silhouette >= min_sil, bootstrap ARI
#          >= min_ari over n_boot resamples, alignment with known ARDS subphenotypes,
#          between-cluster outcome differences). A fixed k always yields k clusters —
#          obtaining >=2 clusters is NOT evidence (review M7).
# TODO(3): NMF as confirmatory decomposition.
# TODO(4): DIRECTIONAL CONSISTENCY CHECK (NOT external validation):
#          for each obtainable CAPS-reported risk factor, estimate its association
#          with the P/F hypoxaemia phenotype; report effect size, 95% CI, direction,
#          and multiple-testing correction. Write ALL results regardless of
#          direction or significance -> layer3/caps_direction_check.tsv.
#          TXNDC5/CTSL/NPC2 are literature anchors only, not measurable here.
# TODO(5): glmnet INTERNAL risk score, 10-fold CV, AUC with 95% CI. Label clearly
#          as an internal model; do NOT compare it with CAPS AUC as "reproduction".
# TODO(6): write layer3/endotype_clusters.tsv (incl. stability metrics),
#          layer3/caps_direction_check.tsv, layer3/fig_cluster.pdf.

message("layer3/02_endotype_cluster.R: pre-registered stability thresholds from config: ",
        "silhouette >= ", min_sil, ", bootstrap n = ", n_boot, ", ARI >= ", min_ari,
        ". Run ONLY after MIMIC-IV DUA is signed. No CAPS external validation is performed.")
