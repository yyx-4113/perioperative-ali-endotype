# Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in Perioperative Acute Lung Injury: A Hypothesis-Generating Multi-Layer Analysis

**PLOS ONE-formatted derivative v1.4 -- 2026-11-30.** Derived from v1.3. **v1.4 completes the presentation layer** -- (j) all three figures are cited in ascending order at first appearance in the Results, each caption immediately following the first citing paragraph in PLOS format `Fig N` with a <=15-word title, and upload-named `Fig1.png`-`Fig3.png` copies were added alongside the artefact-named PNGs; (k) the Data Availability statement now cites the Zenodo concept DOI rather than a version DOI, so it resolves to the newest archived version instead of pinning the paper to a superseded snapshot; (l) the status sentences reflect both changes. The abstract, citation numbering, reference list and every audit-labelled value remain byte-identical to v1.3. The automatable gates pass; competitor-status re-verification remains a manual sign-off. Audit labels in section 5 were not altered.

> **Status update 2026-11-27 -- B11 resolved, G2 = No-Go.** The 2026-11-20 MIMIC-IV decision point was adjudicated under `PROTOCOL.md` §5.5: credentialing was refused on 2026-11-17, no MIMIC-IV data use agreement is signed, BigQuery access is not active and two-subcohort P/F coverage cannot be measured, so the pre-specified G2 = No-Go branch applies. This paper therefore reports Layer 1 (genetic) and Layer 2 (transcriptomic) evidence only. It does not await MIMIC-IV authorisation, contains no MIMIC-IV result, and makes no clinical endotype-verification claim; Layer 3 remains locked and any later MIMIC-IV result can only enter as a post-hoc-labelled revision or a separate paper.

> **Target journal: PLOS ONE** (ISSN 1932-6203; journal code PONE; DOI prefix 10.1371/journal.pone.). Live-verified 2026-11-09 via the publisher site and the Web of Science / JCR gateway: SCIE (Science Citation Index Expanded); 2025 JIF 2.8 (JCR 2026 release); JCR Q2 (multidisciplinary). APC USD 2,477 ("All other articles", PLOS publication-fees page); fee assistance via Research4Life (China not eligible) or PLOS Publication Fee Assistance (apply at submission). Format rules applied: abstract narrative, <=300 words, no citations; no main-text word limit; references Vancouver / ICMJE citation-sequence (first six authors then et al; NCBI journal abbreviations); Data Availability statement retained in manuscript; Funding and Competing Interests provided in the submission system per PLOS ONE policy.

> Every number tagged `[A##]` resolves to `numeric_audit_trail.tsv`; audit rows A29, A45-A47, A55-A57 and A79 record the 2026-11-09 numeric corrections and the `p_BH64` repair. These `[A##]` audit labels are internal and will be stripped at final copyedit; they are retained here for traceability.

**Author (single author).** Yongxin Yang, B.M. -- ORCID 0009-0004-9698-6552. The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China. Correspondence: 960856791@qq.com. Research GitHub: `yyx-4113`. No MD / PhD / MS suffix.

## Abstract

Acute respiratory distress syndrome after surgery and critical illness remains common and lethal, yet genetic studies are constrained by difficult case ascertainment and small case counts. Whether cardiopulmonary bypass and one-lung ventilation represent mechanistically separable endotypes is unresolved. After all analyses were complete, the primary question was reformulated and disclosed in full: how model-dependent are colocalisation verdicts for plasma-protein cis signals, and how should endophenotype-level evidence be graded when the ARDS endpoint is underpowered? LD-clumped cis protein-quantitative-trait-locus instruments were used for two-sample Mendelian randomisation on the ARDS genome-wide association study (716 cases, 4,399 controls), with binary-outcome power calculations and reporting guided by the STROBE-MR checklist. Four high-signal regions were re-tested with the official coloc and susieR implementations using 1000 Genomes European linkage disequilibrium. A pre-specified 14-outcome by 8-gene panel (112 tests), a 64-test replication panel with a source-duplication audit, and paired transcriptomes with size-matched gene-ontology permutations were analysed under global multiplicity control. Eight-protein ARDS Mendelian randomisation was null, but the minimum detectable odds ratio was 1.89 at 80% power, so the nulls are underpowered. Under a single-causal-variant model three regions supported distinct causal variants, whereas the official multi-signal analysis identified one CXCL8-neutrophil credible-set pair with a high shared-signal posterior; ENPP2-platelet remained H3-dominant. No test in the 112-test panel survived false-discovery-rate correction. Six apparent replications were withdrawn as byte-identical re-uploads; one distinct-source technical replication survives but overlaps UK Biobank and the genuinely non-UK-Biobank attempt was null. Transcriptomic overlap was hypothesis-generating only. Colocalisation verdicts robust to prior choice are not necessarily robust to the number-of-causal-variants model. The CXCL8 finding concerns neutrophil count, not ARDS, and all clinical-causal claims remain unsupported.

---

## 1. Introduction

ARDS is defined by timing, oxygenation, bilateral opacities and an identifiable
risk factor `[1]`, and accounts for a substantial burden of intensive-care
mortality `[2]`. Perioperative lung injury after CPB and after OLV/thoracic
resection offers two mechanistically plausible but clinically overlapping
insults. A recent plasma-proteomic prediction model in CPB-ARDS identified
early biomarkers `[3]`, while integrative omics studies have proposed
molecular subphenotypes `[4]`. A 2026 conference abstract `[5]` and its
companion thesis (C1, §10) reported increased ENPP2 and PSME2 in bronchoalveolar
lavage fluid after OLV in patients who developed postoperative respiratory
failure. Those are protein-level observations from a separate human cohort;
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
the largest directly usable ARDS GWAS has `[A01]` cases `[A02]`, and a larger
study exists but without publicly downloadable full summary statistics `[4]`;
binary-outcome power `[15]` therefore sets a hard ceiling on what a null can
mean. Second, public GWAS repositories can contain byte-identical re-uploads of
the same study under different accessions, which would turn a "replication"
into a circular comparison, and many blood-cell GWAS share UK Biobank
participants with the discovery datasets.

