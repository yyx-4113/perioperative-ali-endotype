# Manuscript outline — DRAFT v0.1 (2026-11-08)
## A-route paper: hypothesis-generating / methodological, NOT an ARDS-causal paper

> **STATUS: OUTLINE ONLY — protocol amendment #2 CONFIRMED 2026-11-08.**
> Not a manuscript, not submitted. Companion `PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md`
> is **in force** (§2 merged into `PROTOCOL.md` §1 as v1.2; closure evidence in
> `ROADMAP.md` §7.8 + tag `v0.3.0-a-route-re-registration`). The reformulated
> primary question is **post hoc**: this outline must never be used to write a
> "pre-specified" or confirmatory paper. Both disclosures in §4.1 are mandatory
> in Methods and Limitations.

### Filename discipline (user rule, 2026-11-06)

Working English title: **"Shared CXCL8 Genetic Signals and Model-Dependent
Colocalization in Perioperative Acute Lung Injury: A Hypothesis-Generating
Multi-Layer Analysis"**

First five content words, ignoring articles / conjunctions / prepositions:
`Shared`(1) `CXCL8`(2) `Genetic`(3) `Signals`(4) [`and` skipped]
`Model-Dependent`(5) → slug **`shared-cxcl8-genetic-signals-model-dependent`**.
This filename carries that slug. On finalisation drop `_outline` and keep the same
slug (`..._v1.0.md` / `.docx`); if the title changes, recompute the slug and
rename **before** creating the submission package.

### Author block (fixed, non-negotiable)

**Yongxin Yang** — single author, **no MD / PhD / MS suffix** (B.M. only).
ORCID 0009-0004-9698-6552 · 960856791@qq.com
The Second Affiliated Hospital of Fujian University of Traditional Chinese
Medicine, Fuzhou, Fujian 350003, China.
Research GitHub: `yyx-4113` (never cite the `yongxinyang` coursework account).

### Target journal

**TBD.** No IF, JCR quartile, CAS quartile, CiteScore, SCIE status, APC, or word
limit is stated anywhere in this outline — every such value must be verified
live before a journal is recommended or a format is chosen. Gate D
(similarity + competitor de-duplication) is **not yet executed**.

---

## 1. One-sentence take-home (honest version)

> In perioperative-ALI-relevant inflammatory loci, colocalisation verdicts are
> model-dependent: official `coloc.susie` identified one shared credible-set pair
> at CXCL8–neutrophil count (PP.H4 = 0.968) within a region otherwise dominated by
> distinct signals, while the ARDS endpoint remains underpowered (716 cases;
> minimum detectable OR 1.89); apparent replication in a public GWAS resource was
> partly pseudo-replication from byte-identical re-uploads, and two-arm
> transcriptomic overlap is strongly analysis-choice-dependent. All findings are
> hypothesis-generating and post hoc at the question level.

**What this paper is NOT:** a negative ARDS MR paper, a validation of two
endotypes, or a confirmation that any protein causes ARDS.

---

## 2. Abstract skeleton (structured/unstructured decided after journal verification)

| Slot | Content (every number traceable to §9 audit table) |
|---|---|
| Background | Generic ARDS GWAS are small (716 cases in the largest directly usable study); endophenotype analyses are used as proxies; coloc is routinely run under a single-causal-variant assumption. |
| Objective | Re-registered (post hoc) primary question: model-dependence of colocalisation + evidentiary grading of endophenotype signals. State explicitly that the question was reformulated after analyses were complete. |
| Methods | deCODE pQTL → Excluded variants → allele harmonisation → 1000G EUR LD clumping (r²=0.001, 1000 kb) → cis MR → `coloc.abf` and official `coloc 5.2.3 / susieR 0.14.2 / coloc.susie` in 4 high-signal regions → 112-test panel with global BH → 10,000-permutation GO-BP overlap → source-duplication audit. |
| Results | 4 headline numbers: PP.H4 0.968145 (CXCL8 shared CS pair); PP.H3 0.999824 with max H4 2.51×10⁻⁴ (ENPP2–platelet); 6 replication p-values withdrawn as byte-identical re-uploads; Jaccard 0.265928 with p ≤ 1e-4 and timepoint-matched 0.0741. Plus the boundary result: 7-protein PRIMARY family min p 0.116326, min BH q 0.761548. |
| Conclusions | Model-dependent, hypothesis-generating genetic architecture; ARDS causal inference not supported; public-resource duplication must be audited before claiming replication. |

