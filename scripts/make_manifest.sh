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
  .github/workflows/release.yml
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
for g in layer1/*.tsv layer1/*.npz layer1/official_susie_*_LD.bin \
         layer2/*.tsv layer3/*.tsv \
         config/mimic_itemid_map.tsv; do
  [ -f "$g" ] || continue
  h="$(sha256sum "$g" | cut -d' ' -f1)"
  printf '%s  %s\n' "$h" "$g" >> MANIFEST
done

echo "MANIFEST written: $(wc -l < MANIFEST) rows (star-free, sha256sum -c compatible)"
