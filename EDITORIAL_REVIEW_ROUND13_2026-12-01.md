# Editorial review — Round 13 (2026-12-01)

**Manuscript.** *Model-Dependent Colocalization of a CXCL8 cis-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury* — submission copy v2.6 → v2.7.

**Review model.** Four reviewer roles, each given the manuscript plus the artefact tree and told to check the prose *against the artefacts*, not against itself. Rounds 1–12 already closed citation, formatting, multiplicity and wording issues; this round was scoped to the question those rounds cannot answer: **is any surviving sentence still false with respect to its own data?**

| Role | Scope of this round |
|---|---|
| R1 — Statistical genetics | MR estimator choice, IVW heterogeneity, leave-one-out, BH family definition |
| R2 — Genetic epidemiology | Replication logic, phenotype harmonisation, ancestry, participant overlap |
| R3 — Journal editor (PLOS ONE) | Data availability, ethics, abstract ceiling, figure captions, SI completeness |
| R4 — Reproducibility auditor | Can every number be regenerated from an artefact in the archive? |

---

## Decision: major revision (self-imposed, completed in this round)

Two findings would have been raised by any competent statistical reviewer, and neither was catchable by the existing 196-assertion gate, because the gate checked the manuscript against expectations that were themselves derived from the wrong subset.

---

## Finding 1 — A cross-analyte substitution was reported as a failed replication

**Reviewer R1 + R2.** The manuscript stated:

> "**1** was nominally significant in the opposite direction (ENPP2–HbA1c, p = 0.025940)"

and counted that cell inside "**12 of the 13** pre-specified targets".

**What the artefacts say.** `trait_key = GLY` resolves to discovery source `ebi-a-GCST90092821`. Both the GWAS Catalog catalogue (`config/opengwas_all_datasets_20261106.tsv`) and the manuscript's own S1 Table name that study **Glycoprotein acetyls (GlycA)**. The Veteran panel has no GlycA file; the matching row is `GCST90475091`, **HbA1c** (`data_manifest.tsv` row 33).

GlycA (a composite NMR inflammatory-glycoprotein signal) and HbA1c (glycated haemoglobin) are different analytes with different genetic architectures. Pairing them creates a test that is neither a replication nor a falsification of ENPP2–GlycA. Report it as a **failed replication in the opposite direction** and the reader is told something the data do not support.

**Resolution.** The census is now three-way and stated as such in Results, Limitations item 4, the Discussion and the Abstract:

- **11 of 13** targets testable on the **same analyte** → 3 nominal concordant, 0 discordant, 8 null
- **1** testable only on a **substituted analyte** (ENPP2–GlycA as HbA1c) → reported as a negative control for the substitution design, explicitly *not* counted as a failed replication
- **1** (PSME2–sepsis) with no usable instrument

Sepsis is separately disclosed as an electronic-health-record phenotype on both sides (PheCode 994.2 in the Veteran panel), neither side being Sepsis-3 — a shared definitional limitation rather than a substitution.

---

## Finding 2 — "Only one cell survived correction across 44" was false at the family level

**Reviewer R1 + R4.** v2.6 wrote:

> "only ENPP2–platelet survived Benjamini–Hochberg correction across the 44 estimable cells of the merged panel (q = 1.96986e-05)"

**What the artefacts say.** Four of the 44 cells pass q < 0.05:

| Cell | Tier | q |
|---|---|---|
| ENPP2–platelet (`GCST90476296`) | independent (MVP) | 1.96986e-05 |
| ENPP2–platelet (`ebi-a-GCST004603`) | UK Biobank-containing | 1.4353e-04 |
| ENPP2–white cell count (`ebi-a-GCST004610`) | UK Biobank-containing | 1.1412e-02 |
| MMP9–neutrophil (`ebi-a-GCST004629`) | UK Biobank-containing | 3.9614e-02 |

**Why the gate missed it.** The v2.6 guard filtered to `source_tier == "INDEPENDENT_NON_UKB"` and then asserted a single survivor — correct for the claim "one *independent* survivor", but the sentence it was guarding said "across the 44 estimable cells". The assertion object and the prose object were different sets. This is the exact failure mode recorded in the project's audit rules: a green gate proves internal consistency, not correctness.