---

## 3. Introduction (4 paragraphs, no new claims)

1. ARDS genetics is power-limited: 716/4,399 (K=0.139980) in Guillen-Guio 2025
   `GCST90700332`; minimum detectable OR 1.894674 at R²=0.01862801. Du 2021
   `GCST012418` has 1,637 cases but **no public full summary statistics** — state
   the correct negative ("no directly usable larger GWAS"), never "no larger GWAS
   exists".
2. Endophenotype / blood-cell traits are far better powered but are **not ARDS**;
   a 14-outcome × 8-gene pre-specified panel was therefore run with all 112 tests
   reported and a single global BH(112) correction.
3. Colocalisation is usually computed under a single-causal-variant assumption;
   SuSiE-based multi-signal decomposition can reverse H3/H4 verdicts. Public
   summary-statistic repositories additionally contain byte-identical re-uploads,
   which can masquerade as independent replication.
4. Perioperative ALI has been proposed to comprise CPB vs OLV endotypes, but human
   OLV paired transcriptomes are unavailable (Go/No-Go = No-Go) and the two arms
   differ in six dimensions → any overlap estimate is hypothesis-generating.
   **Explicit statement of the post-hoc reformulation** (pointer to Methods §4.1
   and Limitations §7.1).

---

## 4. Methods

### 4.1 Registration and post-hoc disclosures (MANDATORY, verbatim)