We therefore reformulated the primary question **after all analyses had been
completed** (Methods §4.1, Limitations §7) to: (i) determine whether
colocalisation verdicts are model-dependent, (ii) grade the endophenotype-level
evidence without upgrading it to ARDS causality, and (iii) quantify the power
boundary that any future ARDS claim must cross. This paper is explicitly
hypothesis-generating and methodological; it does not claim to validate two
endotypes, to replicate a causal protein effect in independent samples, or to
change the ARDS conclusion.

---

## 4. Methods

### 4.1 Registration and post-hoc disclosures (MANDATORY, verbatim)

> **Methods disclosure (post-hoc reformulation, 2026-11-08).** The primary
> research question was reformulated on 2026-11-08, after all analyses had been
> completed, because the originally registered endotype-separation question was
> rendered untestable at the registered claim level by the absence of human OLV
> paired transcriptomes, six-dimensional cross-arm non-comparability, and an
> ARDS GWAS limited to 716 cases. The reformulation changed only which question
> was designated primary; no estimate, threshold, region, or test was added,
> removed, or re-run, and all pre-specified results — including all null results
> — are reported with their original multiplicity corrections.

> **Methods disclosure (post-hoc estimator amendment, 2026-11-07).** After the
> W0 instrument-count probe showed that the original protocol's expectation of
> fewer than one instrument per protein was wrong, the primary MR estimator was
> amended: `n_iv == 1` → Wald ratio, `n_iv >= 3` → fixed-effect IVW, and
> `n_iv == 2` → `EXPLORATORY_ONLY`. This changed the estimator, not the
> estimates; the original 8-protein family corrections are retained as
> historical, the amended 7-protein PRIMARY family is the reporting family, and
> a parallel strict single-lead Wald track is reported alongside it. All three
> sets of numbers are reported separately and are never mixed.

Both disclosures are repeated in §7 (Limitations), as required by the registered
amendment. Without both, the phrase "pre-specified primary analysis" remains
prohibited.

### 4.2 Data and pre-processing

Plasma pQTL summary statistics were obtained from deCODE; the Excluded variants
list was applied and effect-allele / effect-allele-frequency annotation was
corrected before harmonisation. LD clumping used the 1000 Genomes EUR reference [16]
(r² = 0.001, 1000 kb, p < 5×10⁻⁸) via the OpenGWAS `/ld/clump` endpoint. This
yielded **19 independent cis leads across 8 MR-eligible proteins** `[A12, A13]`.
CD163 contributed no lead because it was absent from the EUR reference panel.

The ARDS outcome was Guillen-Guio 2025 [17] (`GCST90700332`): **716 cases / 4,399
controls**, K = **0.139980** `[A01–A03]`. `config/outcome_registry.py` is the
single source of truth; `config/new_ards_outcome.yaml` remains `PENDING`, so no
larger outcome has been substituted. The largest study with more cases (Du 2021,
`GCST012418`, 1,637 cases) has no publicly downloadable full summary statistics;
the correct statement is that **no directly usable larger ARDS GWAS exists**, not
that no larger GWAS exists.

### 4.3 Statistical analysis

MR used Wald ratios for single-instrument proteins, fixed-effect IVW (with Q,
MR-Egger, weighted median and MR-PRESSO where applicable) for proteins with
≥3 instruments, and `EXPLORATORY_ONLY` for the two-instrument protein
(**PSME2** `[A34]`). `mr_min_iv_for_ivw = 3` and `coloc_pp_h4 = 0.70` were never
changed. Multiplicity families were: the **7-protein PRIMARY family** (BH and
Bonferroni) [18], **global BH(112)** for the endophenotype panel, **BH(64)** for the
replication panel, and the parallel strict-Wald track. No correction family was
chosen after seeing results.

Colocalisation was computed first under the single-causal-variant assumption
(`coloc.abf` / `combine.abf`) and then with the official
`coloc 5.2.3` / `susieR 0.14.2` / `coloc.susie` implementation using exported
1000G EUR LD matrices for **exactly 4 high-signal regions** `[A24]`. Prior
sensitivities (`p12 = 1e-5` and `5e-6`), ΣPP = 1 checks, LD eigenvalue
diagnostics, credible-set overlap and the five disclosed per-region deviations
are reported in the supplementary material. Power used the mRnd binary-outcome
formula with thresholds derived from artifacts, never hard-coded.

Replication required a per-SNP beta/SE comparison between replication and
discovery GWAS; byte-identical re-uploads were classified
`DUPLICATE_SOURCE_NOT_A_REPLICATION` and withdrawn. Layer 2 used a
patient-within-paired limma model [19] for CPB (effective n = patients, **not**
samples), dataset-level limma followed by Stouffer z meta-analysis for OLV,
babelgene ortholog mapping, GO-BP term-set Jaccard [20], and **10,000** size-matched
random gene-set permutations with seed **20261107** `[A60, A64]`. Timepoint,
platform and same-source-drop sensitivities were executed; tissue/cell and
species matching were not executable and are reported as such.

Software: R 4.4.3, Python 3.x, `coloc 5.2.3`, `susieR 0.14.2`,
`MendelianRandomization::mr_ivw` as an independent IVW check. The analysis
repository is versioned with `[A72]` MANIFEST SHA-256 rows, `[A73]`
git-tracked files and `[A74]` annotated tags, with Gates A/B/C/E at PASS.
These three counts live in the numeric audit trail and are re-derived from the
repository on each build, so sealing new artefacts never requires editing this
sentence.

