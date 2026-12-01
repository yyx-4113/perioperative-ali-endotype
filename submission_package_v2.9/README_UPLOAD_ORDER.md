# PLOS ONE upload package - submission copy v2.9

Built by `config/build_upload_package_v29.py` on 2026-12-01. Every file below was verified against the manuscript, the Zenodo deposit record and the figure specifications before being copied; nothing here was placed by hand.

## 1. Upload order and item types

In Editorial Manager choose **Submit New Manuscript**, then upload each file with the Item Type shown. The order is the order of the table.

| # | File | Item Type | Description to enter |
|---|---|---|---|
| 1 | `Cover_Letter.docx` | Cover Letter | Cover letter |
| 2 | `model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.9.docx` | Manuscript | Manuscript (title page, abstract, body, references, SI captions) |
| 3 | `Fig1.tif` | Figure | Fig 1. 2250 x 1575 px, 300 dpi, TIFF, 0.3 MB |
| 4 | `Fig2.tif` | Figure | Fig 2. 2250 x 1350 px, 300 dpi, TIFF, 0.1 MB |
| 5 | `Fig3.tif` | Figure | Fig 3. 2250 x 1425 px, 300 dpi, TIFF, 0.1 MB |
| 6 | `S1_Table.xlsx` | Supporting Information | S1 Table (112 data rows) |
| 7 | `S2_Table.xlsx` | Supporting Information | S2 Table (64 data rows) |
| 8 | `S3_Table.xlsx` | Supporting Information | S3 Table (9 data rows) |
| 9 | `S4_Table.xlsx` | Supporting Information | S4 Table (4 data rows) |
| 10 | `S5_Table.xlsx` | Supporting Information | S5 Table (5 data rows) |
| 11 | `S6_Table.xlsx` | Supporting Information | S6 Table (14 data rows) |
| 12 | `S7_Table.xlsx` | Supporting Information | S7 Table (47 data rows) |
| 13 | `S8_Table.xlsx` | Supporting Information | S8 Table (21 data rows) |
| 14 | `S9_Table.xlsx` | Supporting Information | S9 Table (5 data rows) |
| 15 | `S1_Methods.docx` | Supporting Information | S1 Methods (post-hoc amendment record) |
| 16 | `Human_Participants_Research_Checklist.pdf` | Other | Completed PLOS Human Participants Research Checklist |

Figures keep the exact names `Fig1.tif`-`Fig3.tif` because PLOS requires the file name to match the caption label and the in-text citation. Do not rename them.

Supplementary tables are `.xlsx` with every cell stored as text, so the reported digits (`5.82004e-06`, `0.968144991843966`) are not reformatted by a spreadsheet engine. The `.tsv` sources remain in the repository.

## 2. Article metadata

**Article type.** Research Article

**Title.** Model-Dependent Colocalization of a CXCL8 *cis*-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury

**Corresponding author.** Yongxin Yang, 960856791@qq.com, ORCID 0009-0004-9698-6552

**Affiliation.** The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China

**Suggested keywords.** colocalisation; Mendelian randomisation; *cis*-pQTL; acute respiratory distress syndrome; perioperative lung injury; reproducibility; pseudo-replication

**Suggested category.** Research Article > Genetics and Genomics, or Medicine and Health Sciences > Anesthesiology and Pain Management

## 3. Statements to paste verbatim

These are the sentences that appear in the manuscript. Pasting anything else creates a discrepancy the technical check will flag.

**Data Availability**