Insert **both** English paragraphs from
`PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md` §3.1 (Methods + Limitations), and the
2026-11-07 estimator-amendment paragraph from
`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 5. Without all of them,
"pre-specified primary analysis" is prohibited.

### 4.2 Data and pre-processing

| Item | Specification | Artifact |
|---|---|---|
| Exposure | deCODE plasma pQTL; Excluded variants (52 MB) applied; effect allele / EAF annotation corrected | `config/decode_harmonise.py`, `W0_PROBE_RESULTS_2026-11-06.md` §10–11 |
| LD clumping | 1000G EUR, r²=0.001, 1000 kb, p<5×10⁻⁸ via OpenGWAS `/ld/clump` | `config/decode_ld_clump.py`, `layer1/decode_cis_clumped.tsv` |
| Instruments | **19 independent cis leads / 8 MR-eligible proteins**; CD163 = 0 leads (absent from 1000G EUR) | `layer1/decode_cis_clumped.tsv` |
| ARDS outcome | `GCST90700332`, 716 cases / 4,399 controls, K=0.139980 | `layer1/decode_ards_power_forecast.tsv` |
| Outcome source of truth | `config/outcome_registry.py` reads `config/new_ards_outcome.yaml` (`PENDING`); hard-fail on `READY` with missing path/ncase | `config/outcome_registry_selftest.py` 5/5 PASS |

### 4.3 Statistical analysis

- **MR**: `n_iv == 1` → Wald ratio; `n_iv >= 3` → fixed-effect IVW (+ Q / MR-Egger /
  weighted median / MR-PRESSO); `n_iv == 2` → `EXPLORATORY_ONLY` (PSME2).
  `mr_min_iv_for_ivw = 3` unchanged. Report **both** the amended primary track and
  the strict single-lead Wald sensitivity track; never mix their corrections.
- **Multiplicity**: 7-protein PRIMARY family BH + Bonferroni; global BH(112) for
  the panel; BH(64) for replication; `coloc_pp_h4 = 0.70` unchanged.
- **Coloc**: `coloc.abf` / `combine.abf` single-causal model, then official
  `coloc.susie` with exported 1000G EUR LD matrices for **exactly 4** high-signal
  regions; `p12 = 1e-5` and `5e-6` sensitivity; report ΣPP=1 checks, LD eigenvalue
  diagnostics, credible-set overlap, and the 5 disclosed deviations per region.
- **Power**: mRnd binary-outcome formula; thresholds derived from artifacts, never
  hard-coded.
- **Replication audit**: per-SNP beta/SE comparison of replication vs discovery
  GWAS; `DUPLICATE_SOURCE_NOT_A_REPLICATION` withdrawal rule.
- **Layer 2**: patient-within-paired limma (CPB, effective n = patients, NOT
  samples); dataset-level limma → Stouffer z meta (OLV); babelgene ortholog
  mapping; GO-BP term-set Jaccard; 10,000 size-matched random gene-set
  permutations, seed 20261107; timepoint / platform / same-source-drop
  sensitivities; two non-executable sensitivities stated explicitly.
- **Software / versions**: R 4.4.3, `coloc 5.2.3`, `susieR 0.14.2`, real
  `coloc.susie`; Python 3.x; `MendelianRandomization::mr_ivw` independent check
  (matched to six decimals). Reproducibility: MANIFEST 168 SHA-256 rows,
  Gate B PASS, Gate C 10/10, Gate E 168/168, 3 annotated git tags.

### 4.4 Ethics / data use

Public summary GWAS + de-identified public GEO data only; **no institutional IRB
approval** — disclose transparently. MIMIC-IV is credentialed and remains
`LOCKED`; zero-retention rule (never sent to a cloud LLM) stated as the reason
Layer 3 is absent, not quietly omitted.

---

## 5. Results (order = primary → secondary → boundary → sensitivity)

### 5.1 Primary: model-dependent colocalisation (4/4 official regions)

| Region | pQTL CS × outcome CS | Official verdict | Key numbers |
|---|---|---|---|
| **CXCL8 × Neutrophil_count** | 2 × 9 = 18 pairs | `H4_CONFIRMED_by_official` | shared CS pair (CS 1 × CS 5; hit2 `rs72652916`) **PP.H4 = 0.968144991843966**; style 0.963915, diff 0.00423; **same region max PP.H3 = 0.999806** across other pairs |
| ENPP2 × Platelet_count | 10 × 2 = 20 pairs | `H3_CONFIRMED_by_official_no_H4` | PP.H3 **0.999823889391707**, max PP.H4 **2.510638×10⁻⁴** |
| ENPP2 × CRP | 9 × 0 | `INDETERMINATE_no_credible_set_official` | 0 pairs |
| CD163 × Monocyte_count | 0 × 2 | `INDETERMINATE_no_credible_set_official` | 0 pairs |

**Mandatory framing:** "one shared credible-set pair" — the same CXCL8 region also
contains distinct (H3) signals; the trait is **neutrophil count, not ARDS**;
`confirmed shared causal variant` requires that qualifier. LD diagnostics show
small negative eigenvalues (e.g. −1.245×10⁻⁵ CXCL8) — report, do not hide.
Source: `layer1/coloc_susie_official_all_regions.tsv`, `_all_pairs.tsv`,
`_all_cs.tsv`, `_all_gate.tsv`, `official_susie_ld_diagnostics.tsv`.

### 5.2 Secondary 1: public-resource pseudo-replication

64 replication tests all reported; **6 replication p-values were byte-identical
to discovery**; direct API comparison found `ieu-b-30 ≡ ebi-a-GCST90002374`,
`ieu-b-34 ≡ ebi-a-GCST90002351`, `ieu-b-32 ≡ ebi-a-GCST90002316` (100% identical
beta/SE) → reclassified `DUPLICATE_SOURCE_NOT_A_REPLICATION` and **withdrawn**.
Of 12 pre-specified replication targets only 5 had a distinct source; 2 replicated
nominally (ENPP2–platelet discovery p=0.00225 / replication p=2.59×10⁻⁷, Q_p=0.273;
ENPP2–GlycA 0.00435 / 0.00773). **2026-11-09 erratum:** the original text said
"Minimum BH(64) among distinct sources = 0.208"; that value came from a
rank/index-misaligned `p_BH64` column. Recomputed from `p`, min BH(64) =
`1.6555584×10⁻⁵` (ENPP2–Platelet_repl), with **one** FDR survivor among 64
tests; the generating script and hashed artifact have been repaired
(`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 6).
**UKB overlap makes this technical/analytical replication, not independent-sample
replication — the FDR survivor does not change that.** ENPP2 in a genuinely non-UKB cohort (Gieger2011 platelet):
**p = 0.949776, `NOT_replicated`**. Sources: `layer1/decode_mr_replication.tsv`,
`decode_mr_nonukb.tsv`, `W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` A3/A4.2,
`W0_PROBE_RESULTS_2026-11-06.md` §13.3.

### 5.3 Secondary 2: two-arm transcriptomic overlap