### 4.4 Ethics and data use

Only public summary GWAS statistics and de-identified public GEO data were used;
**no institutional IRB approval was obtained or required for this re-analysis**,
and this is disclosed transparently. MIMIC-IV is credentialed and remains
`LOCKED`; under the project's zero-retention rule its data are never sent to a
cloud LLM. Layer 3 is therefore absent from this paper rather than quietly
omitted.

Public summary statistics and de-identified GEO data were accessed for research purposes between 5 November 2026 and 9 November 2026. The author had no access to information that could identify individual participants at any point during or after data collection, and no individual-level records were obtained for any analysis reported here.

---

## 5. Results

Order follows the re-registered evidence tiers: primary → secondary → boundary
→ sensitivity. All null results are retained.
 Fig 1 shows the two public inputs, the executed layers and the claim boundary.

**Fig 1. Analysis flow and claim boundaries.** The diagram traces the two public inputs — deCODE plasma pQTL summary statistics (19 LD-clumped cis leads, 8 MR-eligible proteins) and the Guillen-Guio 2025 ARDS GWAS (GCST90700332; 716 cases, 4,399 controls) — into Layer 1 (MR and regional/official colocalisation), Layer 2 (paired public CPB and OLV transcriptomes) and the dashed, locked Layer 3 (MIMIC-IV). The red claim-boundary box records that the primary question was re-registered post hoc on 2026-11-08 and that no confirmatory or ARDS-causal inference is made. Layer 3 is locked because credentialing was refused on 2026-11-17 and the pre-specified G2 = No-Go branch applies; no MIMIC-IV data or result appear in this paper. Abbreviations: CPB, cardiopulmonary bypass; OLV, one-lung ventilation; MR, Mendelian randomisation; MIMIC-IV, Medical Information Mart for Intensive Care IV.

### 5.1 Primary: model-dependent colocalisation (4/4 official regions)

Official `coloc.susie` decomposed **4** pre-specified high-signal regions
`[A24]`. In the **CXCL8 × neutrophil count** region (2 pQTL × 9 outcome
credible sets = **18** pairs `[A17]`), one credible-set pair shared the variant
**rs72652916** `[A15]` and reached **PP.H4 = 0.968144991843966** `[A14]`. The
SuSiE-style approximation gave 0.963915 `[A18]`, an absolute difference of
0.00422999184396655 `[A19]`. **The same region also contains distinct signals**:
the maximum PP.H3 across its other pairs was **0.999806357751737** `[A16]`. The
trait is **neutrophil count, not ARDS**. LD matrices had small negative
eigenvalues (minimum −1.2451035×10⁻⁵ `[A20]`); this is reported, not hidden.
Accordingly, this is **one shared credible-set pair**, not a confirmed shared
causal variant and not a region-wide H4 verdict. Fig 2 shows the official PP.H3 and PP.H4 values for all 18 evaluable credible-set pairs in this region.

**Fig 2. Official PP.H3 and PP.H4 by credible-set pair at CXCL8.** (A) Official PP.H3 and (B) official PP.H4 for the 18 CXCL8 × neutrophil-count credible-set pairs in `layer1/coloc_susie_official_all_pairs.tsv`. Axes show the 0-based credible-set indices as stored (`cs_i` ∈ {0, 1}; `cs_j` ∈ {0, 1, 2, 3, 5, 6, 7, 8, 9}); blank cells are pairs absent from the artefact. One pair (`cs_i = 1`, `cs_j = 5`, shared variant rs72652916) reaches PP.H4 = 0.968144991843966, whereas the other evaluable pairs are H3-dominant. This is a single shared credible-set pair for neutrophil count, not a region-wide H4 verdict and not an ARDS finding. Abbreviations: PP.H3 / PP.H4, coloc posterior probability of distinct / shared causal variants.


For **ENPP2 × platelet count** (10 × 2 = **20** pairs `[A23]`), the official
model gave **PP.H3 = 0.999823889391707** `[A21]` with maximum PP.H4
**2.510638×10⁻⁴** `[A22]`: decisive H3, no H4 support. **ENPP2 × CRP** (9 pQTL
credible sets, 0 outcome credible sets) and **CD163 × monocyte count** (0 pQTL
credible sets, 2 outcome credible sets) yielded 0 evaluable pairs each and are
`INDETERMINATE_no_credible_set_official`. Thus prior-robustness under a
single-causal model did **not** imply model-robustness: the decidable verdicts
changed from region-level H3 to a per-credible-set-pair mixture.

Layer 1 provides **shared causal background only** and has **no discriminative
power between the CPB and OLV arms**; no three-layer mutual validation is
claimed anywhere in this paper.

### 5.2 Secondary 1: pseudo-replication in a public GWAS resource

All **64** replication tests are reported `[A48]`. **24** rows used a source
that was byte-identical to its discovery GWAS `[A49]`; within these, **6** had
nominal p < 0.05 and would have been counted as "replications"
`[A50]`. Three identifier pairs accounted for the duplicates
(`ieu-b-30 ≡ ebi-a-GCST90002374`, `ieu-b-34 ≡ ebi-a-GCST90002351`,
`ieu-b-32 ≡ ebi-a-GCST90002316`; **3** pairs `[A51]`). All were reclassified
`DUPLICATE_SOURCE_NOT_A_REPLICATION` and withdrawn (Table 5).

Of **12** pre-specified replication targets `[A52]`, only **5** had a distinct
source `[A53]` (two of those had no usable instrument), and **2** replicated
nominally `[A54]`: ENPP2–platelet (discovery p = 0.00224686 `[A75]`;
replication p = 2.58681e-07 `[A76]`) and ENPP2–GlycA (0.00434847 `[A77]` /
0.00772905 `[A78]`). In a genuinely
non-UKB cohort (Gieger 2011 platelet), ENPP2 gave **p = 0.949776**,
`NOT_replicated` `[A58]`. UK Biobank overlap therefore makes the nominal
results **technical/analytical replication, not independent-sample
replication**.

