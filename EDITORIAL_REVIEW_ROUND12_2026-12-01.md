# Round 12 editorial and statistical review — 2026-12-01

Submission v2.5 → v2.6. Scope: the independent replication panel.

## What the round was asked to do

Round 11 closed with a proposal: the Veteran cohort (VA Million Veteran Program)
holds European-ancestry summary statistics for the other blood and inflammatory
traits in the panel, so the "one independently testable target" limitation could
be replaced by a real panel. The author approved. This round executes that and
re-derives every affected sentence from the new artefacts.

## What changed

1. **Seven trait files added** (WBC, neutrophil, lymphocyte, CRP, HbA1c,
   ferritin, PheCode sepsis), all European ancestry, all defined as the maximum
   of repeated measures — the same convention as the platelet file shipped in
   Round 11, so the phenotype choice cannot differ between traits. 4.4 GB,
   md5-verified against each file's GWAS Catalog metadata.
2. **The independent panel now tests 12 of the 13 pre-specified targets**, not
   one. The thirteenth (PSME2–sepsis) has no instrument coverage and is recorded
   as such rather than dropped silently.
3. **The prose was rebuilt as a census**, not as an anecdote: 12/13 testable,
   3 nominal in the discovery direction, 1 nominal in the opposite direction,
   8 null, 1 FDR survivor, 0 that survive both FDR and leave-one-out.

## Findings that decide the wording

| Cell | k | b | p | I² | weakest LOO p | verdict |
|---|---|---|---|---|---|---|
| ENPP2–platelet | 5 | −0.0797 | 4.48e-07 | 72.6% | 0.164 | nominal, concordant |
| MMP9–neutrophil | 1 | +0.0905 | 0.0277 | — | n/a | nominal, single variant |
| MMP9–WBC | 1 | +0.0786 | 0.0402 | — | n/a | nominal, single variant |
| ENPP2–HbA1c | 5 | +0.0350 | 0.0259 | 76.2% | 0.391 | **opposite direction** |
| ENPP2–CRP | 5 | +0.0573 | 0.248 | 0 | 0.794 | null |
| HMOX1–ferritin | 3 | +0.0731 | 0.218 | 0 | 0.487 | null |
| ENPP2–WBC | 5 | −0.0197 | 0.187 | 45.9% | 0.457 | null |
| TXNDC5–lymphocyte | 5 | +0.0152 | 0.438 | 0 | 0.720 | null |
| CXCL8–WBC, MMP9–LYM, CXCL8–NEU, TLR2–FER | 1 | — | 0.21–0.86 | — | n/a | null |
| PSME2–sepsis | 0 | — | — | — | — | no coverage |

Three points are load-bearing:

- **The opposite-direction hit is reported.** ENPP2–HbA1c is nominally
  significant with the sign reversed. Presenting only the three concordant
  nominal results would be selective reporting, and the paper's own thesis is
  about that failure mode.
- **Six cells are single-variant tests.** For those, "replication" would mean one
  Wald ratio; there is no internal consistency check to run. Saying so is more
  informative than reporting their p values as if they were panel evidence.
- **FDR survival and robustness do not coincide anywhere.** One cell survives
  correction and fails leave-one-out; the other two nominal hits cannot be
  tested for robustness at all. The manuscript states exactly this and does not
  claim independent replication for any target.

## Defects found and fixed in this round

| ID | Defect | Consequence | Fix |
|---|---|---|---|
| R12-1 | The sepsis file is case-control and reports `odds_ratio`, not `beta` | the first run aborted on a schema FATAL | `resolve()` gains an OR branch; log(OR) taken at read time, SE left unchanged because it is already the SE of log(OR) |
| R12-2 | The same file carries `NA` in `standard_error` | `float('NA')` raised and killed the run | `fnum()` maps sentinels to NaN; dropped instruments are recorded with `drop_reason=non_finite_effect_or_se` instead of vanishing |
| R12-3 | The v2.6 builder wrote Q's degrees of freedom as the number of leave-one-out rows (5) | text would have read "Q = 14.608239 on 5 df" | `N_IV - 1`; Gate D now derives the expected "on 4 df" from the artefact |
| R12-4 | v2.5 lost a blank line, so the DOCX merged the Results paragraph with the "Correction applied" note into one 2,669-character block | production defect; v2.0–v2.4 were correct, v2.5 regressed | blank line restored with an assertion; new check `r12_correction_note_is_its_own_paragraph` |

## Independent verification

- `config/mvp_loo_panel.py` recomputes IVW, Cochran's Q, I², random-effects p and
  leave-one-out per cell, grouped by gene — the Round 11 script would have pooled
  instruments across genes now that the per-SNP file carries twelve cells.
- Gate D's `r12_every_cell_ivw_recomputed_from_snps` recomputes all 12 cells from
  the per-SNP rows and compares b and se at 1e-6.
- An independent R implementation on the same per-SNP table reproduced
  ENPP2–HbA1c exactly: b = 0.03503009, se = 0.01572891, p = 0.0259395,
  Q = 16.776583 on 4 df (p = 0.00213598), I² = 76.2%, weakest LOO p = 0.390692.
- Five rsids were read directly out of the 611 MB gzipped file and matched the
  audit table byte for byte.

## Gates

Gate D 196 PASS / 0 FAIL (13 new `r12_*`), A/B/C/E PASS, MANIFEST 303 rows with
sha256 verification, references 1–23 in first-appearance order, abstract 298
words, DOCX 138 paragraphs / 5 real tables / 0 backticks.

## What this round deliberately does not claim

- It does not upgrade any cell to "independent replication". None qualifies.
- It does not re-run, re-fit or re-threshold anything outside the replication
  panel; ARDS MR estimates, the 112-test panel, the colocalisation posteriors and
  BH(64) are untouched.
- It does not hide the opposite-direction result to buy a cleaner story.

## Open items for the author

1. The Veteran cohort phenotype is the maximum of repeated measurements for every
   trait; a reviewer may ask for the mean instead. Switching is mechanical
   (one accession per trait) but would change every number in this section.
2. Sepsis is PheCode-defined, not Sepsis-3. If the target journal's reviewers
   treat that as a different phenotype, the PSME2 cell should be described as a
   proxy rather than as the pre-specified trait — it currently has no instrument
   coverage either way, so the practical impact is limited to wording.
3. Funding and competing-interest statements remain as the author confirmed in
   Round 10.