CPB GSE143780: **5 patients / 10 paired samples / 17,849 genes** (patient-within
paired model). OLV: 7 GSE, 6 included, Stouffer z meta 25,604 genes. Common human
ortholog space 13,013 genes; GO-BP 5,574 terms. Primary **Jaccard =
0.265927977839335** (CPB 497 terms, OLV 874, 288 shared); 10,000 permutations
**p = 9.999×10⁻⁵ → report as p ≤ 1e-4** (resolution floor 1/(n_perm+1)); null
median 0, 95% CI [0, 0] → do not treat as strong evidence or exact p.
Sensitivities: timepoint-matched **0.0741325** (≈3.6× smaller, BOTH arms re-run),
platform-matched 0.265182, drop-GSE9368 0.264271; tissue/cell and species
matching **NOT_EXECUTABLE** (state, do not omit); GSE262146 single-cell arm not
executable (Seurat/Signac absent + independent split needed to avoid
double-dipping). Source: `layer2/overlap_permutation.tsv`,
`layer2/olv_dataset_status.tsv`, `cpb_dataset_status.tsv`.

### 5.4 Secondary 3: the ARDS power boundary (all nulls reported)

- 8/8 proteins null. **Amended 7-protein PRIMARY family**: min p **0.116326**
  (MMP9), min BH q **0.76154781914077696**, min Bonferroni **0.814278784647664**.
  Strict-Wald parallel track (same 7): min BH q **0.631805350261021**. R
  `p.adjust` independent check 14/14 PASS, max diff 1.11×10⁻¹⁶. PSME2
  `EXPLORATORY_ONLY` (HMOX1 direction flips OR 0.789 → 2.081 between tracks).
- 9/9 ARDS coloc **INDETERMINATE** — never "no colocalisation".
- Panel: 249/266 lead×outcome cells (93.6%) covered; **13 nominal p<0.05 of 109
  tests with instruments** (expected 5.5 → 2.4×); global BH(112) min q
  **0.105479024**, no survival; of 40 disease-endpoint tests, **1** nominal
  p<0.05 (PSME2 × Sepsis_critical_care, p = 0.0430228) and **0** FDR survivors.
  *(2026-11-09 erratum: original said "all 40 disease-endpoint tests null".)*
- mRnd: min detectable OR **1.894674**; OR ≤ 1.5 / 1.3 / 1.2 needs **2,185 /
  5,852 / 12,885** cases (BEST_ENPP2) or 7,918 / 21,206 / 46,694 (MEDIAN).
  Nulls are **underpowered**, not "no effect".

Sources: `layer1/mr_pqtl_ards.tsv`, `mr_primary_amended_family_summary.tsv`,
`mr_primary_amended_family_rcheck.tsv`, `coloc_eqtl_ards.tsv`,
`decode_mr_panel_estimates.tsv`, `decode_ards_trigger_thresholds.tsv`.

### 5.5 Reproducibility / audit results (brief, in Results or Supplement)

Gate B PASS, Gate C 10/10, Gate E **168/168**, MANIFEST 168 rows, 170 tracked
files, 3 annotated tags; post-hoc amendment #1 has a documented "old contract
FAIL → amendment → PASS" trail (`gates/gate_b_precheck_fail_20261107.txt`);
112-row panel `note` correction changed 70 labels with **0 non-note cells**
changed; 13-site ARDS-landscape erratum applied. Gate D **not executed**.

---

## 6. Discussion

1. **Principal finding**: prior-robust ≠ model-robust. Single-causal `coloc.abf`
   gave H3 for the decidable pairs; official `coloc.susie` revealed one shared CS
   pair at CXCL8 while ENPP2–platelet stayed decisively H3. Coloc verdicts in
   multi-signal regions must be reported per credible-set pair, not per region.
2. **Resource-quality finding**: byte-identical re-uploads in a widely used
   summary-statistics repository can generate 100% "replication"; a per-SNP
   beta/SE source audit should be standard before any replication claim.
3. **Interpretation of the nulls**: 716 cases ⇒ underpowered; a quantitative,
   falsifiable trigger (2,185 cases) is registered in `new_ards_outcome.yaml`
   with a 7-step re-run chain; no outcome shopping.
4. **Endotype hypothesis**: two-arm overlap exists but its magnitude depends on
   timepoint choice; only hypothesis-generation is defensible without
   same-species/same-tissue human data.
5. **What would change the claim**: a ≥2,185-case public full-summary ARDS GWAS,
   or a prospectively registered Layer 3 analysis after MIMIC DUA. Explicitly
   state that neither is available at submission.