**Upstream repair applied 2026-11-09.** Recomputing BH(64) from `p` gives a
minimum q of **1.6555584×10⁻⁵** `[A55]` for ENPP2–platelet and **one** FDR
survivor `[A56]`. The originally stored `p_BH64` column was misaligned by an
index/rank bug in `config/decode_mr_replication.py`: BH values computed into an
array indexed by original row position were written back by rank. That column
produced the now-withdrawn document figure "minimum BH(64) = 0.208 with no
survival", which **must not be quoted**. On 2026-11-09 the generating script was
corrected and **only** the `p_BH64` cells of the hashed artifact were rebuilt
from `p`: **[A79]** of the 55 tested cells changed, while every other column
stayed byte-identical to `HEAD`. R `p.adjust(p, "BH", n = 64)` independently
reproduces the repaired column (8/8 checks PASS; maximum absolute difference
4.8×10⁻⁷, entirely from the artifact's six-significant-digit `%.6g`
formatting), and the post-repair row-mismatch count is **[A57]**. No MR estimate
was re-run, no threshold was changed, and no network access was needed. The
single survivor remains a UK Biobank-overlapping distinct-source *technical*
replication, not independent-sample replication; the genuinely non-UKB result
is null `[A58]`.

### 5.3 Secondary 2: two-arm transcriptomic overlap

CPB arm: GSE143780, **5 patients / 10 paired samples** `[A68, A69]`. OLV arm:
**7** datasets assessed, **6** included `[A70, A71]`; one was excluded for
missing probe→symbol annotation. The common human ortholog space contained
**13,013** genes `[A63]`. The primary GO-BP term-set Jaccard was
**0.265927977839335** `[A59]` (CPB 497 terms, OLV 874 terms, 288 shared). With
**10,000** permutations `[A60]` the permutation p was 9.999×10⁻⁵ `[A61]`;
because this equals the resolution floor 1/(n_perm+1) and the null median was
0 `[A62]` with 95% interval [0, 0], it is reported as **p ≤ 1e-4**, not as an
exact p or strong evidence. Fig 3 shows the primary estimate and the three executed sensitivities on the same scale.

**Fig 3. Primary GO-BP overlap and executed sensitivities.** Observed GO-BP term-set Jaccard for the primary CPB-versus-OLV comparison (0.265927977839335) and the three executed sensitivities — timepoint-matched (0.0741324921135647), platform-matched (0.265182186234818) and exclusion of GSE9368 (0.264270613107822) — from `layer2/overlap_permutation.tsv`. No null density is drawn: the 10,000-permutation null distribution was not retained, so p ≤ 1e-4 is reported as the resolution floor 1/(10,000 + 1), not an exact p. Tissue/cell and species matching were `NOT_EXECUTABLE` and are not plotted. The ≈3.6-fold lower timepoint-matched estimate is why the overlap is hypothesis-generating, not confirmatory. Abbreviation: GO-BP, Gene Ontology biological process.


Three sensitivities were executed: timepoint-matched **0.0741324921135647**
`[A65]`, platform-matched 0.265182186234818 `[A66]`, and dropping GSE9368
0.264270613107822 `[A67]`. The timepoint-matched estimate is ≈3.6× smaller
with **both** arms re-run, so the overlap magnitude is strongly
analysis-choice-dependent. Tissue/cell and species matching were
**NOT_EXECUTABLE** and are reported, not omitted. The single-cell arm
(GSE262146) was not executable with the available toolchain and would require
an independent split to avoid double-dipping. The two arms differ in six
dimensions (species, tissue, cell composition, platform, age and timepoint);
the endotype-separation hypothesis H1 is therefore **hypothesis-generating,
not validated**, unless human same-species / same-tissue data with matched
sensitivities become available.

### 5.4 Secondary 3: the ARDS power boundary (all nulls reported)

All **8** proteins were null `[A13]`. Three correction families are reported
separately and must not be mixed (Table 3):

| Family | min p | min BH q | min Bonferroni |
|---|---|---|---|
| Historical 8-protein (IVW primary) | 0.116325540663952 `[A27]` | 0.76154781914077696 `[A28]` | **0.93060432531161597** `[A29]` |
| Amended **7-protein PRIMARY** (reporting family) | 0.116325540663952 `[A27]` | 0.76154781914077696 `[A30]` | 0.81427878464766401 `[A31]` |
| Parallel strict single-lead Wald (7) | 0.116325540663952 `[A27]` | 0.63180535026102114 `[A32]` | 0.81427878464766057 `[A33]` |

