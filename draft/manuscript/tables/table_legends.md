# Table legends — FINAL v2.0 (2026-11-30)

All five main tables are **embedded in the submission manuscript** in the order of first citation. They were derived from archived `layer1/` and `layer2/` artifacts and from derived TSVs recomputed from those artifacts. No cell was typed by hand. The underlying TSVs remain in `draft/manuscript/tables/` for audit; they are **not** uploaded as separate table files.

## Table 1. Official `coloc.susie` verdicts in four outcome-selected regions

Underlying artifact: `table2_official_coloc_regions.tsv`. Four rows, one per region. `max_PP_H3` and `max_PP_H4` are maxima over credible-set pairs, not region-level posterior probabilities. Two regions have zero evaluable pairs and are `INDETERMINATE_no_credible_set_official`; INDETERMINATE must never be written as "no colocalisation". The region set was selected on outcome-side signal and is exploratory.

## Table 2. Replication source-duplication audit

Underlying artifact: `table5_replication_audit.tsv`. The display table summarises the recomputed audit: 64 tests, 24 duplicate-source rows, 6 withdrawn nominal p values, 3 duplicate accession pairs, 12 pre-specified targets, 5 distinct-source targets (2 with no usable instrument), 2 nominal replications, minimum BH(64) q = 1.6555584×10⁻⁵, one technical FDR survivor, and zero post-repair q mismatches. The full 64-row panel is S2 Table. The BH(64) denominator retained all 64 pre-specified cells, including the 24 withdrawn rows; this is conservative. The survivor overlaps UK Biobank and is not independent-sample replication.

## Table 3. Two-arm transcriptomic overlap, sensitivities and dataset status

Underlying artifact: `table4_layer2_overlap.tsv`. The primary Jaccard is 0.265927977839335 with 10,000 size-matched permutations (seed 20261107). Permutation p = 9.999×10⁻⁵ equals the resolution floor and is reported as p ≤ 1×10⁻⁴, never as an exact p. Three sensitivities were executed (timepoint, platform, drop-GSE9368); tissue/cell and species matching are `NOT_EXECUTABLE`. CPB effective n = 5 patients, not 10 samples. The null distribution is degenerate at zero. Dataset status: OLV includes GSE9314, GSE9368, GSE11434, GSE11662, GSE18341 and GSE86229; GSE85269 was excluded for missing probe annotation. CPB includes GSE143780; GSE297377 was excluded for a truncated RAW.tar and GSE262146 was not executable.

## Table 4. *cis* instruments, variance explained, MR estimates and power

Underlying artifact: `table1_instruments_and_power.tsv`. Eight protein rows. Per-protein `n_iv`, method, `analysis_role`, beta/SE/p, OR and 95% CI come from `layer1/mr_pqtl_ards.tsv`; `R2_combined` and `mrnd_min_OR` come from the `CURRENT_GCST90700332` rows of `layer1/decode_ards_power_forecast.tsv`; clumped lead counts come from `layer1/decode_cis_clumped.tsv` (19 leads total). PSME2 is EXPLORATORY_ONLY. Power projections are in the table footnote and are projections, not observed data.

## Table 5. Correction families, explicitly separated

Underlying artifact: `table3_correction_families.tsv`. The display table reports the historical 8-protein IVW family, the amended 7-protein primary family, the parallel strict single-lead Wald family, the historical strict Wald family, the global BH(112) panel and the BH(64) replication family. The historical minimum Bonferroni is 0.93060432531161597, not 1. The historical and amended families share a minimum BH q because the largest p value sets the reverse cumulative minimum in both; this does not imply pooling. BH(64) is a separate replication family with one technical survivor.
