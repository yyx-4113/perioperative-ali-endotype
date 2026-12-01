# Model-Dependent Colocalization of a CXCL8 *cis*-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury

**Author.** Yongxin Yang · ORCID 0009-0004-9698-6552
**Affiliation.** The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China
**Correspondence.** 960856791@qq.com

## Abstract
Acute respiratory distress syndrome (ARDS) after surgery and critical illness remains common and lethal, yet genetic studies are constrained by difficult case ascertainment and small case counts. Whether cardiopulmonary bypass and one-lung ventilation are separable is unresolved. **This study did not test that clinical question and analysed no perioperative patient data.** It was not prospectively registered. The primary question was reformulated post hoc after all analyses and is disclosed: how model-dependent are colocalisation verdicts for plasma-protein *cis* signals, and how should endophenotype-level evidence be graded when the ARDS endpoint is underpowered? LD-clumped *cis* protein-quantitative-trait-locus instruments were used for two-sample Mendelian randomisation on the ARDS genome-wide association study (716 cases, 4,399 controls), with binary-outcome power calculations and STROBE-MR reporting. Four outcome-selected endophenotype regions were re-tested with the official coloc and susieR implementations using 1000 Genomes European LD. A pre-specified 112-test endophenotype panel, a 64-test replication panel, and paired transcriptomes with size-matched gene-ontology permutations were analysed under global multiplicity control. Eight-protein ARDS Mendelian randomisation was null, but the minimum detectable odds ratio was 1.89–2.29 at 80% power by approximation; the nulls are underpowered. Under a single-causal-variant model three regions supported distinct variants, whereas multi-signal analysis identified one outcome-selected CXCL8–neutrophil credible-set pair with a high shared-signal posterior; ENPP2–platelet remained H3-dominant. No test in the 112-test panel survived false-discovery-rate correction. In the replication panel 24 of 64 rows reused a byte-identical discovery source, so 6 nominal replications were withdrawn, traced to three OpenGWAS accession pairs; one distinct-source technical replication survives but overlaps UK Biobank; in a fully independent cohort, three of eleven same-analyte targets replicated nominally, one survived correction, none survived leave-one-out. Transcriptomic overlap was hypothesis-generating only, with a degenerate null. Colocalisation verdicts robust to prior choice were not robust to the causal-variant model. All clinical-causal and endotype-verification claims remain unsupported.

## Abbreviations
ARDS, acute respiratory distress syndrome; BH, Benjamini–Hochberg; CPB, cardiopulmonary bypass; *cis*-pQTL, *cis* protein quantitative trait locus; GO-BP, Gene Ontology biological process; IVW, inverse-variance weighted; LD, linkage disequilibrium; MR, Mendelian randomisation; OLV, one-lung ventilation; PP.H3 / PP.H4, posterior probability of distinct / shared causal variants; SuSiE, sum of single effects.

A *credible set* is the smallest group of variants that contains the putative causal variant with a specified probability (here 95%). A high PP.H4 for one credible-set pair therefore means only that the two traits probably share a variant **within that pair**; it does not establish that the protein causes the disease, nor that the whole region shows a shared signal.

## 1. Introduction

ARDS is defined by timing, oxygenation, bilateral opacities and an identifiable
risk factor `[1]`, and accounts for a substantial burden of intensive-care
mortality `[2]`. Perioperative lung injury after CPB and after OLV/thoracic
resection offers two mechanistically plausible but clinically overlapping
insults. A recent plasma-proteomic prediction model in CPB-ARDS identified
early biomarkers `[3]`, while integrative omics studies of ARDS have
nominated a susceptibility locus and candidate genes `[4]`. A 2026 M.Sc. thesis `[5]`
reported increased ENPP2 and PSME2 in bronchoalveolar lavage fluid after OLV in
patients who developed postoperative respiratory failure. Those are protein-level observations from a separate human cohort;
they make no claim about genetic instruments or colocalisation, and we do not
treat them as validation of, or as priority for, any result reported here.
Whether these two surgical contexts constitute separable endotypes, however,
cannot be settled without paired human observations and an adequately powered
disease endpoint.

Genetic evidence could in principle separate shared from context-specific
mechanisms. Large plasma pQTL resources `[6], [7], [8]`, curated GWAS summary
statistics `[9]` and two-sample MR frameworks `[10], [11]` make it feasible
to test protein-to-outcome effects using *cis* instruments. Colocalisation
testing `[12]` is the standard guard against interpreting a *cis* MR
association as a shared causal variant. Its most widely used single-causal-
variant formulation is known to be fragile in regions with multiple independent
signals; sum-of-single-effects variable selection `[13]` and the broader
omnigenic view of complex-trait architecture `[14]` both motivate a
multi-signal treatment.

Two further problems are specific to re-analysis of public resources. First,
the largest directly usable ARDS GWAS has 716 cases and 4,399 controls, and a larger
meta-analysis exists (1,250 European cases but only 1,583 controls) whose full
summary statistics were not publicly available to us `[4]`;
binary-outcome power `[15]` therefore sets a hard ceiling on what a null can
mean. Second, public GWAS repositories can contain byte-identical re-uploads of
the same study under different accessions, which would turn a "replication"
into a circular comparison, and many blood-cell GWAS share UK Biobank
participants with the discovery datasets.

**This is a public-data re-analysis, not a clinical cohort study: no perioperative patient records, no MIMIC-IV data and no new patient-level measurements were analysed.** The perioperative framing identifies the biological context and an unmet clinical need; it does not imply that the two surgical endotypes were tested here. We therefore reformulated the primary question **after all analyses had been completed** (Materials and Methods, Disclosure of post hoc amendments; Limitations) to: (i) determine whether
colocalisation verdicts are model-dependent, (ii) grade the endophenotype-level
evidence without upgrading it to ARDS causality, and (iii) quantify the power
boundary that any future ARDS claim must cross. This paper is explicitly
hypothesis-generating and methodological; it does not claim to validate two
endotypes, to replicate a causal protein effect in independent samples, or to
change the ARDS conclusion.

---

## 2. Materials and Methods

### Disclosure of post hoc amendments

> **Methods disclosure (post-hoc reformulation, 2026-11-08).** The primary
> research question was reformulated on 2026-11-08, after all analyses had been
> completed, because the originally planned endotype-separation question was
> rendered untestable at the planned claim level by the absence of human OLV
> paired transcriptomes, six-dimensional cross-arm non-comparability, and an
> ARDS GWAS limited to 716 cases. The reformulation changed only which question
> was designated primary; no estimate, threshold, region, or test was added,
> removed, or re-run, and all pre-specified results — including all null results
> — are reported with their original multiplicity corrections. The full
> amendment texts are reproduced in S1 Methods.

> **Methods disclosure (post-hoc estimator amendment, 2026-11-07).** After the
> instrument-count probe showed that the original protocol's expectation of
> fewer than one instrument per protein was wrong, the primary MR estimator was
> amended: `n_iv == 1` → Wald ratio, `n_iv >= 3` → fixed-effect IVW, and
> `n_iv == 2` → `EXPLORATORY_ONLY`. This changed the estimator, not the
> estimates; the original 8-protein family corrections are retained as
> historical, the amended 7-protein PRIMARY family is the reporting family, and
> a parallel strict single-lead Wald track is reported alongside it. All three
> sets of numbers are reported separately and are never mixed.

### Data sources and pre-processing

