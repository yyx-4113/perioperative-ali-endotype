# Editorial review — Round 8 (2026-11-30/12-01)

Manuscript: `draft/manuscript/submission/model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.2.md`
Prior copy: v2.1 (v0.7.3). This round re-read the manuscript **against its own artifacts**
(layer1 TSVs, S2 table, GWAS Catalog API) and against PLOS ONE production rules,
not against the previous review's checklist.

## Panel

| Reviewer | Mandate | Result |
|---|---|---|
| Production editor | PLOS layout, declarations, reference style/order | 4 defects (R8-2, R8-3, R8-4, R8-5) |
| Statistical reviewer | Does every quoted number trace to an artifact? Independent recomputation | 1 defect (R8-2) + all recomputations match |
| Methods reviewer | Is every script/step named and reproducible? | 1 defect (R8-1) |
| Reference auditor | Registry re-resolution of every entry + first-appearance order | 2 defects (R8-3, R8-4); 23/23 entries now resolve |
| Language/citation reviewer | Unsupported naming of studies without references; denominator consistency | 1 defect (R8-6) |

## Defects found and fixed

| ID | Severity | Defect | Evidence | Fix |
|---|---|---|---|---|
| R8-1 | High (reproducibility) | Limitations item 5 read "A rank/index misalignment in ⟨blank⟩ had scrambled the stored BH(64) column" — the script name had been lost, so the disclosure named no artifact | v2.1 line 472-474 vs `W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` §3 | Restored `config/decode_mr_replication.py`; gate `r8_limitations_names_repaired_script` |
| R8-2 | High (data presentation) | Table 4's "OR (95% CI)" column printed only the CI ("0.286–1.848"); all eight OR point estimates (0.727 … 3.179) were dropped, so no reader could see the direction or magnitude of any null estimate | `layer1/decode_mr_estimates.tsv` OR/OR_lo/OR_hi | Rows rebuilt as "OR (lo–hi)" derived from the artifact; gate `r8_table4_or_point_estimates` derives the expected strings from the same file |
| R8-3 | Medium (citation) | Gieger 2011 (the only genuinely non-UKB replication source, `ieu-a-1008`) was named in Results and S7 without a reference entry | text search; S7 row `PLT_Gieger2011` | Added as reference 22 after Crossref/PubMed re-resolution (Nature 2011;480:201-208, PMID 22139419) |
| R8-4 | Medium (Vancouver) | The reference list was not numbered by first appearance: the M.Sc. thesis (old 22) is cited in the Introduction, before old refs 16-21 | first-appearance scan of v2.1 body | Renumbered: thesis 22→6; old 6-20 → 7-21; Gieger → 22; Liu 21→23. Assertion `r8_references_first_appearance_order` recomputes the order from the text |
| R8-5 | High (production) | No Funding statement and no Competing interests statement anywhere in the file; PLOS ONE requires both in the manuscript as well as the form | section 6 of v2.1 | Added both declarations; gate `r8_funding_and_competing_interests` |
| R8-6 | Low (consistency) | Du 2021 was "1,637 cases" in Methods but "1,250 European cases" in Introduction/Discussion — both true, never reconciled; availability stated only as "not available to us" | GWAS Catalog `GCST012418`: 1,250 EUR cases / 1,583 EUR controls / 387 AA cases / 387 AA controls; `full_summary_stats_available: false` | Methods now reads "1,637 total cases: 1,250 European and 387 African-American" and cites the registry's own field instead of a subjective availability claim |

## Independent recomputation (not re-reading the pipeline's output)

| Quantity | Recomputed | Artifact/text | Verdict |
|---|---|---|---|
| ENPP2 logistic-delta minimum OR | 2.286906 from √(1/(N·K·(1−K)·R²)), N=5,115, K=0.139980, R²=0.01862801 | 2.286904 | match (2e-6 from z rounding) |
| se of that projection | 0.295261 | 0.295261 | exact |
| BH(64) minimum q from S2 p values | 1.6555584×10⁻⁵ | 1.6555584×10⁻⁵ | exact |
| BH(64) survivors at q<0.05 | 1 (ENPP2–platelet; rank-2 TXNDC5 q=0.0529) | "1 (technical …)" | match |
| Nominal-hit enrichment | 13/5.45 = 2.3853 | 2.3853× | match |
| HMOX1 estimator-track direction change | strict single-lead Wald OR 2.0810 | 2.081 | match |
| Gieger 2011 bibliographic identity | Crossref 10.1038/nature10659; PMID 22139419 | new ref 22 | verified |

## Why this round found what seven earlier rounds did not

Rounds 4-7 checked compliance *of the text*: tables embedded, SI captions present,
citation strings correct. They did not re-derive what each table cell should contain
from the artifact, nor check reference *order*, nor ask whether a named study had a
reference. The defects above are of that class — visible only by reading the built
file beside the TSV it was built from. This is the same failure mode as the earlier
bootstrap fit/predict index mismatch, and it is why Round 8 was run artifact-first.

## Residual risks (not fixable by editing)

1. Reference 5 remains a conference abstract and carries the ENPP2/PSME2 direction;
   a reviewer may demand the full paper.
2. `[22]` (Gieger 2011) supplies the single non-UKB null; adding it makes the
   non-replication visible but also invites "one cohort, one outcome" criticism.
3. Outcome-selected region n=1; CPB effective n=5; 112-test panel 0 FDR survivors.
4. The Funding/Competing-interests wording assumes the author's declaration is
   "none / none" — the author must confirm before upload.

## Gates after rebuild

- Gate A/B/C/E: PASS
- Gate D: 0 FAIL (16 new `r8_*` assertions)
- MANIFEST: regenerated, includes v2.2 md/docx, the 23-row verified table and both
  v2.2 builders
- DOCX: 5 Word tables, references 1..23, 135 paragraphs, 0 backticks, no orphan
  continuation lines
