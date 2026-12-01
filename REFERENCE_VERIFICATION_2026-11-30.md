# Reference verification ledger — v2.1 (2026-11-30)

Scope: every one of the 22 references in
`draft/manuscript/submission/model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.1.md`
was re-resolved against an external registry, and every in-text use of
`[4]`, `[5]`, `[15]`, `[22]` was checked against the cited source's own abstract.

Verification channels: Crossref `api.crossref.org/works/<DOI>`,
NCBI E-utilities `esummary`/`efetch` (PMID → DOI cross-check),
and the University of Manitoba MSpace DSpace record for the thesis.

## 1. Bibliographic resolution — 22/22 correct

| # | First author | Journal, year;vol:pages | DOI resolves | PMID ↔ DOI |
|---|---|---|---|---|
| 1 | ARDS Definition Task Force | JAMA 2012;307:2526-2533 | ✅ | ✅ 22797452 |
| 2 | Bellani G | JAMA 2016;315:788-800 | ✅ | ✅ 26903337 |
| 3 | Wang Y | Int J Surg 2023;109:2561-2573 | ✅ | ✅ 37528797 |
| 4 | Du M | Intensive Care Med 2021;47:761-771 | ✅ | ✅ 34032881 |
| 5 | Chernet D | Am J Respir Crit Care Med 2026;212(Suppl 1) | ✅ | no PMID (abstract) |
| 6 | Ferkingstad E | Nat Genet 2021;53:1712-1721 | ✅ | ✅ 34857953 |
| 7 | Sun BB | Nature 2018;558:73-79 | ✅ | ✅ 29875488 |
| 8 | Sun BB | Nature 2023;622:329-338 | ✅ | ✅ 37794186 |
| 9 | Sollis E | Nucleic Acids Res 2023;51:D977-D985 | ✅ | ✅ 36350656 |
| 10 | Hemani G | Elife 2018;7:e34408 | ✅ | ✅ 29846171 |
| 11 | Skrivankova VW | JAMA 2021;326:1614-1621 | ✅ | ✅ 34698778 |
| 12 | Giambartolomei C | PLoS Genet 2014;10:e1004383 | ✅ | ✅ 24830394 |
| 13 | Wang G | J R Stat Soc B 2020;82:1273-1300 | ✅ | ✅ 37220626 |
| 14 | Boyle EA | Cell 2017;169:1177-1186 | ✅ | ✅ 28622505 |
| 15 | Brion MJA | Int J Epidemiol 2013;42:1497-1501 | ✅ | ✅ 24159078 |
| 16 | 1000 Genomes Consortium | Nature 2015;526:68-74 | ✅ | ✅ 26432245 |
| 17 | Guillen-Guio B | EBioMedicine 2025;120:105951 | ✅ | ✅ 41033104 |
| 18 | Benjamini Y | J R Stat Soc B 1995;57:289-300 | ✅ | no PMID (pre-PubMed) |
| 19 | Ritchie ME | Nucleic Acids Res 2015;43:e47 | ✅ | ✅ 25605792 |
| 20 | Wu T | Innovation (Camb) 2021;2:100141 | ✅ | ✅ 34557778 |
| 21 | Liu W | Cureus 2026;18:e112627 | ✅ | ✅ 42597971 |
| 22 | Chernet D | M.Sc. thesis, Univ. of Manitoba, 2026 | handle resolves | no DOI/PMID |

**Result: 19/19 PMIDs map to exactly the listed DOI. Zero mismatches.**

## 2. Content checks on the four load-bearing references

### [4] Du 2021, *Intensive Care Med* — TWO defects found

PubMed abstract: ARDS GWAS **meta-analysis of 1,250 European cases / 1,583
controls** and 387/387 African-American; lead locus rs7967111 at 12p13.2
(BORCS5/DUSP16); MR on 114 candidate factors.

- **Defect (fixed).** The Introduction described `[4]` as an “integrative omics
  study” that “proposed molecular subphenotypes”. The paper proposes a
  susceptibility locus and candidate genes; it does not define subphenotypes.
  Rewritten to “nominated a susceptibility locus and candidate genes”.
