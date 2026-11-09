# Supplementary Material

**Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in Perioperative Acute Lung Injury: A Hypothesis-Generating Multi-Layer Analysis** — Yongxin Yang, B.M. (single author).

> **Status (2026-11-09).** Companion to the A-route manuscript v1.0. Every table below is either a byte-for-byte copy of a release-hashed artifact or a mechanical parse of a release-hashed audit document; `supplement_index.tsv` records the source path, shape and SHA-256 of each. No repository URL, version tag, Zenodo DOI, journal metric or journal-specific format is asserted here. Those fields remain open in `submission_checklist.md`.

## Contents

| Item | File | Rows | Source |
|---|---|---|---|
| Table S1 | `tableS1_panel_112.tsv` | 112 | `layer1/decode_mr_panel_estimates.tsv` |
| Table S2 | `tableS2_replication_64.tsv` | 64 | `layer1/decode_mr_replication.tsv` |
| Table S3 | `tableS3_ards_coloc_9.tsv` | 9 | `layer1/decode_coloc.tsv` |
| Table S4 | `tableS4_susie_ld_diagnostics.tsv` | 4 | `layer1/official_susie_ld_diagnostics.tsv` |
| Table S5 | `tableS5_coloc_style_deviations.tsv` | 5 | `W0_PROBE_RESULTS_2026-11-06.md` |
| Table S6 | `tableS6_official_vs_style.tsv` | 14 | `layer1/coloc_susie_official_vs_style.tsv` |
| Table S7 | `tableS7_nonukb_replication.tsv` | 34 | `layer1/decode_mr_nonukb.tsv` |
| Table S8 | `tableS8_layer2_overlap.tsv` | 21 | `layer2/overlap_permutation.tsv` |
| Table S9 | `tableS9_release_verification.tsv` | n/a | `n/a (verification protocol)` |
| Methods S1 | `methodsS1_amendments.md` | 2 amendment texts | `PROTOCOL_AMENDMENT_2026-11-07.md`, `PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md` |

**9 supplementary tables** are supplied; each row count above is read from `supplement_index.tsv`, not typed by hand. Every **statistical** value in this document resolves to a row of `supplementary_numeric_audit.tsv`; dates, version identifiers, table numbers and the 1000 Genomes proper name are not statistical claims.

## S1. Full MR panel (112 tests)

`tableS1_panel_112.tsv` reports all 112 tests without selection. The global multiplicity family is BH over the full panel; the within-tier families (CELL / DISEASE / INFLAMM / METAB) and the Bonferroni columns are retained so that no correction family is silently dropped. The 40 DISEASE rows contain 1 nominal hit(s) and 0 FDR survivor(s).

## S2. Full replication panel (64 rows)

`tableS2_replication_64.tsv` includes `source_overlap_snps`, `source_identical_pct` and `source_status`, which document the 24 rows flagged as byte-identical duplicate sources; 6 of them had nominal p < 0.05 and were withdrawn as spurious replications. The `p_BH64` column is the 2026-11-09 repaired version (index/write-back bug fixed upstream in `config/decode_mr_replication.py`); the per-row before/after evidence is in `layer1/replication_bh64_repair_audit.tsv`. 1 BH(64) FDR survivor(s) remain UK-Biobank-overlapping technical replications, not independent replications.

## S3. ARDS coloc rows (9)

`tableS3_ards_coloc_9.tsv` gives all 9 single-causal-model `coloc.abf` rows (PP.H4 from 0.0183934 to 0.103341). They are reported as INDETERMINATE in the main text; INDETERMINATE is not evidence of absence of colocalisation.

## S4. LD diagnostics (4 official-verification regions)

`tableS4_susie_ld_diagnostics.tsv` reproduces the symmetry, eigenvalue and near-positive-semidefinite checks. The 1000 Genomes EUR panel is a shared limitation of both the SuSiE-style decomposition and the official package run.

## S5. Implementation deviations (5)

`tableS5_coloc_style_deviations.tsv` is parsed from `W0_PROBE_RESULTS_2026-11-06.md` section 14.1 and asserted to contain exactly 5 rows. The SuSiE-style results must therefore be described as assumption-dependent. All 4 regions were subsequently re-run with the real official `coloc` 5.2.3 / `susieR` 0.14.2 packages; the official verdicts are in the main-text Table 2 and `layer1/coloc_susie_official_all_regions.tsv`. The 0.00423 CXCL8 difference between the two implementations must not be extrapolated to other regions.

## S6. Official-versus-style comparison checks

`tableS6_official_vs_style.tsv` records the official package versions and the comparison checks.

## S7. Genuinely non-UK-Biobank replication attempts (34 rows)

`tableS7_nonukb_replication.tsv` reports **all 34 rows without selection**. ENPP2 verdicts are heterogeneous across sources: the designated platelet replication target `PLT_Gieger2011` gives `p = 0.949776`, `NOT_replicated`, while 6 other rows in the panel carry `NOMINAL_REPLICATION` (4 ENPP2, 2 MMP9) for different platelet / white-cell / glycan sources. The complete table, not a single selected number, is the reportable unit; no independent replication of the colocalisation finding is claimed.

## S8. Layer 2 overlap, permutation and sensitivities

`tableS8_layer2_overlap.tsv` retains the primary Jaccard statistic, the 10,000-permutation result and every sensitivity row, including the NOT_EXECUTABLE ones. The permutation null distribution itself was not retained, so no null-density curve is supplied.

## S9. Release verification protocol

`tableS9_release_verification.tsv` lists the commands. It deliberately contains no row count, hash, tag or URL: those are release-time facts, and writing them into a hashed supplement would create a self-reference loop.

## Supplementary Methods S1. Post-hoc amendments (verbatim)

Both amendment texts are reproduced in full in `methodsS1_amendments.md`. The estimator contract amendment is dated 2026-11-07; the primary-question re-registration is dated 2026-11-08. Both occurred after all analyses were complete and are disclosed in the main-text Methods and Limitations. Neither changes any estimate, threshold or gate logic.

## Provenance and limitations of this supplement

- Generated by `draft/config/build_supplement.py`; re-running it is byte-idempotent and never re-runs an analysis.
- No individual-level MIMIC data are included (Layer 3 remained LOCKED and the zero-retention rule applies).
- No journal-specific structure, word limit, reference style or similarity report is asserted; see `submission_checklist.md`.
- The main manuscript deliberately contains no "Figure X shows..." claim; the figures are release-hashed drafting artefacts.