Plasma pQTL summary statistics were obtained from deCODE; the Excluded variants
list was applied and effect-allele / effect-allele-frequency annotation was
corrected before harmonisation. LD clumping used the 1000 Genomes EUR reference [16]
(r² = 0.001, 1000 kb, p < 5×10⁻⁸) via the OpenGWAS `/ld/clump` endpoint. This
yielded **19 independent cis leads across eight proteins**. A ninth
candidate, CD163, contributed no clumped lead because only roughly 13–22% of its Icelandic *cis* variants were represented in the 1000 Genomes European LD panel; 304 variants were harmonised but none survived clumping.

The ARDS outcome was Guillen-Guio 2025 [17] (`GCST90700332`): **716 cases / 4,399
controls**, K = **0.139980**. No larger directly usable outcome was substituted. The largest published study with more cases (Du 2021,
`GCST012418`, 1,637 total cases: 1,250 European and 387 African-American) is
recorded in the GWAS Catalog as having no downloadable full summary statistics;
the correct statement is that **no directly usable larger ARDS GWAS exists**, not
that no larger GWAS exists.

### Statistical analysis

MR used Wald ratios for single-instrument proteins, fixed-effect IVW for proteins with two or more instruments, and an **exploratory-only** designation for the two-instrument protein (PSME2), whose IVW is reported but admits no heterogeneity test. MR-Egger intercept tests were available for the three proteins with ≥3 instruments; one was borderline (HMOX1 intercept p = 0.053), and MR-PRESSO detected no outlier in any protein, so no distortion-corrected estimate was produced. Correction families were the 7-protein primary family (BH [18] and Bonferroni), global BH(112) for the endophenotype panel, BH(64) for the replication panel, and a parallel strict single-lead Wald track. No correction family was chosen after seeing outcome associations; the 7-protein primary family was designated following the instrument-count probe, as disclosed above.

Colocalisation was computed first under the single-causal-variant assumption (`coloc.abf`) and then with the official coloc 5.2.3 / susieR 0.14.2 / coloc.susie implementation using exported 1000 Genomes European LD matrices for four endophenotype regions selected for outcome-side signal. The single-causal results were evaluated over a 27-point prior grid; the official multi-signal run used the package default p12 = 5×10⁻⁶ and no p12 sensitivity analysis was performed for its PP.H4. ΣPP = 1 was asserted for the nine single-causal ARDS coloc rows (S3 Table). LD eigenvalue diagnostics are reported in S4 Table, and the five disclosed implementation deviations are listed in S5 Table; implementation comparison checks are in S6 Table. The four regions were selected because they showed the strongest outcome-side association signal among eight pre-specified panel pairs; this selection is outcome-dependent and therefore exploratory. The SuSiE-style decomposition applied a ridge projection to enforce positive definiteness, whereas the official coloc.susie run used raw near-positive-semidefinite LD matrices (minimum eigenvalues −9.3×10⁻⁶ to −4.0×10⁻⁵; 37–168 negative eigenvalues per region). The small discrepancy between the two implementations therefore reflects both implementation and LD-preprocessing differences. Power used the mRnd binary-outcome first-order formula. Because that formulation applies a probability-scale variance to an odds ratio, the logistic delta-method variance for a binary outcome (1/(N·K·(1−K)·R²)) was computed alongside it, and both are reported with the case counts each implies.

Replication required a per-SNP beta/SE comparison between replication and
discovery GWAS; byte-identical re-uploads were classified
`DUPLICATE_SOURCE_NOT_A_REPLICATION` and withdrawn. Layer 2 used a
patient-within-paired limma model [19] for CPB (effective n = patients, **not**
samples), dataset-level limma followed by Stouffer z meta-analysis for OLV,
babelgene ortholog mapping, GO-BP term-set Jaccard [20], and **10,000** size-matched
random gene-set permutations with seed **20261107**. Timepoint,
platform and same-source-drop sensitivities were executed; tissue/cell and
species matching were not executable and are reported as such.

Software: R 4.4.3, Python 3.x, coloc 5.2.3, susieR 0.14.2, and MendelianRandomization::mr_ivw as an independent IVW check.

### Ethics and data use

Only public summary GWAS statistics and de-identified public GEO data were analysed; the study involved no recruitment, specimen collection or access to identifiable individual-level data, and was therefore not submitted for institutional review; the author's
institution does not require review for secondary analyses of public,
de-identified summary-level data. The source studies obtained their own ethics approvals and informed consent. MIMIC-IV access was not obtained: the PhysioNet credentialing application was declined on 17 November 2026, no data use agreement was signed, and BigQuery access was not activated. Under a pre-specified stopping rule Layer 3 remained locked; **no MIMIC-IV data were used**, and its absence from this paper is a data-access limitation rather than a quiet omission.

Public summary statistics and de-identified GEO data were accessed for research purposes between 5 November 2026 and 9 November 2026. The author had no access to information that could identify individual participants at any point during or after data collection, and no individual-level records were obtained for any analysis reported here.

---

## 3. Results

Order follows the evidence tiers: primary → secondary → boundary
→ sensitivity. All null results are retained.
 Fig 1 shows the two public inputs, the executed layers and the claim boundary.

**Fig 1. Analysis flow and claim boundaries.** The diagram traces the two public inputs — deCODE plasma pQTL summary statistics (19 LD-clumped cis leads, 8 MR-eligible proteins) and the Guillen-Guio 2025 ARDS GWAS (GCST90700332; 716 cases, 4,399 controls) — into Layer 1 (MR and regional/official colocalisation), Layer 2 (paired public CPB and OLV transcriptomes) and the dashed, locked Layer 3 (MIMIC-IV). The red claim-boundary box records that the primary question was reformulated post hoc on 2026-11-08 and that no confirmatory or ARDS-causal inference is made. Layer 3 is locked because credentialing was declined on 2026-11-17; no MIMIC-IV data or result appear in this paper. Abbreviations: CPB, cardiopulmonary bypass; OLV, one-lung ventilation; MR, Mendelian randomisation; MIMIC-IV, Medical Information Mart for Intensive Care IV.

### Colocalisation in four outcome-selected regions

Official `coloc.susie` re-tested four endophenotype regions selected for outcome-side signal. In the **CXCL8 × neutrophil count** region (2 pQTL × 9 outcome
credible sets = **18** pairs), one credible-set pair shared the variant
**rs72652916** and reached **PP.H4 = 0.968144991843966**. The
SuSiE-style approximation gave 0.963915, an absolute difference of
0.00422999184396655. **The same region also contains distinct signals**: the maximum PP.H3 across its other pairs was **0.999806357751737**. The trait is **neutrophil count, not ARDS**. The LD matrix for this region had a small negative eigenvalue (minimum −1.2451035×10⁻⁵); this is reported, not hidden.
Accordingly, this is **one shared credible-set pair**, not a confirmed shared
causal variant and not a region-wide H4 verdict. Fig 2 shows the official PP.H3 and PP.H4 values for all 18 evaluable credible-set pairs in this region.