> All analysis code, derived summary statistics and audit
artefacts for the Layer 1–2 analysis and its Veteran-cohort replication panel
are archived at Zenodo as version 0.8.1 (DOI 10.5281/zenodo.24715689;
archived source package, 32,880,878 bytes, MD5
3082390b26906ccdf19df27bb5ee8b50). The concept DOI 10.5281/zenodo.24671639
resolves to the latest version of the same deposit. Version 0.5.1 (DOI
10.5281/zenodo.24673454), cited in earlier drafts, predates that panel and
is superseded. The panel, its eight GWAS Catalog inputs, the merged 44-cell
table, the leave-one-out tables and every generating script are archived in
the source repository at tag v0.8.1-zenodo-archive-v2.7
(https://github.com/yyx-4113/perioperative-ali-endotype/tree/v0.8.1-zenodo-archive-v2.7,
MIT licence), which is the exact code state that produced every number in this
manuscript. The manuscript inside that archive is version 2.7. This copy
carries the same numbers and differs from it in this paragraph and in wording
only. Public inputs are deCODE, UK Biobank and INTERVAL plasma-proteome pQTL
summary statistics; OpenGWAS/IEU GWAS summary statistics; the Guillen-Guio
2025 ARDS GWAS (GWAS Catalog GCST90700332); the Million Veteran Program
European-ancestry summary statistics for platelet count (GCST90476296), white
blood cell count (GCST90476451), neutrophil count (GCST90475526), lymphocyte
count (GCST90475423), C-reactive protein (GCST90476643), HbA1c (GCST90475091),
ferritin (GCST90475311) and PheCode 994.2 sepsis (GCST90479342); GEO series
GSE143780 (CPB); and GEO series GSE9314, GSE9368, GSE11434, GSE11662, GSE18341
and GSE86229 (OLV). GSE85269, GSE297377 and GSE262146 were assessed but not
analysed, for the reasons stated in the Results and Limitations. No
individual-level or protected health data and no MIMIC-IV data were used.
Every archived artefact is listed with a SHA-256 checksum in the MANIFEST
included in the archive. Release verification commands are in S9 Table.

**Ethics statement**

> The study was not submitted for institutional review: it analysed only public, de-identified summary-level and transcriptomic data, and the author's institution does not require review for secondary analyses of such data. No participants were recruited, no specimens were collected and no identifiable individual-level data were accessed. The originating studies obtained their own ethics approvals and informed consent.

**Funding**

> The author received no specific funding for this work.

**Competing interests**

> The author has declared that no competing interests exist.

## 4. In-system questions that are easy to get wrong

- **"Did you use or generate research data?"** Answer **Yes**. The manuscript reports analyses of public research data (GWAS/pQTL summary statistics, GEO transcriptomes). Answering "No" would mean "this manuscript reports no data generation or analysis", which contradicts the Results and is a routine cause of return.

- **Data availability**: choose that the data are already available in a public repository, and give the Zenodo version DOI `10.5281/zenodo.24715689` plus the concept DOI `10.5281/zenodo.24671639`. Version 0.8.1 is the first deposit that contains the Veteran-cohort replication panel.

- **Preprint**: not posted. **Related manuscripts**: none. **Opposed reviewers**: none declared.

## 5. What is deliberately NOT in this folder

- No MIMIC-IV data or derived patient-level tables: credentialed access was declined and the protocol's G2 No-Go branch applies.
- No internal audit trail (`EDITORIAL_REVIEW_*`, `ROADMAP.md`, `submission_checklist.md`, `word_counts.tsv`, `zenodo_deposit.json`, `UPLOAD_MANIFEST.md`). These contain drafting history and are not journal-facing.
- No `.md` sources: the manuscript and S1 Methods are uploaded as DOCX.

## 6. Where to submit

PLOS ONE uses Aries Editorial Manager. Entry point (verified live on 2026-12-01: the login page identifies itself as PLOS ONE):

<https://www.editorialmanager.com/pone>

The journal's own step-by-step guide is at <https://journals.plos.org/plosone/s/submit-now>. You will need an Editorial Manager account registered to the corresponding email; ORCID `0009-0004-9698-6552` should be linked to it so the author record matches the manuscript.

## 7. Build-time verification summary

| Check | Result |
|---|---|
| Manuscript DOCX present and v2.9 | yes |
| Figures | 3 TIFF, 300 dpi, 2250 px wide, <= 1 MB each |
| Supporting information | 9 tables + S1 Methods, every caption matched to a file |
| DOIs printed in the package | all in the recorded lineage; version DOI `10.5281/zenodo.24715689` present |