The historical family's minimum Bonferroni is **0.9306, not 1**: seven of eight
rows are clipped to 1 by `min(1, p×8)`, while MMP9 sets the family minimum. An
earlier internal note (`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` L792) states
"Bonferroni = 1", which is contradicted by its own L803 ("0.930604 →
0.814279" `[A29, A31]`). This draft cites the artifact-derived value `[A29]`; the note has
**not** been silently edited and is listed for a separate erratum. Independent
R `p.adjust` verification covered **14** rows `[A35]` with maximum absolute
difference 1.11×10⁻¹⁶. PSME2 is `EXPLORATORY_ONLY` `[A34]`; HMOX1 changes
direction between the two estimator tracks (OR 0.789 → 2.081).

All **9** ARDS regional coloc rows `[A25]` had PP.H4 below the 0.70 reporting
threshold (maximum 0.103340632432629 `[A26]`) and are **INDETERMINATE**, which
must not be written as "no colocalisation". The 14-outcome × 8-gene panel
comprised **112** tests `[A36]`, **109** with a p value `[A37]` and **3** with
no harmonised instrument `[A38]`. **13** nominal p < 0.05 were observed
`[A39]` against 5.45 expected under the null `[A40]` (2.3853× `[A41]`), but the
global **BH(112) minimum q was 0.105479024** `[A42]` with **0** FDR survivors
`[A43]`. Of the **40** disease-endpoint tests `[A44]`, **1** was nominally
significant `[A45]` — PSME2 × Sepsis_critical_care, p = 0.0430228 `[A47]` — and
**0** survived BH(112) `[A46]`. The earlier phrasing "all 40 disease-endpoint
tests null" is accurate **only after multiplicity correction** and has been
corrected here.

The minimum detectable OR at 80% power was **1.894674** `[A04]` at ENPP2's
combined cis R² = 0.01862801 `[A05]`. Detecting OR ≤ 1.5 / 1.3 / 1.2 would
require **2,185 / 5,852 / 12,885** cases `[A06–A08]` using the best instrument
basis, or 7,918 / 21,206 / 46,694 `[A09–A11]` using the median. These nulls are
therefore **underpowered**, not evidence of no effect; they cannot be converted
into a positive ARDS claim by changing estimators.

### 5.5 Reproducibility and audit results

MANIFEST contains `[A72]` SHA-256 rows, all entries are git-tracked
(`[A73]` tracked files), and Gate E independently re-hashed every row including
per-file git tracking. These three counts are read live from the repository by
`draft/config/build_numeric_audit_trail.py`, so they update when the manuscript
artefacts are sealed; no literal count is hard-coded here. Gates A, B and C are
PASS and `[A74]` annotated tags exist. The 2026-11-07 estimator amendment has
a documented "old contract FAIL → amendment → PASS" trail. A 112-row panel
`note` correction changed 70 labels with **0** non-note cells changed, and a
13-site ARDS-landscape erratum was applied across the project. **Gate D
(similarity + competitor de-duplication) is reported separately in this
drafting round and is not yet signed off.**

---

## Discussion

### Principal interpretation

The central finding is methodological rather than causal. Under a
single-causal-variant model, three protein–trait regions were H3-dominant and
appeared robust to a 27-point prior grid. Re-analysing the same `[A24]` regions
with the official `coloc.susie` implementation split that apparent uniformity:
one CXCL8–neutrophil credible-set pair reached PP.H4 `[A14]` and shared
`[A15]`, while ENPP2–platelet remained H3-dominant `[A21]` with a maximum PP.H4
of `[A22]`, and two regions had no usable credible sets. **Prior robustness is
not model robustness.** A reviewer who sees only the single-causal-variant
result would conclude "no shared variant"; the multi-signal result supports a
shared signal for one specific pair while leaving the others H3-dominant or
indeterminate. Both statements are conditional on the LD reference, the prior
`p12` and the credible-set definition.

Crucially, the CXCL8 pair concerns **neutrophil count**, not ARDS. The same
region contains H3-dominant pairs `[A16]`, so even this result is a mixture of
shared and distinct signals. It is a statement about the genetic architecture
of a blood-cell trait in a region that also carries a plasma CXCL8 pQTL; it is
not evidence that CXCL8 causes ARDS, and it must not be used to upgrade the
ARDS MR nulls.

### Grading the evidence

All `[A13]` protein MR tests against ARDS were null. This is not evidence of
absence: the minimum detectable OR at 80% power was `[A04]`, and detecting OR
≤ 1.5 would require `[A06]` cases with the best instrument basis. The
pre-specified `[A36]`-test endophenotype panel produced `[A39]` nominal hits
against `[A40]` expected under a global null, but none survived BH(112) at
minimum q `[A42]`. The replication panel adds one distinct-source result that
survives BH(64) `[A56]`; because the cohorts overlap UK Biobank and the
genuinely non-UKB attempt was null `[A58]`, it is a technical replication, not
independent-sample replication. Reporting these three levels separately —
ARDS underpowered null, endophenotype nominal signals with no global FDR
survival, and one technical replication with an FDR-surviving q — is the main
substantive reason for the paper.

The two-arm transcriptomic overlap `[A59]` with permutation p ≤ 1e-4 is likewise
hypothesis-generating. Its value depends strongly on analysis choices:
timepoint matching reduces it to `[A65]`, whereas platform matching `[A66]` and
removal of one study `[A67]` leave it essentially unchanged. We report this
instability rather than selecting the most favourable number; with `[A69]` CPB
patients and six-dimensional cross-arm non-comparability, the overlap cannot
support an endotype claim.

### Relation to existing work and to public resources

A recent ventilator-induced lung injury study reused overlapping GEO datasets
to nominate inflammatory hub genes `[21]`, and the CAPS cohort built a plasma
proteomic prediction model for CPB-ARDS `[3]`. We do not reproduce either
gene set or prediction model, do not claim external validation of CAPS, and do
not re-use their numerical results; they serve only as literature anchors for
the biological plausibility of the two surgical contexts.

The same two genes appear in the 2026 human OLV bronchoalveolar-lavage
proteomics report `[5]` (with its companion thesis, C1). Concordance in gene
identity is directional background only: protein abundance and *cis*-pQTL
instruments are different measurement layers, the outcome definitions and data
sources differ, and no individual-level data are shared. This is neither a
replication nor a validation of our colocalisation findings, and no novelty or
priority is claimed for the ENPP2/PSME2–OLV association.

A more transferable result is the resource audit. `[A49]` of the `[A48]`
replication rows used a source byte-identical to its discovery GWAS; `[A50]`
of these had nominal p < 0.05 and would otherwise have been reported as
replications. Three accession pairs `[A51]` accounted for them. Studies that
treat two OpenGWAS IDs as two cohorts without a byte-level comparison can
therefore manufacture apparent replication. We recommend that MR replication
papers report an explicit source-identity check alongside sample-overlap
assessment.

A related lesson came from our own pipeline. A rank/index misalignment in the
BH write-back produced a plausible but wrong `p_BH64` column and a false
"no global FDR significance" statement; it was found only because every
document-derived number was recomputed from the underlying TSV and checked in
R. The 2026-11-09 repair changed only the corrected q-values `[A79]`, left
every estimate untouched, and is disclosed in §5.2 and §7. Numeric
self-consistency is not correctness.

### What would change the conclusion

Two conditions are pre-specified in the project record and neither is met here.
First, a directly usable ARDS GWAS with at least `[A06]` cases (full genome-wide
summary statistics, no duplicate cohorts) would trigger the registered seven-
step re-analysis chain; a larger study exists `[4]` but its full statistics
are not public, and its case fraction and phenotype are not compatible with the
current projection. Second, a continuous oxygenation or severity phenotype
would have substantially higher power than a binary ARDS endpoint, but no such
publicly usable full summary statistics were identified. Controlled clinical
data remain credentialed and locked; their absence is a data-access limitation,
not a promise of future analyses. Until either condition holds, the ARDS
conclusion is unchanged and no estimator change can manufacture a positive
finding at `[A01]` cases.

### Conclusion

In this public-data re-analysis, colocalisation conclusions depended on the
number-of-causal-variants model, one shared CXCL8–neutrophil credible-set pair
was identified, apparent replications were partly artefacts of duplicate
public uploads, and the ARDS endpoint was demonstrably underpowered. The
appropriate claim is hypothesis-generating and methodological. Confirmatory
claims require a prospectively registered question and independent data.

---

## 7. Limitations

> **Limitations disclosure (post-hoc reformulation, 2026-11-08).** The
> reformulated primary question is post hoc. Consequently all findings,
> including the CXCL8–neutrophil shared-signal credible-set pair, are
> hypothesis-generating and model-dependent, and no confirmatory or
> ARDS-causal inference is made. An earlier post-hoc amendment (2026-11-07)
> changed the primary MR estimator after the W0 instrument-count probe; both
> estimator tracks are reported and all eight proteins remain null under both.

1. **Post-hoc status.** The primary question was reformulated after all results
   were known (2026-11-08), and the primary MR estimator was amended after the
   W0 probe (2026-11-07). Both disclosures appear in Methods §4.1 and here.
   The paper is hypothesis-generating / methodological; confirmatory language
   is prohibited. A confirmatory claim would require prospective registration
   on independent data.
2. **Power.** 716 cases `[A01]` and minimum detectable OR 1.894674 `[A04]`
   make all ARDS MR nulls uninformative about modest effects; all 9 ARDS coloc
   rows are INDETERMINATE `[A25]`.
3. **CXCL8 interpretation.** The endpoint is neutrophil count, not ARDS; the
   same region contains H3-dominant pairs `[A16]`. SuSiE/coloc results depend
   on the LD reference, `p12` prior and credible-set definition; LD matrices
   have small negative eigenvalues `[A20]`.
4. **Multiplicity and replication.** Panel minimum global q = 0.105479024
   `[A42]` with no FDR survival; the 13 nominal hits `[A39]` may be chance.
   Replication sources overlap UK Biobank or are cross-ancestry with low
   coverage; the genuinely non-UKB result was null `[A58]`.
5. **Upstream `p_BH64` defect — repaired 2026-11-09, disclosed here because it
   affected earlier statements.** A rank/index misalignment in
   `config/decode_mr_replication.py` had scrambled the stored BH(64) column and
   produced the false claim "min BH(64) = 0.208, no global FDR significance".
   The script now writes q-values back by original row index; only the
   `p_BH64` cells of the hashed artifact were rebuilt `[A79]`, with a byte-level
   diff confirming that no estimate changed. BH(64) in this paper is derived
   from `p` `[A55]`, R `p.adjust(n = 64)` agrees, and the post-repair mismatch
   count is `[A57]`. The remaining limitation is interpretive, not numerical:
   one distinct-source **technical** replication survives BH(64) `[A56]`, but
   the cohorts overlap UK Biobank, so this is not independent-sample
   replication. Stored q-values carry six-significant-digit formatting
   precision, not full floating-point precision.
6. **Document errata — applied 2026-11-09.** Earlier documents stated
   "Bonferroni = 1" for the historical 8-protein family (the artifact value is
   `[A29]`) and "all 40 disease-endpoint tests null" (there is one nominal hit
   `[A45–A47]` with no FDR survivors `[A46]`). Both have been corrected in
   place with dated notes and a full erratum ledger; all downstream consumers
   were scanned. Two further document-derived numbers (panel enrichment and
   pseudo-replication counts) were materialised into reproducible TSVs rather
   than quoted from prose. None of these corrections changes any estimate or
   ARDS conclusion.
7. **Layer 2.** Only 5 CPB patients `[A69]`; species / tissue / cell / platform
   / age / timepoint mismatch; timepoint matching reduces Jaccard ≈3.6×
   `[A65]`; two matching sensitivities NOT_EXECUTABLE; the permutation p is at
   its resolution floor `[A61]`; the single-cell arm was not executable. Three
   GEO datasets were excluded (GSE85269 no probe annotation; GSE297377 RAW.tar
   truncation; GSE262146 toolchain/independence) — each is reported.
8. **Layer 3.** MIMIC-IV credentialing was refused on 17 November 2026 and no data use agreement was signed, so the pre-specified G2 = No-Go branch of the study protocol applies: Layer 3 is `LOCKED` and absent from this paper by design. There is no clinical endotype clustering, no Berlin ARDS phenotyping, no CAPS external validation and no AUC reproduction. The zero-retention rule is the reason for absence, not a quiet omission, and any future MIMIC-IV result can only enter as a post-hoc-labelled revision or a separate paper.
9. **Ethics.** No institutional IRB approval; public de-identified data only.
10. **Completeness of this draft.** The data-availability statement names the repository, the release tag, the MANIFEST checksums and the Zenodo concept DOI of the archived package, and that deposit is published and resolvable. The author's signature was applied to the submission letter on 2026-11-28. No author-supplied similarity report is included, because PLOS screens submitted content itself with Crossref Similarity Check; a report is not a submission requirement here. The automatable part of Gate D passes and its manual sign-off (competitor re-verification) is a separate step. The target journal is PLOS ONE and its format rules are applied, including figure citations in ascending order with captions in the manuscript and separately uploaded figure files. A verified reference list does exist (21/21 entries, section 10 and `references_verified.tsv`), but that is a metadata check, not a similarity check. Single author, no external funding beyond the statement in section 8.

---

## 6. Tables and figures

Five tables were materialised from artifacts into `draft/manuscript/tables/`;
their legends are in `table_legends.md`. They are cited in ascending order in
the Results (Tables 1-5). Three figures are cited in ascending order in section
5 as Fig 1, Fig 2 and Fig 3; each caption follows the first paragraph that
cites it, and the figure files are uploaded separately as `Fig1.png`,
`Fig2.png` and `Fig3.png`. These are byte-identical copies of the descriptive
artefact-named PNGs in `draft/manuscript/figures/`; all six are hashed into
`MANIFEST`. Figure 3 deliberately does not draw a null density: the 10,000-
permutation null distribution was not retained, only its median, 95% interval
and permutation count.

The supplementary material is in `draft/manuscript/supplement/`: nine tables
(S1-S9) are byte-for-byte copies of hashed artifacts or a mechanical parse of
a hashed audit document, `methodsS1_amendments.md` reproduces both post-hoc
amendments in full, and `supplementary_numeric_audit.tsv` resolves every
statistical value in the supplement. Tables and figures are cited as evidence
in the Results only at the tier stated there; the supplement reports data, not
additional conclusions.

---

## 8. Declarations

**Data availability.** All analysis code, derived summary statistics and audit artefacts are publicly available at `https://github.com/yyx-4113/perioperative-ali-endotype` (MIT licence). The release tag and version corresponding to this manuscript are recorded in `submission/zenodo_deposit.json` and in the Zenodo record, rather than pinned in the manuscript text. Every artefact is listed in `MANIFEST` with its SHA-256 checksum; `bash scripts/make_manifest.sh` regenerates that file and `Rscript gates/gate_e_repro.R` independently re-hashes every row against the git index. All inputs are public: deCODE plasma-proteome pQTL summary statistics, UK Biobank and INTERVAL plasma-proteome pQTL summary statistics, OpenGWAS/IEU GWAS summary statistics, the Guillen-Guio 2025 ARDS GWAS (GCST90700332) and public GEO transcriptome series. No individual-level or protected health data are included, and no restricted MIMIC-IV data were used. The analysis package is deposited on Zenodo under concept DOI `10.5281/zenodo.24671639`, which resolves to the most recent versioned record; the version DOI, publication date, archive filename, byte count and checksum of each version are recorded in the public Zenodo record and in `submission/zenodo_deposit.json`. The concept DOI is cited so that this statement does not go stale when a new tagged version is archived.

**Code availability.** Analysis scripts, their versions and every derived artefact are in the repository above under the MIT licence, with `CITATION.cff` and the `MANIFEST` checksum list at the tagged release. Software versions: R 4.4.3, `coloc 5.2.3`, `susieR 0.14.2`, Python 3.x.

**Ethics.** No human participants were recruited. Only public summary GWAS statistics and de-identified public GEO data were analysed; no institutional IRB approval was obtained or required for this re-analysis, and this is disclosed in Methods 4.4 and Limitations item 9. A completed PLOS Human Participants Research Checklist accompanies the submission. MIMIC-IV is credentialed and `LOCKED`, and no MIMIC-IV data were used.

**Author contributions.** Yongxin Yang: conceptualisation, data curation, formal analysis, methodology, software, validation, visualisation, writing -- original draft, writing -- review and editing. Single author. (CRediT taxonomy entries are also provided in the PLOS ONE submission system.)

**Acknowledgements.** None declared at this drafting stage.

**Registration / protocol statement.** This study was not prospectively registered. Two post-hoc amendments are disclosed verbatim in Methods 4.1 and Limitations 7 (2026-11-07 estimator; 2026-11-08 primary question). The pre-amendment protocol is preserved at git tag `v0.1.0-w0`.

**Funding and competing interests.** Per PLOS ONE policy, the Funding statement and Competing Interests statement are provided in the submission system, not in the manuscript file. The author received no specific funding for this work and declares no competing interests; both are confirmed at submission.

---

## 10. References

All 21 entries were resolved on 2026-11-09 by `draft/config/verify_references.py` against Europe PMC (Crossref for the two non-Europe-PMC-indexed items). Status = VERIFIED for 21/21 in `draft/manuscript/references_verified.tsv`. References are numbered by order of first appearance in the text (Vancouver / ICMJE citation-sequence). No journal metric (impact factor, quartile, CiteScore, SCIE status) is asserted as a claim of this study's quality; the live-verified PLOS ONE descriptors in the header are journal attributes, not quality claims.

[1]. ARDS Definition Task Force, Ranieri VM, Rubenfeld GD, et al. Acute respiratory distress syndrome: the Berlin Definition. JAMA. 2012;307:2526-2533. doi:10.1001/jama.2012.5669. PMID: 22797452.

[2]. Bellani G, Laffey JG, Pham T, et al. Epidemiology, Patterns of Care, and Mortality for Patients With Acute Respiratory Distress Syndrome in Intensive Care Units in 50 Countries. JAMA. 2016;315:788-800. doi:10.1001/jama.2016.0291. PMID: 26903337.

[3]. Wang Y, Chen L, Yao C, et al. Early plasma proteomic biomarkers and prediction model of acute respiratory distress syndrome after cardiopulmonary bypass: a prospective nested cohort study. Int J Surg. 2023;109:2561-2573. doi:10.1097/js9.0000000000000434. PMID: 37528797.

[4]. Du M, Garcia JGN, Christie JD, et al. Integrative omics provide biological and clinical insights into acute respiratory distress syndrome. Intensive Care Med. 2021;47:761-771. doi:10.1007/s00134-021-06410-5. PMID: 34032881.

[5]. Chernet D, Rosa S D S, Kormish J, et al. A103-03 The Impact of One-Lung Ventilation on Development of Postoperative Respiratory Failure During Lung Surgery: A Proteomic Approach for Uncovering Biomarkers. American Journal of Respiratory and Critical Care Medicine. 2026;212(Supplement_1):aamag162.4663. doi:10.1093/ajrccm/aamag162.4663.

[6]. Ferkingstad E, Sulem P, Atlason BA, et al. Large-scale integration of the plasma proteome with genetics and disease. Nat Genet. 2021;53:1712-1721. doi:10.1038/s41588-021-00978-w. PMID: 34857953.

[7]. Sun BB, Maranville JC, Peters JE, et al. Genomic atlas of the human plasma proteome. Nature. 2018;558:73-79. doi:10.1038/s41586-018-0175-2. PMID: 29875488.

[8]. Sun BB, Chiou J, Traylor M, et al. Plasma proteomic associations with genetics and health in the UK Biobank. Nature. 2023;622:329-338. doi:10.1038/s41586-023-06592-6. PMID: 37794186.

[9]. Sollis E, Mosaku A, Abid A, et al. The NHGRI-EBI GWAS Catalog: knowledgebase and deposition resource. Nucleic Acids Res. 2023;51:D977-D985. doi:10.1093/nar/gkac1010. PMID: 36350656.

[10]. Hemani G, Zheng J, Elsworth B, et al. The MR-Base platform supports systematic causal inference across the human phenome. Elife. 2018;7:e34408. doi:10.7554/elife.34408. PMID: 29846171.

[11]. Skrivankova VW, Richmond RC, Woolf BAR, et al. Strengthening the Reporting of Observational Studies in Epidemiology Using Mendelian Randomization: The STROBE-MR Statement. JAMA. 2021;326:1614-1621. doi:10.1001/jama.2021.18236. PMID: 34698778.

[12]. Giambartolomei C, Vukcevic D, Schadt EE, et al. Bayesian test for colocalisation between pairs of genetic association studies using summary statistics. PLoS Genet. 2014;10:e1004383. doi:10.1371/journal.pgen.1004383. PMID: 24830394.

[13]. Wang G, Sarkar A, Carbonetto P, et al. A simple new approach to variable selection in regression, with application to genetic fine mapping. J R Stat Soc Series B Stat Methodol. 2020;82:1273-1300. doi:10.1111/rssb.12388. PMID: 37220626.

[14]. Boyle EA, Li YI, Pritchard JK. An Expanded View of Complex Traits: From Polygenic to Omnigenic. Cell. 2017;169:1177-1186. doi:10.1016/j.cell.2017.05.038. PMID: 28622505.

[15]. Brion MJ, Shakhbazov K, Visscher PM. Calculating statistical power in Mendelian randomization studies. Int J Epidemiol. 2013;42:1497-1501. doi:10.1093/ije/dyt179. PMID: 24159078.

[16]. 1000 Genomes Project Consortium, Auton A, Brooks LD, et al. A global reference for human genetic variation. Nature. 2015;526:68-74. doi:10.1038/nature15393. PMID: 26432245.

[17]. Guillen-Guio B, Suarez-Pajes E, Tosco-Herrera E, et al. Genome-wide association study of susceptibility to acute respiratory distress syndrome. EBioMedicine. 2025;120:105951. doi:10.1016/j.ebiom.2025.105951. PMID: 41033104.

[18]. Benjamini Yoav, Hochberg Yosef. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society Series B: Statistical Methodology. 1995;57(1):289-300. doi:10.1111/j.2517-6161.1995.tb02031.x.

[19]. Ritchie ME, Phipson B, Wu D, et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Res. 2015;43:e47. doi:10.1093/nar/gkv007. PMID: 25605792.

[20]. Wu T, Hu E, Xu S, et al. clusterProfiler 4.0: A universal enrichment tool for interpreting omics data. Innovation (Camb). 2021;2:100141. doi:10.1016/j.xinn.2021.100141. PMID: 34557778.

[21]. Liu W, Liu Y, Zeng Z. The Identification and Experimental Validation of Monocyte/Macrophage-Related Inflammatory Hub Genes in Ventilator-Induced Lung Injury. Cureus. 2026;18:e112627. doi:10.7759/cureus.112627. PMID: 42597971.

**Companion source (verified, not numbered).** The thesis accompanying
`[5]` has no DOI/PMID and is not assigned an `[R##]` number. Its metadata
was read from the institutional DSpace REST API on 2026-11-09 and recorded
in `draft/manuscript/companion_sources_verified.tsv`; the persistent handle
is the citation. It reports the same nested case-control study as `[5]`,
not an independent replication.

C1. Chernet, Dagem. Effect of one-lung ventilation in developing postoperative respiratory failure after lung resection surgery. 2026-08-15. http://hdl.handle.net/1993/39952. Repository record uuid a90a6e92-bd14-45cc-8e6e-1a3556a96741 (DSpace REST API, VERIFIED 2026-11-09).