**Fig 2. Official PP.H3 and PP.H4 by credible-set pair at CXCL8.** (A) Official PP.H3 and (B) official PP.H4 for the 18 CXCL8 × neutrophil-count credible-set pairs. Axes show 0-based indices obtained by subtracting 1 from the 1-based `cs_index` written in the archived credible-set table (`cs_i` ∈ {0, 1}; `cs_j` ∈ {0, 1, 2, 3, 5, 6, 7, 8, 9}). The archived outcome sets are numbered 1–10 with index 5 absent, so the displayed 0-based index 4 is likewise absent; the pair carrying rs72652916 is stored as `cs_j = 6` and displayed as 5. All 18 evaluable pairs are shown. One pair (`cs_i = 1`, `cs_j = 5`, shared variant rs72652916) reaches PP.H4 = 0.968144991843966, whereas the other evaluable pairs are H3-dominant. This is a single shared credible-set pair for neutrophil count, not a region-wide H4 verdict and not an ARDS finding. Abbreviations: PP.H3 / PP.H4, coloc posterior probability of distinct / shared causal variants.


For **ENPP2 × platelet count** (10 × 2 = **20** pairs), the official
model gave **PP.H3 = 0.999823889391707** with maximum PP.H4
**2.510638×10⁻⁴**: decisive H3, no H4 support. **ENPP2 × CRP** (9 pQTL
credible sets, 0 outcome credible sets) and **CD163 × monocyte count** (0 pQTL
credible sets, 2 outcome credible sets) yielded 0 evaluable pairs each and are
`INDETERMINATE_no_credible_set_official`. Thus prior-robustness under a
single-causal model did **not** imply model-robustness: the decidable verdicts
changed from region-level H3 to a per-credible-set-pair mixture. Table 1
summarises the four official verdicts.

**Table 1. Official `coloc.susie` verdicts in the four outcome-selected regions.**

| Region | Gene | Outcome | pQTL CS | Outcome CS | Pairs | max PP.H3 | max PP.H4 | Shared variant | Official verdict |
|---|---|---|---|---|---|---|---|---|---|
| CXCL8 | CXCL8 | Neutrophil count | 2 | 9 | 18 | 0.999806 | 0.968145 | rs72652916 | Shared credible-set pair (H4) |
| ENPP2–CRP | ENPP2 | CRP | 9 | 0 | 0 | — | — | — | Indeterminate (no CS pair) |
| ENPP2–platelet | ENPP2 | Platelet count | 10 | 2 | 20 | 0.999824 | 0.000251 | — | Distinct (H3), no H4 |
| CD163–monocyte | CD163 | Monocyte count | 0 | 2 | 0 | — | — | — | Indeterminate (no CS pair) |

*max PP.H3 and max PP.H4 are maxima over credible-set (CS) pairs, not region-level posterior probabilities. Two regions had no evaluable pair. The four regions were selected on outcome-side signal and are therefore exploratory. Full-precision values are reported in the Results and in the archived region-level table. INDETERMINATE is not evidence of absence of colocalisation.*

Layer 1 provides **shared causal background only** and has **no discriminative
power between the CPB and OLV arms**; no three-layer mutual validation is
claimed anywhere in this paper.

### Source duplication in a public GWAS resource

All **64** replication tests are reported in S2 Table; Table 2 summarises the source-duplication audit. **24** rows used a source
that was byte-identical to its discovery GWAS; within these, **6** had
nominal p < 0.05 and would have been counted as "replications". Three identifier pairs accounted for the duplicates
(`ieu-b-30 ≡ ebi-a-GCST90002374`, `ieu-b-34 ≡ ebi-a-GCST90002351`,
`ieu-b-32 ≡ ebi-a-GCST90002316`; **3** pairs). All were reclassified
`DUPLICATE_SOURCE_NOT_A_REPLICATION` and withdrawn (Table 2).

**Table 2. Replication source-duplication audit.**

| Audit item | Value |
|---|---|
| Replication tests reported | 64 |
| Byte-identical duplicate-source rows | 24 |
| Withdrawn nominal p values in duplicate rows | 6 |
| Duplicate accession pairs | 3 |
| Pre-specified replication targets | 12 |
| Targets with a distinct source | 5 (2 had no usable instrument) |
| Nominal replications among pre-specified targets | 2 |
| Minimum BH(64) q | 1.6555584×10⁻⁵ |
| BH(64) FDR survivors | 1 (technical; UK Biobank-overlapping) |
| Post-repair q-value mismatches | 0 |

*All 64 replication cells are reported in S2 Table. The BH(64) denominator retained all 64 pre-specified cells, including the 24 rows later withdrawn as byte-identical duplicates; this is conservative. The single FDR survivor is a technical replication, not independent-sample replication. Withdrawn p values and the non-UK-Biobank attempts are listed in S2 and S7 Tables.*

All non-UK-Biobank attempts are listed in S7 Table. Of **12** pre-specified replication targets, only **5** had a distinct
source (two of those had no usable instrument), and **2** replicated
nominally: ENPP2–platelet (discovery p = 0.00224686;
replication p = 2.58681e-07) and ENPP2–GlycA (0.00434847 /
0.00772905). In a genuinely
non-UKB cohort (Gieger 2011 platelet `[21]`), ENPP2 gave **p = 0.949776**,
`NOT_replicated`. Two further distinct-source nominal associations lay outside the 12 pre-specified targets (TXNDC5–platelet p = 0.0017; ANXA1–CRP p = 0.023); both were reported in the supplementary panel and neither survived BH(64). UK Biobank overlap therefore makes the nominal results **technical/analytical replication, not independent-sample replication**.

**The Million Veteran Program supplies the only tests independent of both
UK Biobank and deCODE.** Its European-ancestry summary statistics `[22]`
cover eight traits — platelet, white-cell, neutrophil and lymphocyte counts,
C-reactive protein, HbA1c, ferritin and PheCode-defined sepsis — with no UK
Biobank contribution. Seven of those eight are the same analytes the discovery
panel tested; the eighth is not. GlycA has no Veteran file, and the closest
available analyte, HbA1c, is a different molecule with a different genetic
architecture, so the ENPP2–GlycA target could only be tested on a surrogate.
**11 of the 13** pre-specified targets were therefore testable on the same
analyte, **1** only on a substituted analyte (ENPP2–GlycA tested as HbA1c),
and PSME2–sepsis had no usable instrument. Sepsis is an electronic-health-record
phenotype on both sides (PheCode 994.2 in the Veteran panel); neither is
Sepsis-3, so that cell shares a definitional limitation with its discovery
counterpart rather than avoiding one.

Of the **11 same-analyte cells** (S7 Table), **3** were nominally significant
in the direction of the discovery estimate (ENPP2–platelet, p = 4.47695e-07; MMP9–neutrophil, p = 0.027668; MMP9–white cell count, p = 0.040154); **no** same-analyte cell
was direction-discordant; and **8** were null. The
analyte-substituted cell gave a direction-discordant nominal result
(ENPP2–HbA1c, b = +0.03503, p = 0.025940); because GlycA and HbA1c are not the same
trait this is reported as a negative control for the substitution design and
**is not counted as a failed replication of ENPP2–GlycA**.

Four of the 44 cells passed Benjamini–Hochberg at q < 0.05 (S7 Table).
Three are UK Biobank-containing GWAS that partially reuse discovery participants
(ENPP2–platelet, q = 0.000144; ENPP2–white cell count, q = 0.0114; MMP9–neutrophil, q = 0.0396) and are technical replications, not independent ones. The fourth is the
Veteran cell ENPP2–platelet (q = 1.96986e-05), the **only survivor independent of both UK Biobank
and deCODE**. Those 44 cells are not 44 independent
tests: 13 are the Veteran cells above, 8 are UK Biobank-containing GWAS, 20
are BioBank Japan cross-ancestry cells tested for consistency rather than
replication, and 3 are sources whose independence could not be verified.
Correcting over all 44 is conservative but assumes an exchangeability these
cells do not have. Restricting the family to the **13 genuinely independent
cells** gives a minimum q of **5.82004e-06** for the same cell with the same single
survivor, so the survival of ENPP2–platelet does not depend on how the
family is defined.