6. **Relation to prior work**: cite only verified references (§8); do not claim
   external validation of CAPS or AUC reproduction (no public protein matrix,
   MIMIC lacks the three proteins).

---

## 7. Limitations (must be substantial, not a short paragraph)

1. **Post-hoc reformulation of the primary question** (2026-11-08) AND **post-hoc
   estimator amendment** (2026-11-07) → hypothesis-generating, no confirmatory
   language, verbatim disclosures in §4.1.
2. ARDS GWAS 716 cases; min detectable OR 1.89; all MR nulls are uninformative
   about small effects; coloc INDETERMINATE.
3. CXCL8 finding concerns **neutrophil count**, not ARDS; SuSiE/coloc results are
   assumption-dependent (LD reference, prior p12, credible-set definition);
   LD matrices have small negative eigenvalues.
4. Panel min q 0.1055 — no FDR survival; 13 nominal hits may be chance;
   replication cohorts overlap UK Biobank or are cross-ancestry; genuine non-UKB
   replication failed.
5. Layer 2: 5 CPB patients; species / tissue / cell / platform / age / timepoint
   mismatch; timepoint-matched Jaccard drops ~3.6×; two matching sensitivities
   NOT_EXECUTABLE; permutation p at its resolution floor; single-cell arm
   not executable.
6. Three GEO datasets excluded (GSE85269 no probe annotation; GSE297377 RAW.tar
   truncated; GSE262146 toolchain/independence) — report each, do not silently drop.
7. Layer 3 **LOCKED** (MIMIC DUA S3 under review); no clinical endotype clustering,
   no Berlin ARDS phenotyping, no CAPS validation. Zero-retention policy.
8. No institutional IRB; public de-identified data only; disclose transparently.
9. Data availability not yet finalisable: remote push / named repository URL /
   Zenodo DOI outstanding; `CITATION.cff` `repository-code` still `planned`.
10. Single author, no external funding statement drafted; no target journal,
    word count, or similarity check (Gate D) completed.

---

## 8. Tables / Figures plan (mark what does NOT yet exist)

| # | Content | Source artifact | Status |
|---|---|---|---|
| Table 1 | Data sources, 8 proteins' n_iv / R² / min detectable OR | `decode_cis_clumped.tsv`, `decode_ards_power_forecast.tsv`, `decode_ards_trigger_thresholds.tsv` | numbers ready; table **to be typeset** |
| Table 2 | Official `coloc.susie` verdicts, 4 regions | `coloc_susie_official_all_regions.tsv` + `_all_pairs.tsv` | numbers ready; table **to be typeset** |
| Table 3 | Three numeric families, explicitly separated (historical 8 / amended 7 PRIMARY / strict Wald 7) | `mr_primary_amended_family_summary.tsv`, `mr_pqtl_ards.tsv` | numbers ready; table **to be typeset** |
| Table 4 | Layer 2 primary + 3 executed + 2 non-executable sensitivities | `layer2/overlap_permutation.tsv` | numbers ready; table **to be typeset** |
| Table 5 | Replication source-duplication audit | `decode_mr_replication.tsv`, `decode_mr_nonukb.tsv` | numbers ready; table **to be typeset** |
| Figure 1 | Analysis flow + evidence-tier / claim-boundary map | this outline + PROTOCOL §2 | **needs drawing** |
| Figure 2 | CXCL8 region credible-set-pair PP.H3 / PP.H4 heat map (18 pairs) | `coloc_susie_official_all_pairs.tsv` | **needs drawing** |
| Figure 3 | Permutation null vs observed Jaccard | `layer2/overlap_permutation.tsv` (null distribution not stored — must re-derive with seed 20261107 or state that only summary stats are available) | **needs derivation + drawing** |
| Supplement | full 112-row panel, full 64-row replication, 9 ARDS coloc rows, LD diagnostics, 5 coloc deviations, release-verification protocol, both amendment texts | `layer1/*.tsv`, `layer2/*.tsv`, amendments | **DONE 2026-11-09**: 9 tables (S1-S9) + Methods S1 in `draft/manuscript/supplement/`, byte-derived from hashed artifacts; source hashes in `supplement_index.tsv`, every statistical value in `supplementary_numeric_audit.tsv` |

