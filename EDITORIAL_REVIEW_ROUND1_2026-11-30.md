# Editorial review — round 1 (2026-11-30)

**Manuscript under review:** `shared-cxcl8-genetic-signals-model-dependent_plosone_v1.4.md`
**Target journal:** PLOS ONE (Research Article)
**Commissioned panellists:** 5 independent reviewers (methods/MR, biostatistics/reproducibility, clinical translation, journal editor/reporting, ethics/data compliance). Each reviewed the manuscript plus code, artifacts and submission package; each worked read-only.

## 1. Panel verdicts

| Panellist | Verdict | Blocking items |
|---|---|---|
| P1 · MR/colocalisation methods | Major revision | 6 Major: pleiotropy diagnostics not reported (HMOX1 Egger p=0.053); "pre-specified" regions were outcome-selected; p12 sensitivity claim unsupported; PSD/LD preprocessing difference concealed; BH(64) family retains 24 withdrawn duplicate rows; tier naming "Primary" on a post-hoc question |
| P2 · Biostatistics/reproducibility | Major revision | table legends self-declared DRAFT/unregistered (contradicts MANIFEST); Gate D false-green regex; Layer-2 null distribution degeneracy undisclosed |
| P3 · Clinical translation | Major revision | Title/abstract use a "perioperative endotype" clinical hook while no perioperative patient data were analysed |
| P4 · Journal editor/reporting | Return before external review | Funding/COI facts written into manuscript body (PLOS forbids); internal build ledger in header and body; 130 `[A##]` tags; cover letter contains a false submission-system claim and exceeds 1 page; title page is a 693-word internal archive |
| P5 · Ethics/data compliance | Major revision | MIMIC-IV "credentialed" vs "refused" direct contradiction; only DOCX is superseded v1.0 with `[PLACEHOLDER — NOT SUBMITTABLE]`; internal credential files already public in Zenodo deposit |

**Consensus: Major Revision.** No panellist recommended rejection. Two Critical items (internal ledger exposure; MIMIC status contradiction) and one submission-blocking item (no clean DOCX) must be closed before the manuscript can be sent out.

## 2. Editorial rulings on conflicts

1. **Concept DOI vs version DOI (P5 vs the author's v1.4 decision).** Both are retained, with the **version DOI as the primary identifier** for the exact archived analysis and the concept DOI as the "latest version" pointer. This satisfies PLOS data-availability practice without reversing the author's earlier choice to cite the concept DOI in the manuscript body.
2. **Title change (P3).** Accepted. The title is re-framed method-first, with perioperative injury as context, because no perioperative patient data were analysed. This is a presentation correction, not a change of conclusion.
3. **`[A##]` tags (P4 vs the project's audit discipline).** Accepted for the **submission copy only**: tags are stripped from the manuscript sent to the journal. Traceability is preserved in `numeric_audit_trail.tsv`, the supplementary numeric audit and the public repository. The frozen v1.4 audit copy is untouched.
4. **Re-running analyses (P1 items).** Not performed. All fixes are disclosure/wording corrections; no estimate, threshold, region, test or multiplicity family was changed. Where a reviewer suggested a new analysis (e.g. BH after excluding duplicate rows), the manuscript now **discloses** the composition of the existing family and states the conservative direction, rather than silently substituting a new family.
5. **"Until accepted" caveat.** No panel or editor can guarantee journal acceptance. The target state is "submission-ready with all Critical/Major items closed"; the final decision rests with PLOS ONE.

## 3. Consolidated revision list (round 1)

### Critical — must close
- C1 Remove all internal build/gate/version ledger from the submission copy (P4, P5).
- C2 Strip all `[A##]` tags from the submission copy; keep the audit table as an internal/public repository artifact (P4).
- C3 Resolve MIMIC-IV "credentialed" vs "refused" everywhere; unified wording: credentialing declined 2026-11-17, no DUA, G2 = No-Go, Layer 3 locked (P5).
- C4 Remove Funding/COI facts from the manuscript body; keep only in the submission system (P4).
- C5 Produce a clean DOCX from the submission copy; the existing v1.0 DOCX contains a placeholder and must be marked superseded (P5).
- C6 Mark internal submission-package files "INTERNAL — DO NOT UPLOAD" (P5).

### Major — close before external review
- M1 Re-title and re-frame abstract: no perioperative patient data; exploratory/outcome-selected; post-hoc stated in canonical terms (P1, P3, P5).
- M2 Correct chapter order/numbering and all cross-references (P4).
- M3 Data availability: version DOI primary + concept DOI secondary + input accessions (P5); remove internal script names.
- M4 Pleiotropy disclosure: MR-Egger intercept (HMOX1 p=0.053), no MR-PRESSO outliers detected (P1).
- M5 Replace "pre-specified high-signal regions" with outcome-selected/exploratory wording (P1).
- M6 Correct the prior-sensitivity claim: 27-point grid applies to single-causal `coloc.abf`; official `coloc.susie` used package default p12=5e-6 with no p12 sensitivity (P1).
- M7 Attribute the 0.0042 discrepancy to both implementation and LD preprocessing (ridge PSD projection vs raw near-PSD matrices) (P1).
- M8 Disclose that the BH(64) family retains the 24 withdrawn byte-identical rows and is conservative (P1).
- M9 Disclose degenerate permutation null and the NA→0 mapping; flag the hypergeometric p as descriptive only (P2).
- M10 Fix table legends DRAFT/unregistered self-statement (P2).
- M11 Fix Gate D false-green stale-claim regex (P2).
- M12 Abbreviations list and clinical-reader explanation of credible set / PP.H4 (P3).
- M13 Cover letter: remove internal ledger and false submission-system claim; add required PLOS elements; reduce to one page (P4).
- M14 Title page: reduce to title/authors/affiliation/correspondence only (P4).

### Minor — fold in where non-disruptive
- m1 CD163 "absent from panel" → insufficient coverage (304 harmonised → 0 clumped) (P1).
- m2 Tier-stratified BH survives noted as post-hoc, not inferential (P2).
- m3 Numerical coincidence of equal BH minima explained (P2).
- m4 41 vs 40 repair-count reconciliation (P2).
- m5 "8/8 PASS" scope clarified (P2).
- m6 Two extra distinct-source nominal associations noted (P1).
- m7 Fixed case fraction implies larger control counts (P1).
- m8 Reference formatting: first six authors, NCBI abbreviations, Benjamini Y; C1 normalised (P4).
- m9 Ethics checklist line number stale → remove line numbers (P5).
- m10 `word_counts.tsv` stale → regenerate or mark internal (P4).
- m11 Ethics exemption sentence strengthened without inventing an institutional letter (P5).
