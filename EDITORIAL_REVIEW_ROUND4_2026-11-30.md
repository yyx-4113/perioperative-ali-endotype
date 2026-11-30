# Editorial review — Round 4 (2026-11-30)

**Manuscript.** *Model-Dependent Colocalization of a CXCL8 cis-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury*

**Decision.** Major revision at the start of the round. The revised v2.1 is judged **ready for external review**. This is a manuscript-quality judgement, not a prediction or guarantee of acceptance by PLOS ONE.

## 1. Panel

| Role | Focus | Verdict on v2.0 |
|---|---|---|
| Editor-in-chief (PLOS production) | File structure, tables, figures, references, submission-system fields | Major revision |
| Statistical geneticist / MR | Instruments, estimator contract, power, multiplicity | Minor-to-major revision |
| Colocalisation methodologist | coloc.abf vs coloc.susie, credible sets, LD, priors | Minor revision |
| Transcriptomics / reproducibility | Layer 2 design, permutation null, dataset accounting | Major revision |
| Reporting and ethics | STROBE-MR, post-hoc disclosure, ethics, data availability | Major revision |
| Data steward | Zenodo record, checksums, SI files, internal-ledger leakage | Critical |

## 2. Critical findings

### C1. Main tables were not in the manuscript

PLOS ONE states: “Place each table in your manuscript file directly after the paragraph in which it is first cited (read order). **Do not submit your tables in separate files.**” v2.0 cited Tables 1–5 but uploaded TSVs and contained no tables in the manuscript. This alone would fail production screening.

**Fix.** v2.1 embeds five real Word tables in the DOCX, each after its first-citing paragraph. The DOCX builder now creates Word table objects, not flattened text. The full 64-row replication panel and other large source tables remain in S1–S9.

### C2. Supporting Information had no item-level captions and sat in the wrong place

v2.0 had one generic paragraph before the Data availability section. PLOS requires item captions at the end of the manuscript, each with an S-number and title. The internal supplement index also carried the old title, “B.M.”, a 2026-11-09 status block and an assertion that the manuscript contained no “Figure X shows” sentence, which was false after v2.0 added “Fig 1 shows…”.

**Fix.** v2.1 moves Supporting Information after the references and provides S1–S9 Table captions plus S1 Methods. The journal upload uses a new, English-only `supplementary/` set; the internal bilingual protocol file is explicitly excluded.

### C3. Figure 1 still carried an internal project marker

The figure said `G2 = No-Go` and `credentialing refused`, while the manuscript said `declined`. “G2” is an internal protocol branch and has no meaning to a reader.

**Fix.** Figure 1 now says `credentialing declined 2026-11-17; no DUA`, `no MIMIC-IV data`, and `Primary question reformulated POST HOC`. The phrase `4 high-signal regions` was changed to `4 outcome-selected regions` to match the disclosure.

### C4. Layer 2 dataset accounting was internally inconsistent

Results said “7 datasets assessed, 6 included; one excluded”. Limitations said “Three GEO datasets were excluded (GSE85269, GSE297377, GSE262146)”. Data availability assigned GSE297377 to the OLV arm. The source status table shows GSE297377 and GSE262146 are **CPB** datasets, and GSE262146 is `NOT_EXECUTABLE`, not “excluded”.

**Fix.** Results now states: OLV 7 assessed / 6 included, GSE85269 excluded for missing annotation; GSE297377 (CPB) excluded for truncated RAW.tar; GSE262146 (CPB single-nucleus) considered but not executable. Limitations uses the same three categories. Data availability lists only the six OLV series actually analysed and the CPB series GSE143780, and names the three assessed-but-unused series separately.

### C5. Data availability statement was not executable

The MD5 ended in an ellipsis (`fd2e500c…`), “at the cited tag” referred to a tag that no longer appeared in the text, and the GEO list included excluded series as if they were inputs.

**Fix.** v2.1 prints the full MD5 `fd2e500c64b2d485a1cac43115e54513`, says “in the MANIFEST included in the archive”, and separates analysed from assessed-but-unused GEO series. The DOI pair is unchanged.

## 3. Major findings