- **Defect (fixed).** Both the Introduction and §“What would change the
  conclusion” said “a larger study exists”. `[4]` has more **cases**
  (1,250 > 716) but far fewer **controls** (1,583 < 4,399), so total N is
  smaller (2,833 vs 5,115). The adjective was replaced with both denominators,
  and the availability claim was restated as “were not publicly available to us”
  rather than an unverifiable assertion about the world.

### [5] Chernet 2026, ATS abstract — claim VERIFIED TRUE

The thesis abstract (same study) states verbatim: *“Autotaxin (ENPP2) and
proteasome activator complex subunit 2 (PSME2) proteins were notably upregulated
in postoperative respiratory failure cases post- vs. pre-OLV BALF.”* Nested
case-control: **14 cases / 27 controls within 556 consecutive patients**, BALF
plus arterial plasma, DIA LC-MS/MS. The manuscript's sentence — increased ENPP2
and PSME2 in bronchoalveolar lavage fluid after OLV in patients who developed
postoperative respiratory failure — is accurate.

- **Defect (fixed).** The reference entry was indistinguishable from a full
  research article. Now flagged `[abstract]`; volume style normalised to
  `212(Suppl 1)`.

### [15] Brion 2013, *Int J Epidemiol* — correct, and load-bearing

Power calculation for MR; verified 2013;42:1497-1501, PMID 24159078. This is the
method `[15]` is cited for at the point where binary-outcome power is invoked.
Byline is Marie-Jo A. Brion, so initials are `Brion MJA` (Crossref renders
“Brion MA”, PubMed “Brion MJ”).

### [22] Chernet M.Sc. thesis — verified, format corrected

MSpace record: *Effect of one-lung ventilation in developing postoperative
respiratory failure after lung resection surgery*, Chernet, Dagem,
**Master of Science (M.Sc.)**, University of Manitoba, issued 2026-08-15,
handle `1993/39952`, item `a90a6e92-…`.

- **Defect (fixed).** Entry read `[thesis]. 2026. <handle>` and carried an
  editorial note (“Reports the same nested case-control study as reference 5,
  not an independent replication”). A reference list is not the place for
  editorial commentary. Now uses the PLOS thesis example —
  `M.Sc. Thesis, University of Manitoba. 2026. Available from: <handle>` — and
  the shared-study disclosure was moved into the Discussion sentence itself.

## 3. Other defects found while verifying

| Defect | Evidence | Fix |
|---|---|---|
| `[21]` described as having “reused overlapping GEO datasets” | Its abstract reports **seven mouse lung datasets integrated after normalisation and batch correction**; no overlap analysis is reported, and none was performed here | Rewritten to “integrated seven mouse lung transcriptomic datasets”. The previous wording was an unverified criticism of another group's methods |
| “the CAPS cohort” attributed to `[3]` | `[3]` (Wang 2023) built a CPB-ARDS nomogram deployed as the web app `CAPS_DynNomapp_WY`; CAPS names the **model**, not a cohort, and the acronym is never expanded in the manuscript | Replaced with “a prospective CPB cohort built a plasma proteomic prediction model”; “external validation of CAPS” → “external validation of that model” |
| Author truncation: 3 authors + et al. throughout | PLOS: *“first six authors, et al.”* | All 22 entries rebuilt from registry author lists: six named authors then et al. |
| Probability interval written `[0, 0]` (2 places) | Reads as a citation; PLOS production would flag it | Rewritten as “0 to 0” / “95% interval 0 to 0” |
| **DOCX published body prose as ~73-character paragraphs** | The Markdown is hard-wrapped; the builder emitted one Word paragraph per source line. 509 paragraphs instead of ~130 | Builder now joins continuation lines into single paragraphs (restoring hyphen-broken words), keeps headings/tables/list items separate, and treats short bold labels (`**Author.**`) as paragraph starts |
| Literal backticks in the Table 1 caption | Bold-span branch of the inline parser kept nested backticks; `Table 1. Official \`coloc.susie\` verdicts…` appeared in the Word file | Backticks stripped in every branch; inline code spans rendered in body font |

## 4. Verification status after rebuild

