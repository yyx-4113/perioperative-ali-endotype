#!/usr/bin/env bash
# Generate MANIFEST in star-free "hash  file" format (review M9).
# Used by BOTH the local workflow and .github/workflows/release.yml so the two
# can never diverge. Run from any directory.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

CORE=(
  ROADMAP.md
  PROTOCOL.md
  REVIEW_PROTOCOL_v1.0_2026-11-06.md
  REVIEW_FIXES_2026-11-06.md
  W0_OPS_MANUAL_2026-11-06.md
  MIMIC-IV_CREDENTIALING.md
  README.md
  CITATION.cff
  .zenodo.json
  LICENSE
  GITHUB_DEPOSIT_SOP.md
  author_verification_statement.md
  .gitignore
  data_manifest.tsv
  config/central_config.yaml
  config/read_config.R
  config/gwas_id_registry.tsv
  config/artifact_inventory.tsv
  config/pqtl_source_registry.tsv
  config/opengwas_api_contract.json
  config/opengwas_all_datasets_20261106.tsv
  config/opengwas_catalog_subset_20261106.csv
  config/opengwas_ids_prot_a.tsv
  config/opengwas_ids_eqtl_a_ENSG.tsv
  config/opengwas_ids_finn_b_J10_ARDS.tsv
  config/opengwas_ids_ieu_b_4982.tsv
  config/gwas_metadata_20261106.csv
  config/opengwas_verify.py
  config/pqtl_probe.py
  layer1/01_mr_pqtl_ards.R
  layer1/02_power_probe.R
  layer2/01_cpb_deg.R
  layer3/01_mimic_extract.sql
  layer3/render_sql.py
  layer3/bq_dry_run.py
  layer3/02_endotype_cluster.R
  gates/gate_a_accession_check.R
  gates/gate_b_mr_quality.R
  gates/gate_c_analysis_completeness.R
  gates/gate_d_novelty_check.md
  gates/gate_e_repro.R
  scripts/make_manifest.sh
  scripts/make_manifest.py
  scripts/zenodo_deposit.py
  .github/workflows/release.yml
  .github/workflows/zenodo-doi.yml
  W0_DECISION_2026-11-06.md
  W0_PROBE_RESULTS_2026-11-06.md
  W0_MANUSCRIPT_STATEMENTS_2026-11-06.md
  config/pqtl_probe_tophits.R
  config/protein_gene_tss_grch37.bed
  config/decode_cis_count.py
  config/decode_power_probe.R
  config/protein_gene_tss_grch38.bed
  scripts/download_decode_candidates.sh
  config/decode_harmonise.py
  config/decode_power_mrnd.R
  config/decode_ld_clump.py
  config/decode_ld_clump_diag.py
  config/decode_power_mrnd_clumped.R
  config/decode_mr.R
  config/decode_coloc_region.py
  config/decode_coloc_abf.R
  config/decode_mr_panel.py
  config/decode_informativeness.py
  config/decode_mr_replication.py
  config/decode_coloc_panel.py
  config/decode_panel_verify.R
  # --- 2026-11-06 stage 3: SuSiE / non-UKB replication / ARDS re-run trigger ---
  config/outcome_registry.py
  config/outcome_registry_selftest.py
  config/new_ards_outcome.yaml
  config/decode_susie_prep.py
  config/decode_susie_coloc.py
  config/coloc_official_combine.R
  config/decode_susie_verify.R
  config/decode_mr_nonukb.py
  config/decode_ards_power_forecast.py
  config/power_approximation_sensitivity.py
  # --- 2026-11-07: real CRAN coloc/susieR environment + official verification ---
  config/fetch_coloc_susie_bins.py
  config/install_coloc_susie.R
  config/export_official_susie_input.py
  config/verify_official_coloc_susie.R
  # --- 2026-11-07: all-4-region official verification (section 14.1.2 / A4.7) ---
  config/check_official_susie_ld.py
  config/verify_official_coloc_susie_all.R
  config/verify_official_cs_overlap.py
  # --- 2026-11-07: Gate C alignment, real Layer 2 analysis, ARDS-landscape erratum ---
  config/materialize_gate_artifacts.py
  config/geo_probe_annotation.py
  config/apply_errata_20261107.py
  config/errata_20261107.tsv
  layer2/02_layer2_analysis.R
  # Deterministic semantic-audit artifact (NOT a gate report: it is written by
  # materialize_gate_artifacts.py, not by a gate run, so it is reproducible).
  gates/gate_b_semantic_audit.tsv
  # --- 2026-11-07: post-hoc primary-estimator amendment (ROADMAP section 7.5) ---
  PROTOCOL_AMENDMENT_2026-11-07.md
  config/decode_mr_strict_wald.py
  config/method_label_errata_20261107.tsv
  gates/gate_b_precheck_fail_20261107.txt
  # --- 2026-11-07 third round: amended-family correction + panel label fix ---
  config/recompute_primary_family_correction.py
  config/verify_amended_family_correction.R
  config/materialize_panel_method_labels.py
  # --- 2026-11-08: A-route post-hoc amendment #2 + manuscript outline ---
  PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md
  shared-cxcl8-genetic-signals-model-dependent_outline_v0.1.md
  # --- 2026-11-09: BH(64) upstream repair + A-route drafting artefacts ------
  # EXPLICIT list (not a glob): Gate D checks that every on-disk draft artefact
  # appears in MANIFEST, so a forgotten entry is caught at the gate rather than
  # by a fresh checkout. The regenerated Gate D hit-list .tsv is NOT listed.
  config/repair_replication_bh64.py
  draft/config/build_numeric_audit_trail.py
  draft/config/draw_figures.R
  draft/config/gate_d_automated_scan.py
  draft/config/materialize_tables.py
  draft/config/recompute_derived_numbers.py
  draft/config/verify_derived_numbers.R
  draft/config/verify_references.py
  draft/layer1/derived_family_bonferroni_reconciliation.tsv
  draft/layer1/derived_numbers_rcheck.tsv
  draft/layer1/derived_numbers_summary.tsv
  draft/layer1/derived_numbers_summary_PREREPAIR_20261109.tsv
  draft/layer1/derived_panel_multiplicity.tsv
  draft/layer1/derived_replication_audit.tsv
  draft/layer1/derived_replication_audit_PREREPAIR_20261109.tsv
  draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_v0.1.md
  draft/manuscript/numeric_audit_trail.tsv
  draft/manuscript/references.md
  draft/manuscript/references_verified.tsv
  draft/manuscript/references_verified_final.tsv
  draft/manuscript/references_verified_final_v2.tsv
  draft/manuscript/references_verified_final_v3.tsv
  draft/manuscript/references_verified_final_v4.tsv
  draft/manuscript/companion_sources_verified.tsv
  draft/manuscript/tables/table1_instruments_and_power.tsv
  draft/manuscript/tables/table2_official_coloc_regions.tsv
  draft/manuscript/tables/table3_correction_families.tsv
  draft/manuscript/tables/table4_layer2_overlap.tsv
  draft/manuscript/tables/table5_replication_audit.tsv
  draft/manuscript/tables/table_legends.md
  draft/manuscript/figures/figure1_flow_and_claim_boundaries.png
  draft/manuscript/figures/figure2_cxcl8_credible_set_pairs.png
  draft/manuscript/figures/figure3_jaccard_and_sensitivities.png
  draft/manuscript/figures/Fig1.png
  draft/manuscript/figures/Fig2.png
  draft/manuscript/figures/Fig3.png
  draft/manuscript/figures/Fig1.tif
  draft/manuscript/figures/Fig2.tif
  draft/manuscript/figures/Fig3.tif
  draft/manuscript/figures/figure_captions.md
  draft/gate_d_automated_report.md
  # --- 2026-11-09: A-route content v1.0, supplement, submission package ----
  # Explicit list, same rule as above: Gate D asserts that EVERY on-disk
  # draft/ artefact appears in MANIFEST, so a forgotten entry is caught.
  draft/config/build_supplement.py
  draft/config/build_submission_package.py
  draft/config/build_manuscript_docx.py
  config/build_plosone_manuscript.py
  config/build_plosone_v12.py
  config/build_plosone_v13.py
  config/build_plosone_v14.py
  config/build_submission_v20.py
  config/build_submission_docx.py
  config/build_submission_v21.py
  config/build_submission_docx_v21.py
  config/build_submission_v22.py
  config/build_submission_docx_v22.py
  config/build_submission_v23.py
  config/build_submission_docx_v23.py
  config/build_submission_v24.py
  config/build_submission_docx_v24.py
  config/build_submission_v25.py
  config/build_submission_docx_v25.py
  config/build_submission_v26.py
  config/build_submission_docx_v26.py
  config/build_submission_v27.py
  config/build_submission_docx_v27.py
  config/build_submission_v28.py
  config/build_submission_docx_v28.py
  config/build_submission_v29.py
  config/build_submission_docx_v29.py
  config/build_upload_package.py
  config/build_upload_package_v29.py
  config/build_submission_v210.py
  config/build_submission_docx_v210.py
  config/build_upload_package_v210.py
  config/build_submission_v211.py
  config/build_submission_docx_v211.py
  config/build_upload_package_v211.py
  config/count_words.py
  config/mvp_loo_panel.py
  config/fetch_mvp_summary_stats.py
  config/mvp_nonukb_replication.py
  config/mvp_loo_sensitivity.py
  config/merge_s7_nonukb.py
  EDITORIAL_REVIEW_ROUND1_2026-11-30.md
  EDITORIAL_REVIEW_ROUND4_2026-11-30.md
  EDITORIAL_REVIEW_ROUND8_2026-11-30.md
  EDITORIAL_REVIEW_ROUND12_2026-12-01.md
  EDITORIAL_REVIEW_ROUND13_2026-12-01.md
  EDITORIAL_REVIEW_ROUND14_2026-12-01.md
  EDITORIAL_REVIEW_ROUND16_2026-12-01.md
  EDITORIAL_REVIEW_ROUND19_2026-12-01.md
  REFERENCE_VERIFICATION_2026-11-30.md
  draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_v1.0.md
  draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.1.md
  draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.2.md
  draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.3.md
  draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.4.md
  draft/manuscript/supplement/supplementary_material.md
  draft/manuscript/supplement/supplement_index.tsv
  draft/manuscript/supplement/supplementary_numeric_audit.tsv
  draft/manuscript/supplement/methodsS1_amendments.md
  draft/manuscript/supplement/tableS1_panel_112.tsv
  draft/manuscript/supplement/tableS2_replication_64.tsv
  draft/manuscript/supplement/tableS3_ards_coloc_9.tsv
  draft/manuscript/supplement/tableS4_susie_ld_diagnostics.tsv
  draft/manuscript/supplement/tableS5_coloc_style_deviations.tsv
  draft/manuscript/supplement/tableS6_official_vs_style.tsv
  draft/manuscript/supplement/tableS7_nonukb_replication.tsv
  draft/manuscript/supplement/tableS8_layer2_overlap.tsv
  draft/manuscript/supplement/tableS9_release_verification.tsv
  draft/manuscript/submission/title_page.md
  draft/manuscript/submission/cover_letter.md
  draft/manuscript/submission/UPLOAD_MANIFEST.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.0.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.0.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.1.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.1.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.2.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.2.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.3.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.3.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.4.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.4.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.5.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.5.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.6.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.6.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.7.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.7.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.8.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.8.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.9.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.9.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.10.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.10.docx
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.11.md
  draft/manuscript/submission/cxcl8-model-dependent-colocalization_submission_v2.11.docx
  draft/manuscript/submission/supplementary/S1_Table.tsv
  draft/manuscript/submission/supplementary/S2_Table.tsv
  draft/manuscript/submission/supplementary/S3_Table.tsv
  draft/manuscript/submission/supplementary/S4_Table.tsv
  draft/manuscript/submission/supplementary/S5_Table.tsv
  draft/manuscript/submission/supplementary/S6_Table.tsv
  draft/manuscript/submission/supplementary/S7_Table.tsv
  draft/manuscript/submission/supplementary/S8_Table.tsv
  draft/manuscript/submission/supplementary/S9_Table.tsv
  draft/manuscript/submission/supplementary/S1_Methods.md
  draft/manuscript/submission/submission_checklist.md
  draft/manuscript/submission/word_counts.tsv
  draft/manuscript/submission/docx_content_check.tsv
  draft/manuscript/submission/shared-cxcl8-genetic-signals-model-dependent_v1.0.docx
  draft/manuscript/submission/journal_target_metrics.json
  draft/manuscript/submission/zenodo_deposit.json
  draft/manuscript/submission/journal_candidates_verified_2026-11-09.md
  draft/manuscript/submission/ethics/PLOS_Human_Participants_Research_Checklist_2026.pdf
  draft/manuscript/submission/ethics/PLOS_Human_Participants_Research_Checklist_2026_filled.pdf
  draft/manuscript/submission/ethics/answers_2026-11-27.md
)