Instrument coverage, not sample size, decides what these cells can mean.
**6 of the 11** same-analyte cells rested on a single clumped variant, so
each of those estimates is one Wald ratio with no internal consistency
check, and that includes 2 of the 3 nominal hits. The remaining 5 cells
carried three to five instruments and could be tested for robustness. **No
cell in this panel met both criteria for a usable independent
replication** — an estimate that survives correction and also survives
removal of any single instrument.

For the one cell that did survive correction the checks were run
explicitly. ENPP2–platelet gave a fixed-effect IVW of b = −0.0797 (95% CI
−0.1107 to −0.0488, p = 4.47695e-07), heterogeneous (Q = 14.608239 on 4 df,
p = 0.00558669; I² = 72.6%) with a multiplicative random-effects p = 0.00826075.
Leave-one-out analysis showed that the estimate rests on a single variant:
excluding rs7829390 removed the association (b = −0.0423, p = 0.164193), whereas
excluding rs10109973, whose Wald ratio is opposite in direction, removed the
heterogeneity (Q p = 0.321431) and sharpened the estimate (p = 5.09775e-09). A
direction-concordant estimate in a genuinely independent sample that is
instrument-driven and heterogeneous is not a robust independent
replication; because the ENPP2–platelet colocalisation is H3-dominant, it
does not upgrade the case for a shared causal variant either.

**Correction applied 2026-11-09.** Recomputing BH(64) from the reported p values gives a minimum q of **1.6555584×10⁻⁵** for ENPP2–platelet and one FDR survivor. The BH(64) denominator retained all 64 pre-specified replication cells, including the 24 rows later withdrawn as byte-identical duplicates; those rows were excluded from the replication interpretation but retained in the multiplicity denominator, which is conservative. The originally stored q column was misaligned by an index/rank write-back bug. That column produced a now-withdrawn statement of "minimum BH(64) = 0.208 with no survival". On 2026-11-09 the generating script was corrected and only the affected q cells of the archived artifact were rebuilt from the reported p values: 40 of the 55 tested cells changed, while every other column was byte-identical. Before repair, 41 rows differed at full precision; one of these was a six-significant-digit formatting difference rather than a rank miswrite. Independent R `p.adjust(p, "BH", n = 64)` reproduced the repaired column across all 55 tested rows (maximum absolute difference 4.8×10⁻⁷, attributable to six-significant-digit storage); the post-repair mismatch count is zero. No MR estimate was re-run and no threshold was changed. The
single survivor remains a UK Biobank-overlapping distinct-source *technical*
replication, not independent-sample replication; in the two genuinely
non-UKB sources the Gieger 2011 test was a wide null and the Veteran
cohort replicated in direction only (above).

### Two-arm transcriptomic overlap

CPB arm: GSE143780, **5 patients / 10 paired samples**. OLV arm:
**7** datasets assessed, **6** included; GSE85269 was excluded because no
probe→symbol annotation was available for its platform. A separate CPB
single-nucleus dataset (GSE262146) was considered but was not executable,
and GSE297377 (CPB) was excluded because its RAW.tar download was
truncated; neither entered the CPB arm. The common human ortholog space contained
**13,013** genes. The primary GO-BP term-set Jaccard was
**0.265927977839335** (CPB 497 terms, OLV 874 terms, 288 shared). With
**10,000** permutations the permutation p was 9.999×10⁻⁵;
because this equals the resolution floor 1/(n_perm+1) and the null median was 0 with 95% interval 0 to 0, it is reported as **p ≤ 1×10⁻⁴**, not as an exact p or strong evidence. Random size-matched gene sets rarely yield any BH-significant GO-BP term, so the null distribution is degenerate at zero; cases where both arms lacked a significant term were mapped to zero. The permutation test therefore cannot discriminate degrees of shared biology, and the reported bound is not evidence of the magnitude or robustness of shared biology. Fig 3 shows the primary estimate and the three executed sensitivities on the same scale.

**Fig 3. Primary GO-BP overlap and executed sensitivities.** Observed GO-BP term-set Jaccard for the primary CPB-versus-OLV comparison (0.265927977839335) and the three executed sensitivities — timepoint-matched (0.0741324921135647), platform-matched (0.265182186234818) and exclusion of GSE9368 (0.264270613107822) — from the archived overlap analysis. No null density is drawn: the 10,000-permutation null distribution was not retained, so p ≤ 1×10⁻⁴ is reported as the resolution floor 1/(10,000 + 1), not an exact p. Tissue/cell and species matching were not executable and are not plotted. The ≈3.6-fold lower timepoint-matched estimate is why the overlap is hypothesis-generating, not confirmatory. Abbreviation: GO-BP, Gene Ontology biological process.

Table 3 reports the overlap estimates, sensitivities and dataset status.

**Table 3. Two-arm transcriptomic overlap, sensitivities and dataset status.**

| Section | Item | Value / status | Detail |
|---|---|---|---|
| Overlap | Primary GO-BP Jaccard | 0.265928 | CPB 497, OLV 874 terms; 288 shared |
| Overlap | Permutations | 10,000 | Size-matched random gene sets |
| Overlap | Permutation p | ≤1×10⁻⁴ | Resolution floor; null median 0, 95% interval 0 to 0 |
| Overlap | Null distribution | Degenerate at zero | No null density retained |
| Overlap | Common ortholog universe | 13,013 | Human ortholog space |
| Overlap | Timepoint-matched Jaccard | 0.074132 | Both arms re-run at a matched timepoint |
| Overlap | Platform-matched Jaccard | 0.265182 | Five GPL1261 datasets |
| Overlap | Drop GSE9368 Jaccard | 0.264271 | Same-study sensitivity |
| Overlap | Tissue/cell-matched Jaccard | — | Not executable: no reference for deconvolution |
| Overlap | Species-matched Jaccard | — | Not executable: no public mouse CPB/IR transcriptome |
| OLV | GSE9314 | Included | platform=GPL1261 n_ctrl=4 n_vili=4 exposure_h=4 |
| OLV | GSE9368 | Included | platform=GPL1261 n_ctrl=3 n_vili=3 exposure_h=4 |
| OLV | GSE11434 | Included | platform=GPL1261 n_ctrl=5 n_vili=5 exposure_h=3 |
| OLV | GSE11662 | Included | platform=GPL1261 n_ctrl=3 n_vili=3 exposure_h=4 |
| OLV | GSE18341 | Included | platform=GPL1261 n_ctrl=4 n_vili=3 exposure_h=2 |
| OLV | GSE85269 | Excluded | No probe→symbol annotation for GPL16570 |
| OLV | GSE86229 | Included | platform=GPL6246 n_ctrl=5 n_vili=10 exposure_h=3 |
| CPB | GSE143780 | Included | 5 patients / 10 paired samples |
| CPB | GSE297377 | Excluded | RAW.tar download truncated; no paired count matrix |
| CPB | GSE262146 | Not executable | Single-nucleus toolchain and independence requirements |

*CPB effective n is 5 patients, not 10 paired samples. The 10,000-permutation null was degenerate at zero; p ≤ 1×10⁻⁴ is the resolution floor, not an exact p. Tissue/cell and species matching were not executable. GSE85269 (OLV) was excluded for missing probe annotation; GSE297377 (CPB) was excluded because its RAW.tar download was truncated; GSE262146 (CPB single-nucleus) was not executable. Full metrics are in S8 Table.*