- Gate A / B / C / E: PASS
- Gate D: **128 PASS / 0 FAIL** (13 new `r7_*` assertions)
- MANIFEST: 267 rows; counters A72/A73/A74 = 267 / 271 / 14
- DOCX: 132 paragraphs (was 509), 5 Word tables, 0 backticks, references 1–22,
  abstract 299 words

Authoritative machine-readable source for the reference list:
`draft/manuscript/references_verified_final.tsv` (22 rows with DOI, PMID,
verification channel and date). The builder reads this table rather than
inheriting reference text from upstream drafts.

## 5. Round 8 addendum (2026-12-01): ordering, one missing entry, one new check

The list above was correct entry by entry, but not as a *list*.

- **Order.** The thesis (old 22) was cited in the Introduction ("companion thesis
  (reference 22)"), before old references 16-21, so the numbering was not in
  order of first appearance. Renumbered for v2.2: thesis 22->6, old 6-20 -> 7-21,
  Liu 21->23.
- **Missing entry.** Gieger 2011, the source of the only genuinely non-UK-Biobank
  replication attempt (`ieu-a-1008`, S7 Table), was named in the Results without
  a reference. Added as 22 and re-resolved: Crossref 10.1038/nature10659,
  Nature 2011;480:201-208, PMID 22139419 (PubMed esearch by DOI).
- **Registry fact used in R8-6.** GWAS Catalog `GCST012418` (Du 2021) returns
  `1,250 European ancestry cases, 1,583 European ancestry controls, 387 African
  American cases, 387 African American controls` and
  `full_summary_stats_available: false`. Both numbers in the manuscript were
  therefore true; they are now stated together, and the availability claim cites
  the registry field rather than the authors' experience.

Authoritative table for v2.2: `draft/manuscript/references_verified_final_v2.tsv`
(23 rows, one `renumbered` note per moved entry). The v2.1 table is kept unchanged
so the v2.1 build remains reproducible.

## 6. Round 9 addendum (2026-12-01): the ATS abstract is removed, not re-labelled

The abstract (old ref 5, `10.1093/ajrccm/aamag162.4663`) was the only indexed
source for the human BALF ENPP2/PSME2 observation. Search before removal:

| Channel | Query | Hits | Full article for this study? |
|---|---|---|---|
| Crossref | author=Chernet, bibliographic=one-lung ventilation proteomic postoperative respiratory failure | 29 | No - only the abstract itself matches topically |
| PubMed | `Chernet D[Author]` | 2 | No - 2026 porcine lipidomics (IJMS, PMID 42352953) and an unrelated 2022 record |
| PubMed | one-lung ventilation AND proteomic*, 2024-2027 | 8 | No - none is a human BALF study of postoperative respiratory failure |

The group's only full peer-reviewed paper on this model is the porcine
*lipidomic* study, which cannot carry a human BALF protein claim. The abstract
was therefore deleted rather than dressed up as a journal article, and the
M.Sc. thesis (`1993/39952`, full text, methods and data included) became the
sole human source at reference 5. Renumbering: thesis 6->5, old 7..22 -> 6..21,
Liu 23->22. Authoritative table: `references_verified_final_v3.tsv` (22 rows).

## 7. Round 10 addendum (2026-12-01): what the single independent test can carry

Reference numbering did not change in this round. What changed is the sentence
that describes the only estimable independent non-UK-Biobank result.

`S7_Table.tsv` contains 34 rows in four source tiers, but exactly one row is
both `INDEPENDENT_NON_UKB` and estimable: ENPP2-PLT against Gieger 2011
(`ieu-a-1008`), 3 of 5 instruments, n = 66,867, p = 0.949776. The other two
independent-tier rows (HMOX1-FER, TLR2-FER against `ieu-a-1050`) have no
instrument coverage and produce no estimate.

That single cell is a wide null: b = -0.34327415, SE = 5.44978548, so the 95%
CI is -11.02 to +10.34 on that study's platelet scale. Limitations item 4 now
states this, names the n = 1 structure (one cohort, one outcome, 3 of 5
instruments) and calls the result an absence of evidence rather than a failed
replication. Every number is read from the artefact at build time.

## 8. Round 11 addendum (2026-12-01): the independent cohort that does exist

Round 10 said no accessible non-UK-Biobank cohort could carry the replication.
That was wrong, and the correction is worth recording because of why it was
wrong: the search had been limited to OpenGWAS, whose token had expired, while
the data were in the GWAS Catalog all along.

Source: Verma A et al. Science 2024;385(6706):eadj1182 (PMID 39024449), VA
Million Veteran Program, GWAS Catalog GCST90476296, platelet count (maximum of
repeated measures, inverse-normal transformed), 406,601 European-ancestry
participants. File md5 017d9cb9ffd59159e1a7cfe6357bcec3, 611,797,086 bytes.
The abstract states the cohort is 635,969 VA participants; no UK Biobank
contribution.

Result, with the three checks that constrain how it may be described:

| Quantity | Value |
|---|---|
| Fixed-effect IVW | b = -0.0797, 95% CI -0.1107 to -0.0488, p = 4.47695e-07 |
| Heterogeneity | Q = 14.608 (4 df, p = 0.0056), I2 = 72.6% |
| Random effects | p = 0.00826 |
| BH over the 33 estimable panel cells | q = 1.47739e-05 |
| Leave-one-out, drop rs7829390 | b = -0.0423, p = 0.164 |
| Leave-one-out, drop rs10109973 | Q p = 0.321, p = 5.10e-09 |

The cell survives FDR and fails leave-one-out at the same time. Both facts are
reported; the prose calls it direction-concordant and instrument-driven, never
"replicated". Reference 22 is new (Verma 2024, verified via Crossref and
PubMed); Liu moves to 23. S7 now has 35 rows and its q column is recomputed
over 33 estimable cells rather than inherited.

## 9. Round 12 addendum (2026-12-01): the independent panel is a panel, not a cell

Round 11 could test one target outside UK Biobank and deCODE. Round 12 adds the
seven remaining Veteran-cohort traits, so 12 of the 13 pre-specified targets now
have an independent test. Reference numbering is unchanged.

| Trait | Accession | n | Bytes | md5 |
|---|---|---|---|---|
| WBC (max of repeats) | GCST90476451 | 380,686 | 611,578,062 | 257499ed54adcef818087ff5653fbb1b |
| Neutrophil, absolute | GCST90475526 | 274,370 | 610,082,694 | 25fbcd03a269803852b27fd510119548 |
| Lymphocyte, absolute | GCST90475423 | 253,142 | 612,379,415 | 8dd2af7066f28bbb803d05d3445aac93 |
| CRP, mg/L | GCST90476643 | 26,548 | 532,486,762 | 478241302dce79c6feecbbc23f4e0c64 |
| HbA1c | GCST90475091 | 338,857 | 611,465,535 | d089996f87a3efcbe587d9d998294005 |
| Ferritin | GCST90475311 | 89,503 | 608,991,140 | a3def91dbaeb0cda30bdba1d26a3d929 |
| Sepsis (PheCode 994.2) | GCST90479342 | 437,133 | 1,046,606,926 | 48f49b5463277b048854d372b983628f |

Result: 12 estimable cells, 3 nominal in the discovery direction (ENPP2-platelet
p = 4.47695e-07; MMP9-neutrophil p = 0.027668; MMP9-WBC p = 0.040154), 1 nominal
in the opposite direction (ENPP2-HbA1c p = 0.025940), 8 null, 1 without
instrument coverage. Over the merged panel's 44 estimable cells only
ENPP2-platelet survives BH (q = 1.96986e-05), and it fails leave-one-out.

Two structural facts govern how this may be described. Six of the twelve cells
rest on a single clumped variant, so their estimate is one Wald ratio with no
internal check, and that includes two of the three nominal hits. Of the six cells
with three to five instruments, the only nominally significant one is
instrument-driven. No cell meets both criteria.

The opposite-direction result is reported because omitting it would be
selective: the discovery estimate for ENPP2-HbA1c is -0.0633 and the Veteran
estimate is +0.0350 at p = 0.0259, from five instruments with I2 = 76.2%.