**Resolution.** Results now reports all four survivors with their tier, states that the three UKB-containing cells are technical replications sharing participants with discovery, and identifies the independent one. The paragraph additionally discloses the family composition (13 independent + 8 UKB-containing + 20 BioBank Japan cross-ancestry + 3 unverified = 44) and adds a **BH over the 13 genuinely independent cells alone**, recomputed in the gate: min q = **5.82004e-06**, same single survivor. The conclusion therefore does not depend on how the family is defined — a stronger statement than the one it replaces.

---

## Findings 3–7 — factual, all fixed

| ID | Reviewer | Defect | Fix |
|---|---|---|---|
| 3 | R3 | Fig 2 caption: "0-based credible-set indices **as stored**" — the archived `cs_index` is 1-based (1–10, index 5 absent) | Caption states the indices are obtained by subtracting 1; identifies that rs72652916 is stored as `cs_j = 6` and displayed as 5 |
| 4 | R1 | Methods: "fixed-effect IVW for proteins with ≥3 instruments", but PSME2 has 2 instruments and was analysed by IVW | Changed to "two or more", with the note that a 2-instrument IVW admits no heterogeneity test |
| 5 | R3 | "19 independent cis leads across 8 MR-eligible proteins" — CD163 is a ninth candidate with zero leads, so the 19 leads span eight proteins of nine candidates | Reworded; CD163 named as the ninth candidate |
| 6 | R3 | Data availability listed **1 of 8** Veteran accessions and implied the frozen Zenodo 0.5.1 covers the final panel | All eight accessions listed, derived from `data_manifest.tsv`; explicit statement that 0.5.1 predates the Veteran panel, with the panel archived at tag `v0.8.0-editorial-v2.7` |
| 7 | R3 | Three ethics sentences disagreed and none said who determined the exemption | One wording in three places: not submitted, because the institution does not require review for secondary analyses of public de-identified summary data |

---

## What the reviewers accepted without change

- ARDS MR nulls and the 1.89–2.29 minimum detectable OR — recomputed, unchanged.
- The 112-test panel, its BH minimum q = 0.105479024, and the conclusion that no test survives.
- BH(64) replication panel, the 24/64 byte-identical source audit, and the 6 withdrawn nominal replications.
- Colocalisation posteriors (H3/H4), including the ENPP2–platelet H3-dominance.
- Every leave-one-out result for ENPP2–platelet (Q = 14.608239 on 4 df; drop rs7829390 → p = 0.164193).
- The post-hoc-amendment disclosures and the abstract's explicit statement that no perioperative patient data were analysed.

---

## Residual issues the reviewers flagged but could not close

1. **Phenotype derivation.** The Veteran traits are built on the maximum of repeated measures; the discovery pQTLs are single-timepoint. Direction concordance is therefore tested across a phenotype-construction difference that no summary statistic can resolve. Disclosed, not fixable here.
2. **Sepsis definition.** PheCode 994.2 vs the discovery-side sepsis/ICU-sepsis endpoints. Now disclosed as a shared limitation; harmonising them is a new study.
3. **Cross-ancestry cells.** 20 of the 44 panel cells are BioBank Japan. They are included in the family for transparency but cannot be pooled with European estimates; the BH(13) sensitivity is the honest read.
4. **No independent replication exists.** After 13 rounds the panel still has no cell that is both FDR-significant and leave-one-out robust. This is a finding, not a defect, and the manuscript now says so in the abstract.

---

## Gate evidence for v2.7

- Gate D: **209 PASS / 0 FAIL** (17 new `r13_*` assertions, all expectations derived from artefacts)
- Gate A/B/C/E: PASS; MANIFEST rebuilt over the full artefact set
- Abstract 297 words; references 1–23 in first-appearance order; DOCX 140 paragraphs, 5 embedded tables, 0 backticks
- New assertions that would have caught Findings 1 and 2: `r13_analyte_substitution_is_real`, `r13_no_same_analyte_cell_is_direction_discordant`, `r13_full_family_has_four_survivors_not_one`, `r13_bh_over_independent_cells_alone`

---

## Honest statement to the author

This round fixed seven defects and made two claims weaker in wording but stronger in substance: the replication panel no longer claims a direction failure it cannot support, and the multiplicity statement no longer undercounts its own survivors. It does not make the paper acceptable by itself. The manuscript remains a **hypothesis-generating methodological re-analysis with a null disease endpoint, no independent replication, and a degenerate transcriptomic null.** Whether PLOS ONE accepts that framing depends on editorial appetite for negative methodological work, not on further polishing. Three rounds of the same review process are now producing progressively smaller defects — the expected sign that the marginal value of another round is falling.