Three sensitivities were executed: timepoint-matched **0.0741324921135647**, platform-matched 0.265182186234818, and dropping GSE9368
0.264270613107822. The timepoint-matched estimate is ≈3.6× smaller
with **both** arms re-run, so the overlap magnitude is strongly
analysis-choice-dependent. Tissue/cell and species matching were
**not executable** and are reported, not omitted. The single-cell arm
(GSE262146) was not executable with the available toolchain and would require
an independent split to avoid double-dipping. The two arms differ in six
dimensions (species, tissue, cell composition, platform, age and timepoint);
the endotype-separation hypothesis H1 is therefore **hypothesis-generating,
not validated**, unless human same-species / same-tissue data with matched
sensitivities become available.

### ARDS power boundary and all null results

All **8** proteins were null (Table 4).

**Table 4. cis instruments, variance explained, MR estimates and power.**

| Protein | cis leads | IVs | Method | Role | R² | Minimum OR (80%), first-order | Minimum OR (80%), logistic | OR (95% CI) | p |
|---|---|---|---|---|---|---|---|---|---|
| ANXA1 | 1 | 1 | Wald | PRIMARY | 0.00574522 | 2.624 | 4.435 | 0.727 (0.286–1.848) | 0.5023 |
| CXCL8 | 1 | 1 | Wald | PRIMARY | 0.00092290 | 4.343 | 41.114 | 0.277 (0.034–2.283) | 0.2329 |
| ENPP2 | 5 | 5 | IVW (fixed) | PRIMARY | 0.01862801 | 1.895 | 2.287 | 1.187 (0.631–2.235) | 0.5948 |
| HMOX1 | 3 | 3 | IVW (fixed) | PRIMARY | 0.00453522 | 2.818 | 5.347 | 0.789 (0.198–3.141) | 0.7364 |
| MMP9 | 1 | 1 | Wald | PRIMARY | 0.00251438 | 3.361 | 9.502 | 0.245 (0.042–1.417) | 0.1163 |
| PSME2 | 2 | 2 | IVW (fixed) | EXPLORATORY_ONLY | 0.00602839 | 2.587 | 4.281 | 1.582 (0.522–4.791) | 0.4172 |
| TLR2 | 1 | 1 | Wald | PRIMARY | 0.00111345 | 4.167 | 29.472 | 3.179 (0.163–61.848) | 0.4450 |
| TXNDC5 | 5 | 5 | IVW (fixed) | PRIMARY | 0.01585895 | 1.973 | 2.451 | 1.118 (0.545–2.292) | 0.7615 |

*PSME2 had two instruments and is exploratory only; it is excluded from the 7-protein primary correction family. Two power approximations are reported because they diverge as the instrument weakens. The first-order probability-scale value (mRnd, reference 15) was 1.894674 for ENPP2 at combined cis R² = 0.01862801; the logistic delta-method value for a binary outcome, which uses the asymptotic variance 1/(N·K·(1−K)·R²), was 2.286904 for the same design. Their ratio runs from 0.83 for ENPP2 to 0.11 for CXCL8, so the first-order figure is an optimistic bound and the logistic figure is the conservative one. Detecting OR ≤ 1.5 / 1.3 / 1.2 requires 2,185 / 5,852 / 12,885 cases under the first-order approximation and 2,981 / 7,118 / 14,739 under the logistic one with the best instrument basis; the median basis requires 7,918 / 21,206 / 46,694 and 10,800 / 25,794 / 53,413. The case fraction is fixed at 0.14 throughout, so each case count implies a proportionally larger at-risk control number. Instrument-level values are in the archived analysis files listed under Data availability.*

Three correction families are reported separately and must not be mixed (Table 5):

**Table 5. Correction families, explicitly separated.**

| Family | Tests | Minimum p | Minimum BH q | Minimum Bonferroni | Any q < 0.05 |
|---|---|---|---|---|---|
| Historical 8-protein (IVW primary) | 8 | 0.1163 | 0.7615 | 0.9306 | No |
| Amended 7-protein PRIMARY | 7 | 0.1163 | 0.7615 | 0.8143 | No |
| Parallel strict single-lead Wald (7) | 7 | 0.1163 | 0.6318 | 0.8143 | No |
| Historical strict single-lead Wald (8) | 8 | 0.1163 | 0.6243 | 0.9306 | No |
| Global BH(112) endophenotype panel | 112 | 0.000942 | 0.1055 | 0.1055 | No |
| BH(64) replication panel | 64 | 2.5868×10⁻⁷ | 1.6556×10⁻⁵ | 1.6556×10⁻⁵ | Yes (1) |

*The historical 8-protein family is retained for lineage and must not be mixed with the amended 7-protein reporting family. The historical minimum Bonferroni is 0.9306, not 1. The historical and amended families share a minimum BH q because the largest p value sets the reverse cumulative minimum in both; this does not imply pooling. The BH(64) row is a separate replication family and contains one technical survivor.*

The historical family's minimum Bonferroni is **0.9306, not 1**: seven of eight rows are clipped to 1 by min(1, p×8), while MMP9 sets the family minimum. The amended 7-protein and historical 8-protein families share the same minimum BH q (0.7615) because the largest p value sets the reverse cumulative minimum in both; this numerical identity does not imply that the families were pooled. Independent R `p.adjust` verification covered 14 rows with maximum absolute difference 1.11×10⁻¹⁶. PSME2 was exploratory-only; HMOX1 changed direction between the estimator tracks (OR 0.789 → 2.081) and had a borderline MR-Egger intercept (p = 0.053), consistent with possible directional pleiotropy, so its null is not interpretable as a null causal effect. Tier-stratified BH columns are retained in the supplementary panel but are not co-primary; a post-hoc inflammatory-tier BH would give two q < 0.05 results, which are not used for inference.

All **9** ARDS regional coloc rows (S3 Table) had PP.H4 below the 0.70 reporting
threshold (maximum 0.103340632432629) and are **INDETERMINATE**, which
must not be written as "no colocalisation". The 14-outcome × 8-gene panel
comprised **112** tests, **109** with a p value and **3** with
no harmonised instrument. **13** nominal p < 0.05 were observed against 5.45 expected under the null (2.3853×), but the
global **BH(112) minimum q was 0.105479024** with **0** FDR survivors. Of the **40** disease-endpoint tests, **1** was nominally
significant — PSME2 × Sepsis_critical_care, p = 0.0430228 — and
**0** survived BH(112). The earlier phrasing "all 40 disease-endpoint
tests null" is accurate **only after multiplicity correction** and has been
corrected here.

The minimum detectable OR at 80% power was **1.894674** at ENPP2's
combined cis R² = 0.01862801 under the first-order probability-scale
approximation, and **2.286904** under the logistic delta-method variance
for a binary outcome; the two agree closely for the strongest instrument
and separate as the instrument weakens (ratio 0.83 for ENPP2, 0.11 for
CXCL8). Detecting OR ≤ 1.5 / 1.3 / 1.2 would require **2,185 / 5,852 /
12,885** cases using the best instrument basis under the first-order
approximation, or 2,981 / 7,118 / 14,739 under the logistic one, and
7,918 / 21,206 / 46,694 or 10,800 / 25,794 / 53,413 using the median
instrument basis. These projections hold the case fraction fixed at 0.14,
so each case count implies a proportionally larger at-risk control
number. At 716 cases the power to detect the OR that the first-order
approximation calls 80% detectable is 0.58 under the logistic variance.
These nulls are therefore **underpowered**, not evidence of no effect;
they cannot be converted into a positive ARDS claim by changing
estimators.