> *Drafting-time state (2026-11-08), preserved as history:* **No figure or
> table in this project has been produced yet as an image.** Five tables and
> three PNG figures were subsequently generated on 2026-11-08 into
> `draft/manuscript/tables/` and `draft/manuscript/figures/` with reproducible
> scripts; see `ROADMAP.md` §7.10 for the sealing status. The rule below still
> holds.
>
Do not refer to "Figure 2 shows…" in any draft text until the figure is
actually generated **and hashed into MANIFEST**.

---

## 9. Numeric audit trail (every claimed number → artifact)

| Claim | Exact value | Artifact (row / column) | Verification |
|---|---|---|---|
| ARDS cases / controls / K | 716 / 4,399 / 0.139980 | `layer1/decode_ards_power_forecast.tsv` L2 | `verified=YES` |
| Min detectable OR | 1.894674 | `layer1/decode_ards_power_forecast.tsv` L2 `mrnd_min_OR` | mRnd binary |
| Trigger cases (OR≤1.5/1.3/1.2) | 2,185 / 5,852 / 12,885 | `layer1/decode_ards_trigger_thresholds.tsv` L2/L4/L6 | BEST_ENPP2 R²=0.01862801 |
| Independent cis leads | 19 / 8 proteins | `layer1/decode_cis_clumped.tsv`; `W0_PROBE_RESULTS` §12 | LD-clumped |
| CXCL8 shared CS pair PP.H4 | 0.968144991843966 | `layer1/coloc_susie_official_all_pairs.tsv` L2 `PP_H4_official` | official `coloc.susie` |
| CXCL8 region max PP.H3 | 0.999806357751737 | `coloc_susie_official_all_regions.tsv` L2 | 18 pairs |
| ENPP2–platelet PP.H3 / max H4 | 0.999823889391707 / 2.510638×10⁻⁴ | `coloc_susie_official_all_regions.tsv` L4 | 20 pairs |
| Primary family min p / BH q / Bonf | 0.116326 / 0.76154781914077696 / 0.814278784647664 | `layer1/mr_primary_amended_family_summary.tsv` L2 | R `p.adjust` 14/14 PASS |
| Strict Wald 7 min BH q | 0.631805350261021 | same, L3 | sensitivity track |
| Panel nominal / expected / min q | 13 of 109 / 5.5 / 0.105479024 | `draft/layer1/derived_panel_multiplicity.tsv` (recomputed from `layer1/decode_mr_panel_estimates.tsv`, 112 rows) | **DONE 2026-11-09**; 40 DISEASE rows: 1 nominal, 0 FDR survivors |
| Pseudo-replication | 6 withdrawn nominal p-values; 3 duplicate ID pairs | `draft/layer1/derived_replication_audit.tsv` (recomputed from `layer1/decode_mr_replication.tsv`, 64 rows) | **DONE 2026-11-09**; direct API comparison retained in §13.3 |
| Replication BH(64) | min q = 1.6555584×10⁻⁵; 1 FDR survivor | `layer1/decode_mr_replication.tsv` `p_BH64` (repaired 2026-11-09) | R `p.adjust(n=64)` 8/8 PASS; **supersedes 0.208 / "no survival"** |
| Historical 8-family min Bonferroni | 0.93060432531161597 | `draft/layer1/derived_family_bonferroni_reconciliation.tsv` | **supersedes "Bonferroni = 1"** |
| ENPP2 non-UKB | p=0.949776 `NOT_replicated` | `layer1/decode_mr_nonukb.tsv` | independent cohort |
| Layer 2 Jaccard / permutation | 0.265927977839335 / p≤1e-4 | `layer2/overlap_permutation.tsv` L2, L5 | 10,000 permutations, seed 20261107 |
| Layer 2 sensitivities | 0.0741325 / 0.265182 / 0.264271 | same, L14/L15/L18 | 2 NOT_EXECUTABLE at L16/L17 |
| Gate E | see report (do not hard-code) | `gates/gate_e_report.tsv` | SHA-256 + per-file git-tracked |