| # | Finding | Fix in v2.1 |
|---|---|---|
| M1 | Reference list used `[1].`; PLOS uses `1.` | Converted the reference list to PLOS numeric style; in-text citations remain bracketed. |
| M2 | Table numbering did not follow first citation logic: Table 1 was an instruments table cited inside a colocalisation paragraph | Renumbered by Results order: 1 coloc, 2 replication, 3 Layer 2, 4 instruments/power, 5 correction families. |
| M3 | Table 5 displayed `13.0000` as the BH(112) “minimum p” (the source cell was a count of nominal hits, not a p value) | Replaced with the actual minimum p (0.000942), q 0.1055, and the BH(64) values in scientific notation. |
| M4 | Table 3 exposed `[EXECUTED]`, `PROTOCOL 5.3`, `G0` and truncated details mid-word | Replaced with curated, journal-readable detail; no internal protocol labels. |
| M5 | Table 1 footnote sent readers to S3 Table for full official values; S3 contains the single-causal ARDS rows, not the official multi-signal values | Footnote now points to the Results and the archived region-level table. |
| M6 | Figure 2 caption said “blank cells are pairs absent” although all 18 displayed cells were filled | Caption now says outcome credible-set index 4 is absent and all 18 evaluable pairs are shown. |
| M7 | “Order follows the re-registered evidence tiers” implied a prospective registration that did not occur | Changed to “Order follows the evidence tiers”; “originally registered” changed to “originally planned”; “registered seven-step chain” changed to “pre-specified”. |
| M8 | Cover letter said amendments were disclosed “verbatim in the manuscript”; the manuscript summarises them | Cover letter now says “summarised in the manuscript and reproduced in S1 Methods”. |
| M9 | Table 2 claimed “all 64 tests are reported (Table 3)” while the display table was a summary | Text now says all 64 are in S2 Table; Table 2 is explicitly a summary. |
| M10 | Table 4 caption contained nested Markdown italics, which the DOCX builder rendered literally | Removed nested emphasis from the caption; `cis` is plain in the table title. |

## 4. What was deliberately not changed

- No estimate, standard error, p value, odds ratio, credible-set posterior, Jaccard value, permutation count or correction threshold was changed.
- The ARDS null, the CXCL8–neutrophil pair, the ENPP2–platelet H3 result, the duplicate-source audit and the underpowered boundary remain exactly as reported.
- The post-hoc status remains explicit. The paper still does not claim ARDS causality, endotype validation, or independent replication.
- No new analysis was run to manufacture a positive result.

## 5. Independent verification performed in this round

- Re-opened the v2.1 DOCX and counted five Word tables; checked the first table has 10 columns and the fourth has 9.
- Re-parsed all 22 references from the reference section; confirmed `1.`–`22.` contiguous and no bracketed list numbers.
- Confirmed all 22 references are cited in the body.
- Confirmed S1–S9 Table and S1 Methods captions each occur once, after the references.
- Confirmed the full MD5 and both DOI forms are present.
- Confirmed the Layer 2 text contains “7 datasets assessed, 6 included”, identifies GSE297377 as CPB, and no longer contains “Three GEO datasets were excluded”.
- Confirmed Figure 1 source no longer contains `G2` or `refused`; visual check of the regenerated PNG.
- Confirmed Table 5 no longer contains `13.0000`.

## 6. Residual author-only actions

1. Upload the v2.1 DOCX, cover letter, Fig1–Fig3, the ten supplementary files and the filled ethics checklist.
2. Enter the Data Availability Statement, Funding, Competing Interests, CRediT and ethics attestation in the submission system.
3. Confirm the main-table numbering against `UPLOAD_MANIFEST.md` (the five tables are embedded; do not upload the TSVs as main tables).
4. Complete the competitor-status manual check and the author identity/ethics attestation.

## 7. Conclusion

The manuscript is now structurally submittable to PLOS ONE and is judged ready for external review. The scientific claim remains deliberately limited: a methodological, hypothesis-generating re-analysis with an underpowered ARDS endpoint. Acceptance will depend on peer review and editorial judgement, and cannot be guaranteed by any pre-submission audit.