---

## 4. Discussion

### Principal interpretation

The central finding is methodological rather than causal. Under a
single-causal-variant model, three protein–trait regions were H3-dominant and
appeared robust to a 27-point prior grid. Re-analysing the same regions
with the official `coloc.susie` implementation split that apparent uniformity:
one CXCL8–neutrophil credible-set pair reached PP.H4 = 0.968144991843966 and shared rs72652916, while ENPP2–platelet remained H3-dominant with a maximum PP.H4 of 0.000251063802260055, and two regions had no usable credible sets. **Prior robustness is
not model robustness.** A reviewer who sees only the single-causal-variant
result would conclude "no shared variant"; the multi-signal result supports a
shared signal for one specific pair while leaving the others H3-dominant or
indeterminate. Both statements are conditional on the LD reference, the prior
`p12` and the credible-set definition.

Crucially, the CXCL8 pair concerns **neutrophil count**, not ARDS. The same
region contains H3-dominant pairs, so even this result is a mixture of
shared and distinct signals. It is a statement about the genetic architecture
of a blood-cell trait in a region that also carries a plasma CXCL8 pQTL; it is
not evidence that CXCL8 causes ARDS, and it must not be used to upgrade the
ARDS MR nulls.

### Duplicate public sources can manufacture apparent replication

24 of the 64 replication rows used a source byte-identical to their own
discovery GWAS, and 6 of those rows carried nominal p < 0.05 that would
otherwise have been reported as replications; three accession pairs
(`ieu-b-30` ≡ `ebi-a-GCST90002374`, `ieu-b-34` ≡ `ebi-a-GCST90002351`,
`ieu-b-32` ≡ `ebi-a-GCST90002316`) accounted for all of them. This is
stated as a result in its own right rather than as a data-cleaning
footnote, because its direction does not depend on the ARDS endpoint
being underpowered, and it generalises to any replication design that
draws both its discovery and its replication sets from a single public
repository. Two OpenGWAS identifiers are not two cohorts. We recommend
that MR replication reports state an explicit source-identity check at
byte or checksum level, alongside the usual sample-overlap assessment.

### Grading the evidence

All protein MR tests against ARDS were null. This is not evidence of
absence: the minimum detectable OR at 80% power was 1.89 to 2.29 depending on the power approximation, and detecting OR ≤ 1.5 would require 2,185 to 2,981 cases with the best instrument basis. The full 112-test panel is in S1 Table. The pre-specified 112-test endophenotype panel produced 13 nominal hits against 5.45 expected under a global null, but none survived BH(112) at minimum q 0.105479024. The replication panel adds one distinct-source result that
survives BH(64); because the cohorts overlap UK Biobank it is a technical
replication, not independent-sample replication, and of the 11 targets testable on the same analyte in a genuinely
independent cohort, one survived correction and none survived leave-one-out. Reporting these three levels separately —
ARDS underpowered null, endophenotype nominal signals with no global FDR
survival, and one technical replication with an FDR-surviving q — is the main
substantive reason for the paper.

The two-arm transcriptomic overlap with permutation p ≤ 1×10⁻⁴ is likewise
hypothesis-generating. Its value depends strongly on analysis choices:
timepoint matching reduces it to 0.0741324921135647, whereas platform matching (0.265182186234818) and removal of one study (0.264270613107822) leave it essentially unchanged. We report this instability rather than selecting the most favourable number; with 5 CPB patients and six-dimensional cross-arm non-comparability, the overlap cannot
support an endotype claim.

### Relation to existing work

A recent ventilator-induced lung injury study integrated seven mouse lung
transcriptomic datasets to nominate inflammatory hub genes `[23]`, and a
prospective CPB cohort built a plasma proteomic prediction model for CPB-ARDS
`[3]`. We do not reproduce either gene set or prediction model, do not claim
external validation of that model, and do not re-use their numerical results; they serve only as literature anchors for
the biological plausibility of the two surgical contexts.

The same two genes appear in the 2026 M.Sc. thesis reporting that nested
case-control study `[5]`. Concordance in gene
identity is directional background only: protein abundance and *cis*-pQTL
instruments are different measurement layers, the outcome definitions and data
sources differ, and no individual-level data are shared. This is neither a
replication nor a validation of our colocalisation findings, and no novelty or
priority is claimed for the ENPP2/PSME2–OLV association.

### A pipeline error that only recomputation caught

A rank/index misalignment in the BH write-back produced a plausible but
wrong q column and a false "no global FDR significance" statement; it was
found only because every document-derived number was recomputed from the
underlying table and checked independently in R. The 2026-11-09 repair
changed only the corrected q values, left every estimate untouched, and is
disclosed in the Results and in the Limitations. Numeric self-consistency
is not correctness: a manuscript can be internally coherent and still
wrong.

### What would change the conclusion

Two conditions are pre-specified in the project record and neither is met here.
First, a directly usable ARDS GWAS with at least 2,185 cases (full genome-wide
summary statistics, no duplicate cohorts) would trigger the pre-specified seven-
step re-analysis chain; a larger meta-analysis exists `[4]` (1,250 European cases, 1,583 controls) but its
full summary statistics were not publicly available to us, and its case fraction
and phenotype are not compatible with the current projection. Second, a continuous oxygenation or severity phenotype
would have substantially higher power than a binary ARDS endpoint, but no such
publicly usable full summary statistics were identified. Controlled clinical data were not accessible for this study; their absence is a data-access limitation,
not a promise of future analyses. Until either condition holds, the ARDS
conclusion is unchanged and no estimator change can manufacture a positive
finding at 716 cases.

### Conclusion

In this public-data re-analysis, colocalisation conclusions depended on the
number-of-causal-variants model, one shared CXCL8–neutrophil credible-set pair
was identified, apparent replications were partly artefacts of duplicate
public uploads, and the ARDS endpoint was demonstrably underpowered. The
appropriate claim is hypothesis-generating and methodological. Confirmatory
claims require a prospectively registered question and independent data.

---

## 5. Limitations

> **Limitations disclosure (post-hoc reformulation, 2026-11-08).** The
> reformulated primary question is post hoc. Consequently all findings,
> including the CXCL8–neutrophil shared-signal credible-set pair, are
> hypothesis-generating and model-dependent, and no confirmatory or
> ARDS-causal inference is made. An earlier post-hoc amendment (2026-11-07)
> changed the primary MR estimator after an instrument-count probe; both
> estimator tracks are reported and all eight proteins remain null under both.

1. **Post-hoc status.** The primary question was reformulated after all results
   were known (2026-11-08), and the primary MR estimator was amended after the
   instrument-count probe (2026-11-07). Both disclosures appear in Materials and Methods and here.
   The paper is hypothesis-generating and methodological. A confirmatory claim would require prospective registration on independent data.
2. **Power.** 716 cases and a minimum detectable OR of 1.89 (first-order
   approximation) to 2.29 (logistic delta method) make all ARDS MR nulls
   uninformative about modest effects; all 9 ARDS coloc rows are
   INDETERMINATE. The two approximations are reported side by side in
   Table 4 because the first-order value is the more optimistic of the
   two, and it is the one an earlier draft quoted alone.
