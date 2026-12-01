# PLOS ONE upload manifest — v2.11 submission copy

## Upload these files only

| PLOS file type | Local path | Note |
|---|---|---|
| Manuscript | `cxcl8-model-dependent-colocalization_submission_v2.11.docx` | Clean submission copy. **v2.11 differs from the archived v2.10 only in the Data-availability paragraph**, which now cites the 0.9.0 Zenodo deposit that actually holds v2.10 (`10.5281/zenodo.24720145`, 36,804,102 bytes, MD5 `0913f0475dec6d5fa7a71483b264a933`). No number, table, figure or SI file changed. v2.10 added the PLOS-required short title (71 characters, within the 100-character limit) to v2.9. Tables 1–5 are embedded as real Word tables (Table 4 carries OR point estimates). References 1–23 in first-appearance order; no conference-abstract citation (the human BALF evidence is cited to the M.Sc. thesis, ref 5). Funding and Competing interests declarations are in the manuscript. The independent panel (VA Million Veteran Program, eight European-ancestry trait files) covers 11 of the 13 pre-specified targets on the **same analyte**; a 12th (ENPP2–GlycA) could only be tested on a substituted analyte (HbA1c) and is reported as a negative control, not as a replication. Of the 11 same-analyte cells, 3 replicated nominally, none was direction-discordant, 8 were null, and no cell is both FDR-significant and robust to leave-one-out. Four of the 44 merged-panel cells pass BH at q < 0.05, three of them UK Biobank-containing; the single independent survivor is ENPP2–platelet (q = 1.96986e-05 over 44 cells, 5.82004e-06 over the 13 independent cells alone). Limitations item 4 states this census. No internal audit markers. |
| Cover Letter | `cover_letter.md` | ≤1 page. |
| Figure | `../figures/Fig1.png` | Label `Fig 1`; caption in manuscript. |
| Figure | `../figures/Fig2.png` | Label `Fig 2`. |
| Figure | `../figures/Fig3.png` | Label `Fig 3`. |
| Supporting Information | `supplementary/S1_Table.tsv` | Full 112-test panel. |
| Supporting Information | `supplementary/S2_Table.tsv` | Full 64-row replication panel. |
| Supporting Information | `supplementary/S3_Table.tsv` | Nine single-causal ARDS coloc rows. |
| Supporting Information | `supplementary/S4_Table.tsv` | LD diagnostics. |
| Supporting Information | `supplementary/S5_Table.tsv` | Five implementation deviations. |
| Supporting Information | `supplementary/S6_Table.tsv` | Official-versus-style checks. |
| Supporting Information | `supplementary/S7_Table.tsv` | All non-UKB replication attempts. |
| Supporting Information | `supplementary/S8_Table.tsv` | Layer 2 overlap metrics. |
| Supporting Information | `supplementary/S9_Table.tsv` | Release verification checklist. |
| Supporting Information | `supplementary/S1_Methods.md` | Post-hoc amendment texts. |
| Other | `ethics/PLOS_Human_Participants_Research_Checklist_2026_filled.pdf` | Completed form. |

**Do not upload the five main tables as separate files.** PLOS ONE requires main tables to be embedded in the manuscript file, directly after the paragraph of first citation. The DOCX already contains them.

## Main-table numbering in v2.11

| Label | Content | Underlying artifact |
|---|---|---|
| Table 1 | Official `coloc.susie` verdicts in four outcome-selected regions | `../tables/table2_official_coloc_regions.tsv` |
| Table 2 | Replication source-duplication audit | `../tables/table5_replication_audit.tsv` |
| Table 3 | Two-arm transcriptomic overlap, sensitivities and dataset status | `../tables/table4_layer2_overlap.tsv` |
| Table 4 | *cis* instruments, variance explained, MR estimates and power | `../tables/table1_instruments_and_power.tsv` |
| Table 5 | Correction families, explicitly separated | `../tables/table3_correction_families.tsv` |

## Enter directly in the submission form (not as files)

- **Data Availability Statement**: paste the paragraph from manuscript section "Data availability". Include the version DOI `10.5281/zenodo.24715689` (0.8.1, the first deposit that contains the Veteran panel), the concept DOI `10.5281/zenodo.24671639`, and the full MD5 `fd2e500c64b2d485a1cac43115e54513`.
- **Funding**: no specific funding received — declared in the manuscript (section 6) AND enter it in the submission form.
- **Competing Interests**: none declared — declared in the manuscript (section 6) AND enter it in the submission form.
- **Author contributions / CRediT**: single author, all categories listed in the manuscript.
- **Ethics**: not submitted for institutional review — the author's institution does not require review for secondary analyses of public, de-identified summary data; checklist uploaded as "Other".

## INTERNAL — DO NOT UPLOAD

The following files are project records, credentialing history, internal notes or superseded versions. Several contain personal email addresses, institutional contact details, token/secret descriptions or unreleased drafting history. They must not be attached to the PLOS submission.

- `cxcl8-model-dependent-colocalization_submission_v2.0.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.1.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.2.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.3.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.4.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.5.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.6.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.7.md` and `.docx` (superseded by v2.8; v2.7 is the manuscript archived inside the 0.8.1 deposit)
- `cxcl8-model-dependent-colocalization_submission_v2.8.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.9.md` and `.docx` (superseded by v2.11)
- `cxcl8-model-dependent-colocalization_submission_v2.10.md` and `.docx` (superseded by v2.11)
- `submission_checklist.md`
- `title_page.md`
- `word_counts.tsv`, `journal_target_metrics.json`
- `zenodo_deposit.json`
- `ethics/answers_2026-11-27.md`, `ethics/PLOS_Human_Participants_Research_Checklist_2026.pdf` (blank form)
- `docx_content_check.tsv`
- `../supplement/supplementary_material.md` (internal index; not journal-ready)
- `../supplement/methodsS1_amendments.md` (internal bilingual protocol record; use `supplementary/S1_Methods.md` instead)
- `../supplement/supplementary_numeric_audit.tsv` (internal traceability)
- Repository root: `MIMIC-IV_CREDENTIALING.md`, `author_verification_statement.md`, `GITHUB_DEPOSIT_SOP.md`, `EDITORIAL_REVIEW_ROUND1_2026-11-30.md`, `EDITORIAL_REVIEW_ROUND4_2026-11-30.md`, `EDITORIAL_REVIEW_ROUND8_2026-11-30.md`, `ROADMAP.md`, all `config/` build scripts and `gates/`.