: > MANIFEST
for f in "${CORE[@]}"; do
  if [ ! -f "$f" ]; then echo "ERROR: required file missing: $f" >&2; exit 1; fi
  h="$(sha256sum "$f" | cut -d' ' -f1)"
  printf '%s  %s\n' "$h" "$f" >> MANIFEST
done

# Optional analysis artifacts: include only those that actually exist.
# Gate report files are deliberately EXCLUDED (they change on every gate run and
# would invalidate the MANIFEST they are listed in).
#
# 2026-11-08 fix (ROADMAP section 7.9): a bare `layer1/*.tsv` glob also picked
# up two W0 local probe outputs that .gitignore excludes and that are regenerated
# locally -- layer1/iv_count_probe.tsv and layer1/mr_power.tsv. They therefore
# existed here but NOT in a fresh checkout / CI runner, so MANIFEST claimed 170
# release artifacts while the repository tracked only 168 of them: Gate E passed
# locally yet release.yml's committed-vs-regenerated `diff` and any third-party
# `sha256sum -c` would fail. Rule: an ignored (non-release) file can never be a
# MANIFEST entry. Skip ALL .gitignore'd files, not just those two names, so this
# class of defect cannot recur when new local-only products appear.
for g in layer1/*.tsv layer1/*.npz layer1/official_susie_*_LD.bin \
         layer2/*.tsv layer3/*.tsv \
         config/mimic_itemid_map.tsv; do
  [ -f "$g" ] || continue
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1 && \
     git check-ignore -q -- "$g"; then
    continue
  fi
  h="$(sha256sum "$g" | cut -d' ' -f1)"
  printf '%s  %s\n' "$h" "$g" >> MANIFEST
done

# Informational pre-Gate check: Gate E is the enforcing gate, but surface any
# untracked MANIFEST entry here as well so the defect is visible at generation
# time. One `git ls-files` call, then an in-memory lookup (no per-file git spawn).
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  declare -A TRACKED
  while IFS= read -r t; do TRACKED["$t"]=1; done < <(git ls-files)
  n_bad=0
  while read -r _ f; do
    [ -n "$f" ] || continue
    if [ -z "${TRACKED["$f"]+x}" ]; then
      echo "WARNING: MANIFEST lists an untracked file (Gate E will FAIL): $f" >&2
      n_bad=$((n_bad + 1))
    fi
  done < MANIFEST
  echo "MANIFEST git-tracking precheck: $n_bad untracked entr(ies)" >&2
fi

echo "MANIFEST written: $(wc -l < MANIFEST) rows (star-free, sha256sum -c compatible)"