3. **CXCL8 interpretation.** The endpoint is neutrophil count, not ARDS; the
   same region contains H3-dominant pairs. SuSiE/coloc results depend
   on the LD reference, `p12` prior and credible-set definition; LD matrices
   have small negative eigenvalues.
4. **Multiplicity and replication.** Panel minimum global q = 0.105479024 with no
   FDR survival; the 13 nominal hits may be chance. Replication sources overlap UK
   Biobank, so those survivors are technical rather than independent-sample
   replications. In the cohort independent of both UK Biobank and
   deCODE (Veteran cohort), 11 of the 13 pre-specified targets were testable on the
   **same analyte**; 3 were nominally concordant, 8 were null, and none was
   direction-discordant. One further target (ENPP2–GlycA) could only be tested on
   a substituted analyte (HbA1c); that cell was direction-discordant (p = 0.025940) but
   **is not evidence about GlycA**, because the two analytes differ, and it is not
   counted in the concordance summary. Of the same-analyte cells only
   ENPP2–platelet survived correction (q = 1.96986e-05 over 44 estimable cells; q = 5.82004e-06 over the 13
   independent cells alone). That estimate did not survive leave-one-out (dropping
   rs7829390 left p = 0.164193), and the 2 other nominal hits each rest on a single
   variant, so **no independent test here is both FDR-significant and robust to
   instrument removal**. The earlier non-UKB attempt at ENPP2-platelet (Gieger 2011)
   was a wide null (95% CI −11.02 to +10.34). Independent replication therefore
   remains unavailable for every target in the panel, and ENPP2-platelet should be
   read as a direction-concordant but instrument-driven association rather than an
   established effect.

5. **Upstream `p_BH64` defect — repaired 2026-11-09, disclosed here because it
   affected earlier statements.** A rank/index misalignment in
   `config/decode_mr_replication.py` had scrambled the stored BH(64) column and produced the false claim "min BH(64) = 0.208, no global FDR significance". The script now writes q values back by original row index; only the affected cells of the archived artefact were rebuilt, with a byte-level diff confirming that no estimate changed. BH(64) in this paper is derived from the reported p values, independent R `p.adjust(n = 64)` agrees, and the post-repair mismatch count is zero. The remaining limitation is interpretive, not numerical:
   one distinct-source **technical** replication survives BH(64), but
   the cohorts overlap UK Biobank, so this is not independent-sample
   replication. Stored q-values carry six-significant-digit formatting
   precision, not full floating-point precision.
6. **Document errata — applied 2026-11-09.** Earlier documents stated
   "Bonferroni = 1" for the historical 8-protein family (the artefact value is 0.9306) and "all 40 disease-endpoint tests null" (there is one nominal hit with no FDR survivors). Both have been corrected. None of these corrections changes any estimate or ARDS conclusion.
7. **Layer 2.** Only 5 CPB patients; species / tissue / cell / platform
   / age / timepoint mismatch; timepoint matching reduces Jaccard ≈3.6×; two matching sensitivities not executable; the permutation p is at
   its resolution floor; the single-cell arm was not executable. Three
   additional GEO series could not be used: GSE85269 (OLV; no probe
   annotation), GSE297377 (CPB; truncated RAW.tar) and GSE262146 (CPB;
   single-nucleus toolchain and independence requirements). Each is
   reported in the Results and in Table 3.
8. **Layer 3.** MIMIC-IV credentialing was declined on 17 November 2026, no data use agreement was signed, and BigQuery access was not activated, so a pre-specified stopping rule was triggered: Layer 3 is locked and absent from this paper by design. There is no clinical endotype clustering, no Berlin ARDS phenotyping, no external validation of that CPB-ARDS prediction
model and no AUC reproduction. This is a data-access limitation, not a quiet omission.
9. **Ethics.** The study was not submitted for institutional review because it used only public, de-identified summary-level data; the author's institution does not require review for secondary analyses of such data, and no participants were recruited and no specimens were collected.

---

## 6. Data availability

**Data availability.** All analysis code, derived summary statistics and audit artefacts for the Layer 1–2 analysis and its Veteran-cohort replication panel are archived at Zenodo as version 0.8.1 (DOI `10.5281/zenodo.24715689`; archived source package, 32,880,878 bytes, MD5 `3082390b26906ccdf19df27bb5ee8b50`). The concept DOI `10.5281/zenodo.24671639` resolves to the latest version of the same deposit. Version 0.5.1 (DOI `10.5281/zenodo.24673454`), cited in earlier drafts, predates that panel and is superseded. The panel, its eight GWAS Catalog inputs, the merged 44-cell table, the leave-one-out tables and every generating script are archived in the source repository at tag `v0.8.1-zenodo-archive-v2.7` (`https://github.com/yyx-4113/perioperative-ali-endotype/tree/v0.8.1-zenodo-archive-v2.7`, MIT licence), which is the exact code state that produced every number in this manuscript. The manuscript inside that archive is version 2.7; it differs from this version only in this paragraph. Public inputs are deCODE, UK Biobank and INTERVAL plasma-proteome pQTL summary statistics; OpenGWAS/IEU GWAS summary statistics; the Guillen-Guio 2025 ARDS GWAS (GWAS Catalog GCST90700332); the Million Veteran Program European-ancestry summary statistics for platelet count (GCST90476296), white blood cell count (GCST90476451), neutrophil count (GCST90475526), lymphocyte count (GCST90475423), C-reactive protein (GCST90476643), HbA1c (GCST90475091), ferritin (GCST90475311) and PheCode 994.2 sepsis (GCST90479342); GEO series GSE143780 (CPB); and GEO series GSE9314, GSE9368, GSE11434, GSE11662, GSE18341 and GSE86229 (OLV). GSE85269, GSE297377 and GSE262146 were assessed but not analysed, for the reasons stated in the Results and Limitations. No individual-level or protected health data and no MIMIC-IV data were used. Every archived artefact is listed with a SHA-256 checksum in the MANIFEST included in the archive. Release verification commands are in S9 Table.

**Ethics.** The study was not submitted for institutional review: it analysed only public, de-identified summary-level and transcriptomic data, and the author's institution does not require review for secondary analyses of such data. No participants were recruited, no specimens were collected and no identifiable individual-level data were accessed. The originating studies obtained their own ethics approvals and informed consent.

**Author contributions.** Yongxin Yang: conceptualisation, data curation, formal analysis, methodology, software, validation, visualisation, writing – original draft, writing – review and editing (single author).

**Acknowledgments.** None.

**Funding.** The author received no specific funding for this work.

**Competing interests.** The author has declared that no competing interests exist.

**Registration.** This study was not prospectively registered. Two post hoc amendments (2026-11-07 estimator contract; 2026-11-08 primary question) are disclosed in Materials and Methods and Limitations.

---

## 7. References

References are numbered in order of first appearance.