**2026-11-09 closure (supersedes the warning below).** The two
document-derived items were recomputed from the 112-row and 64-row TSVs into
`draft/layer1/derived_panel_multiplicity.tsv` and
`draft/layer1/derived_replication_audit.tsv`, with Python generator
`draft/config/recompute_derived_numbers.py` and independent R verification
`draft/config/verify_derived_numbers.R` (8/8 PASS). The recomputation also
exposed the `p_BH64` rank/index bug, whose repair is recorded in
`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 6 and
`W0_PROBE_RESULTS_2026-11-06.md` §16.

> ⚠️ *Drafting-time warning (2026-11-08), preserved verbatim as history:* Two
> items in the table are **document-derived rather than present as a single
> numeric cell in a TSV** (panel enrichment and pseudo-replication counts).
> Per the project's "every number traceable" rule, recompute both from the
> 112-row and 64-row TSVs and write a derived artifact before the Results
> section is finalised. Do not quote them as if they were hashed outputs.

**Known inconsistency — RESOLVED 2026-11-09.** Addendum 5 had described the
historical 8-protein family as "Bonferroni = 1", while
`mr_primary_amended_family_summary.tsv` gives
`min_bonferroni_historical = 0.93060432531161597`. The artifact-derived value
is authoritative: 7 of the 8 Bonferroni rows are clipped to 1 and Addendum 5
mistook that row value for the family minimum. The erratum is applied in
Addendum 5 itself and in Addendum 6; the two values must never be mixed.
Amended 7-protein values are unaffected.

---

## 10. Prohibited phrasings (cumulative checklist)

"ARDS conclusions changed" · "protein causes ARDS" · "no colocalisation" (for
INDETERMINATE) · "validated / confirmed two endotypes" · "three-layer mutual
validation" · "independently replicated ENPP2" · "replicated in non-UKB cohorts" ·
"no larger ARDS GWAS exists" · "pre-specified primary analysis" (before both
disclosures) · "available on request" · "reproducible via repository" (before
named URL + tag + DOI) · "p = 9.999e-05" as an exact permutation p · any IF /
JCR / CAS quartile / SCI status stated from memory · "confirmed shared causal
variant" without the H3/neutrophil qualifier.

---

## 11. Declarations (DONE 2026-11-09; external placeholders remain explicit)

Data availability (real named URL + tag + MANIFEST checksum; no "on request") ·
Code availability (`yyx-4113` repository, language, software versions, caveats) ·
Ethics (no institutional IRB; public de-identified sources) · Funding · Conflict
of interest · Author contributions (single author) · Acknowledgements ·
Registration / protocol statement (both post-hoc amendments, verbatim).

---

## 12. Remaining work and current state

> **The table below is the drafting-time snapshot (morning of 2026-11-08), kept
> verbatim as history.** Confirmation and closure results are recorded in
> `ROADMAP.md` §7.8 and at tag `v0.3.0-a-route-re-registration`. The unconfirmed
> items below (remote repository, Zenodo DOI, Gate D, journal verification, JWT,
> MIMIC, ARDS 7-step chain) remain genuinely outstanding.
>
> **2026-11-09 dated superseding (rows below kept verbatim).** The full IMRaD
> manuscript, all tables/figures, the verified reference list, the supplementary
> material and a **journal-neutral** submission package were completed as
> content v1.0: `draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_v1.0.md`
> plus `draft/manuscript/submission/`. Gate D was executed to the automatable
> extent. Still genuinely outstanding: named repository URL + Zenodo DOI,
> target journal and live-verified format/metrics, iThenticate, author signature,
> journal-specific restructuring, JWT renewal, MIMIC decision and the ARDS
> 7-step chain. Enumerated with acceptance criteria in
> `draft/manuscript/submission/submission_checklist.md` (items B1-B14).

| Item | Status |
|---|---|
| Protocol amendment #2 confirmation | ⏳ **PENDING user decision** |
| Merge into PROTOCOL.md / ROADMAP.md / make_manifest.sh + MANIFEST & Gate E re-seal | ⛔ not done |
| Full manuscript text (IMRaD) | ⛔ not written — this is the outline |
| All tables / all 3 figures | ⛔ none generated |
| Recompute the two document-derived numbers into hashed artifacts | ⛔ not done |
| Remote push / named URL / Zenodo DOI / `CITATION.cff` | ⛔ outstanding |
| Gate D (similarity + competitor de-dup) | ⛔ not executed |
| Target journal + live IF/JCR/SCIE/word-limit verification | ⛔ TBD, never from memory |
| OpenGWAS JWT re-issue before 2026-11-20 (user's own browser login) | ⏳ external dependency |
| MIMIC S3 review / DUA / BigQuery (Layer 3) | 🔒 LOCKED, 2026-11-20 decision point |
| ARDS 7-step re-run chain | `PENDING` (trigger ≥2,185 cases) |
| Git status | this file + the amendment are **untracked drafts**; MANIFEST (168 rows) and Gate E (168/168) untouched |