1. ARDS Definition Task Force, Ranieri VM, Rubenfeld GD, Thompson BT, Ferguson ND, Caldwell E, et al. Acute respiratory distress syndrome: the Berlin Definition. JAMA. 2012;307:2526-2533. doi:10.1001/jama.2012.5669. PMID: 22797452.
2. Bellani G, Laffey JG, Pham T, Fan E, Brochard L, Esteban A, et al. Epidemiology, Patterns of Care, and Mortality for Patients With Acute Respiratory Distress Syndrome in Intensive Care Units in 50 Countries. JAMA. 2016;315:788-800. doi:10.1001/jama.2016.0291. PMID: 26903337.
3. Wang Y, Chen L, Yao C, Wang T, Wu J, Shang Y, et al. Early plasma proteomic biomarkers and prediction model of acute respiratory distress syndrome after cardiopulmonary bypass: a prospective nested cohort study. Int J Surg. 2023;109:2561-2573. doi:10.1097/js9.0000000000000434. PMID: 37528797.
4. Du M, Garcia JGN, Christie JD, Xin J, Cai G, Meyer NJ, et al. Integrative omics provide biological and clinical insights into acute respiratory distress syndrome. Intensive Care Med. 2021;47:761-771. doi:10.1007/s00134-021-06410-5. PMID: 34032881.
5. Chernet D. Effect of one-lung ventilation in developing postoperative respiratory failure after lung resection surgery. M.Sc. Thesis, University of Manitoba. 2026. Available from: http://hdl.handle.net/1993/39952.
6. Ferkingstad E, Sulem P, Atlason BA, Sveinbjornsson G, Magnusson MI, Styrmisdottir EL, et al. Large-scale integration of the plasma proteome with genetics and disease. Nat Genet. 2021;53:1712-1721. doi:10.1038/s41588-021-00978-w. PMID: 34857953.
7. Sun BB, Maranville JC, Peters JE, Stacey D, Staley JR, Blackshaw J, et al. Genomic atlas of the human plasma proteome. Nature. 2018;558:73-79. doi:10.1038/s41586-018-0175-2. PMID: 29875488.
8. Sun BB, Chiou J, Traylor M, Benner C, Hsu Y, Richardson TG, et al. Plasma proteomic associations with genetics and health in the UK Biobank. Nature. 2023;622:329-338. doi:10.1038/s41586-023-06592-6. PMID: 37794186.
9. Sollis E, Mosaku A, Abid A, Buniello A, Cerezo M, Gil L, et al. The NHGRI-EBI GWAS Catalog: knowledgebase and deposition resource. Nucleic Acids Res. 2023;51:D977-D985. doi:10.1093/nar/gkac1010. PMID: 36350656.
10. Hemani G, Zheng J, Elsworth B, Wade KH, Haberland V, Baird D, et al. The MR-Base platform supports systematic causal inference across the human phenome. Elife. 2018;7:e34408. doi:10.7554/elife.34408. PMID: 29846171.
11. Skrivankova VW, Richmond RC, Woolf BAR, Yarmolinsky J, Davies NM, Swanson SA, et al. Strengthening the Reporting of Observational Studies in Epidemiology Using Mendelian Randomization: The STROBE-MR Statement. JAMA. 2021;326:1614-1621. doi:10.1001/jama.2021.18236. PMID: 34698778.
12. Giambartolomei C, Vukcevic D, Schadt EE, Franke L, Hingorani AD, Wallace C, et al. Bayesian test for colocalisation between pairs of genetic association studies using summary statistics. PLoS Genet. 2014;10:e1004383. doi:10.1371/journal.pgen.1004383. PMID: 24830394.
13. Wang G, Sarkar A, Carbonetto P, Stephens M. A simple new approach to variable selection in regression, with application to genetic fine mapping. J R Stat Soc Series B Stat Methodol. 2020;82:1273-1300. doi:10.1111/rssb.12388. PMID: 37220626.
14. Boyle EA, Li YI, Pritchard JK. An Expanded View of Complex Traits: From Polygenic to Omnigenic. Cell. 2017;169:1177-1186. doi:10.1016/j.cell.2017.05.038. PMID: 28622505.
15. Brion MJA, Shakhbazov K, Visscher PM. Calculating statistical power in Mendelian randomization studies. Int J Epidemiol. 2013;42:1497-1501. doi:10.1093/ije/dyt179. PMID: 24159078.
16. 1000 Genomes Project Consortium, Auton A, Brooks LD, Durbin RM, Garrison EP, Kang HM, et al. A global reference for human genetic variation. Nature. 2015;526:68-74. doi:10.1038/nature15393. PMID: 26432245.
17. Guillen-Guio B, Suarez-Pajes E, Tosco-Herrera E, Hernandez-Beeftink T, Lorenzo-Salazar JM, Chang D, et al. Genome-wide association study of susceptibility to acute respiratory distress syndrome. EBioMedicine. 2025;120:105951. doi:10.1016/j.ebiom.2025.105951. PMID: 41033104.
18. Benjamini Y, Hochberg Y. Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc Series B Stat Methodol. 1995;57:289-300. doi:10.1111/j.2517-6161.1995.tb02031.x.
19. Ritchie ME, Phipson B, Wu D, Hu Y, Law CW, Shi W, et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Res. 2015;43:e47. doi:10.1093/nar/gkv007. PMID: 25605792.
20. Wu T, Hu E, Xu S, Chen M, Guo P, Dai Z, et al. clusterProfiler 4.0: A universal enrichment tool for interpreting omics data. Innovation (Camb). 2021;2:100141. doi:10.1016/j.xinn.2021.100141. PMID: 34557778.
21. Gieger C, Radhakrishnan A, Cvejic A, Tang W, Porcu E, Pistis G, et al. New gene functions in megakaryopoiesis and platelet formation. Nature. 2011;480:201-208. doi:10.1038/nature10659. PMID: 22139419.
22. Verma A, Huffman JE, Rodriguez A, Conery M, Liu M, Ho YL, et al. Diversity and scale: Genetic architecture of 2068 traits in the VA Million Veteran Program. Science. 2024;385(6706):eadj1182. doi:10.1126/science.adj1182. PMID: 39024449.
23. Liu W, Liu Y, Zeng Z. The Identification and Experimental Validation of Monocyte/Macrophage-Related Inflammatory Hub Genes in Ventilator-Induced Lung Injury. Cureus. 2026;18:e112627. doi:10.7759/cureus.112627. PMID: 42597971.

---

## Supporting Information

**S1 Table. Full 112-test endophenotype MR panel.** All 112 pre-specified tests, including within-tier and global multiplicity columns. File: `S1_Table.tsv`.

**S2 Table. Full 64-row replication panel.** All replication cells, the repaired BH(64) column and the source-identity audit. File: `S2_Table.tsv`.

**S3 Table. Single-causal-model ARDS colocalisation rows.** All nine `coloc.abf` rows. File: `S3_Table.tsv`.

**S4 Table. LD-matrix diagnostics for the four official colocalisation regions.** Eigenvalue, symmetry and positive-semidefiniteness checks. File: `S4_Table.tsv`.

**S5 Table. Five disclosed deviations of the SuSiE-style implementation.** Implementation differences from official `coloc.susie`. File: `S5_Table.tsv`.

**S6 Table. Official-versus-style implementation checks.** Package versions and comparison checks. File: `S6_Table.tsv`.

**S7 Table. All non-UK-Biobank replication attempts.** Every source, including the null Gieger 2011 platelet result and the instrument-driven Veteran-cohort replication. File: `S7_Table.tsv`.

**S8 Table. Layer 2 overlap, permutation and sensitivity metrics.** All overlap metrics and dataset-status rows. File: `S8_Table.tsv`.

**S9 Table. Release verification checklist.** Commands and rules for re-verifying the archived release. File: `S9_Table.tsv`.

**S1 Methods. Post-hoc amendment texts.** Plain-language reproduction of the 2026-11-07 estimator amendment and the 2026-11-08 primary-question reformulation. File: `S1_Methods.md`.
