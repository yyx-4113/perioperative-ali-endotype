# Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in Perioperative Acute Lung Injury: A Hypothesis-Generating Multi-Layer Analysis

**CONTENT-COMPLETE v1.0 — 2026-11-09. Journal-neutral manuscript; NOT yet submitted.**

> **Status block (mandatory, do not delete before sealing).** This is the
> content-complete A-route manuscript. It **supersedes v0.1**, which is kept
> in the release as a historical drafting snapshot; all scientific paragraphs
> are byte-identical to v0.1. Text, five tables, three figures, the verified
> reference list, the supplementary material and the journal-neutral
> submission package are complete. Files are registered in `MANIFEST`,
> git-tracked and covered by a release tag. No named remote repository URL or
> Zenodo DOI exists yet, so the data-availability statement remains an explicit
> placeholder. The primary research question was **reformulated post hoc** on
> 2026-11-08; the paper is **hypothesis-generating / methodological**. The
> phrases "pre-specified primary analysis", "confirmatory", "validated",
> "independent confirmation" and "reproducible via repository" are prohibited
> in this version. Still outstanding: a named URL + DOI, a target journal and
> its live-verified format/metrics, an iThenticate report, the author
> signature, journal-specific restructuring, and the 11-20 MIMIC decision.
> See `draft/manuscript/submission/submission_checklist.md`.
>
> Every number below is tagged `[A##]` and resolves to one row of
> `draft/manuscript/numeric_audit_trail.tsv`, which in turn points to a hashed
> `layer1/` / `layer2/` artifact or to a derived TSV recomputed in this session.
> Audit rows `A29`, `A45`–`A47`, `A55`–`A57` and `A79` record the three
> 2026-11-09 numeric corrections and the upstream `p_BH64` repair. They are
> called out in Results and Limitations rather than silently absorbed.

**Author (single author).** Yongxin Yang, B.M. — ORCID 0009-0004-9698-6552.
The Second Affiliated Hospital of Fujian University of Traditional Chinese
Medicine, Fuzhou, Fujian 350003, China. Correspondence: 960856791@qq.com.
Research GitHub: `yyx-4113`. **No MD / PhD / MS suffix.**

**Target journal: TBD.** No impact factor, JCR/CAS quartile, CiteScore, SCIE
status, APC or word limit is stated anywhere in this draft; all such values must
be verified live before a journal is chosen.

---

## Section status (v1.0, 2026-11-09)

| Section | Status | Note |
|---|---|---|
| Abstract | DRAFT written | unstructured; journal-specific structure/word limit still unverified |
| Introduction | DRAFT written | every citation resolved against `references_verified.tsv` |
| Results / Methods / Limitations / Declarations | DRAFT written | two post-hoc disclosures repeated in Methods §4.1 and §7 |
| Discussion | DRAFT written | no new claims beyond §5 |
| Reference list | DRAFT written | 21/21 entries verified via Europe PMC / Crossref; one repository-verified companion source (C1) is listed in §10 |
| Tables 1–5, Figures 1–3 | DONE | generated and hashed into MANIFEST at the 2026-11-09 release; deliberately not cited as evidence until a journal figure policy is checked |
| Submission package | DONE (journal-neutral) | v1.0 text, title page, cover letter, checklist, measured word counts; no journal name or metric asserted |
| Competitor / prior-work disclosure | DONE (author-confirmed 2026-11-09) | the human OLV BALF proteomics report is cited as `[R21]` with companion source C1; no priority claim |
| Supplementary material | DONE | 9 tables (S1–S9) + Methods S1, byte-derived from hashed artifacts; `supplement/supplementary_material.md` |

---

## Abstract

**Background.** Acute respiratory distress syndrome (ARDS) remains common and
lethal after surgery and critical illness `[R12, R13]`, but genetic studies are
constrained by difficult case ascertainment and small case counts `[R02, R05]`.
Whether cardiopulmonary bypass (CPB) and one-lung ventilation (OLV) represent
mechanistically separable endotypes is unresolved.

**Objective.** We asked a **post-hoc reformulated** primary question: how
model-dependent are colocalisation verdicts for plasma-protein *cis* signals,
and how should endophenotype-level evidence be graded when the ARDS endpoint is
underpowered? The original endotype-separation question, registered before
analysis, was not testable at the registered claim level. The reformulation
changed only which question was designated primary; no estimate, threshold,
region or test was added or re-run.

**Methods.** LD-clumped *cis* pQTL instruments from deCODE `[R01]` yielded
`[A12]` independent leads across `[A13]` proteins. Two-sample MR was applied to
the ARDS GWAS `GCST90700332` (`[A01]` cases / `[A02]` controls) `[R02]`, with
binary-outcome power from mRnd `[R08]` and reporting guided by STROBE-MR
`[R15]`. Four high-signal regions were re-tested with the official `coloc
5.2.3` / `susieR 0.14.2` implementation `[R06, R07]` using 1000 Genomes EUR LD
`[R17]`. A pre-specified 14-outcome × 8-gene panel (`[A36]` tests), a 64-test
replication panel with a source-duplication audit, and patient-within paired
GEO transcriptomes with `[A60]` size-matched GO-BP permutations `[R10, R11]`
were analysed; all multiplicity corrections are global `[R16]`.

**Results.** Eight-protein ARDS MR was null, but the minimum detectable OR was
`[A04]` at 80% power, so these nulls are underpowered. Under a single-causal-
variant model three regions supported distinct causal variants, whereas the
official multi-signal analysis identified one CXCL8–neutrophil credible-set
pair with PP.H4 `[A14]` sharing `[A15]`; ENPP2–platelet remained H3-dominant
`[A21]` across `[A24]` regions. No test in the 112-test panel survived BH(112)
(minimum q `[A42]`). Six apparent replications `[A50]` were withdrawn as
byte-identical re-uploads; one distinct-source *technical* replication
survives BH(64) `[A56]` but cohorts overlap UK Biobank and the genuinely
non-UKB attempt was null `[A58]`. Two-arm transcriptomic GO-BP overlap was
`[A59]` (permutation p ≤ 1e-4) and fell to `[A65]` after timepoint matching.

**Conclusions.** Colocalisation verdicts that are robust to prior choice are
not necessarily robust to the number-of-causal-variants model. Public GWAS
resources require explicit source-duplication auditing. The CXCL8 finding
concerns neutrophil count, not ARDS, and all clinical-causal claims remain
unsupported; this is a hypothesis-generating and methodological study whose
primary question was reformulated after results were known.

---

## 1. Introduction

ARDS is defined by timing, oxygenation, bilateral opacities and an identifiable
risk factor `[R12]`, and accounts for a substantial burden of intensive-care
mortality `[R13]`. Perioperative lung injury after CPB and after OLV/thoracic
resection offers two mechanistically plausible but clinically overlapping
insults. A recent plasma-proteomic prediction model in CPB-ARDS identified
early biomarkers `[R20]`, while integrative omics studies have proposed
molecular subphenotypes `[R05]`. A 2026 conference abstract `[R21]` and its
companion thesis (C1, §10) reported increased ENPP2 and PSME2 in bronchoalveolar
lavage fluid after OLV in patients who developed postoperative respiratory
failure. Those are protein-level observations from a separate human cohort;
they make no claim about genetic instruments or colocalisation, and we do not
treat them as validation of, or as priority for, any result reported here.
Whether these two surgical contexts constitute separable endotypes, however,
cannot be settled without paired human observations and an adequately powered
disease endpoint.

Genetic evidence could in principle separate shared from context-specific
mechanisms. Large plasma pQTL resources `[R01, R03, R04]`, curated GWAS summary
statistics `[R18]` and two-sample MR frameworks `[R09, R15]` make it feasible
to test protein-to-outcome effects using *cis* instruments. Colocalisation
testing `[R06]` is the standard guard against interpreting a *cis* MR
association as a shared causal variant. Its most widely used single-causal-
variant formulation is known to be fragile in regions with multiple independent
signals; sum-of-single-effects variable selection `[R07]` and the broader
omnigenic view of complex-trait architecture `[R14]` both motivate a
multi-signal treatment.

Two further problems are specific to re-analysis of public resources. First,
the largest directly usable ARDS GWAS has `[A01]` cases `[A02]`, and a larger
study exists but without publicly downloadable full summary statistics `[R05]`;
binary-outcome power `[R08]` therefore sets a hard ceiling on what a null can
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
corrected before harmonisation. LD clumping used the 1000 Genomes EUR reference
(r² = 0.001, 1000 kb, p < 5×10⁻⁸) via the OpenGWAS `/ld/clump` endpoint. This
yielded **19 independent cis leads across 8 MR-eligible proteins** `[A12, A13]`.
CD163 contributed no lead because it was absent from the EUR reference panel.

The ARDS outcome was Guillen-Guio 2025 (`GCST90700332`): **716 cases / 4,399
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
Bonferroni), **global BH(112)** for the endophenotype panel, **BH(64)** for the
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
patient-within-paired limma model for CPB (effective n = patients, **not**
samples), dataset-level limma followed by Stouffer z meta-analysis for OLV,
babelgene ortholog mapping, GO-BP term-set Jaccard, and **10,000** size-matched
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

---

## 5. Results

Order follows the re-registered evidence tiers: primary → secondary → boundary
→ sensitivity. All null results are retained.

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
causal variant and not a region-wide H4 verdict.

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
exact p or strong evidence.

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
to nominate inflammatory hub genes `[R19]`, and the CAPS cohort built a plasma
proteomic prediction model for CPB-ARDS `[R20]`. We do not reproduce either
gene set or prediction model, do not claim external validation of CAPS, and do
not re-use their numerical results; they serve only as literature anchors for
the biological plausibility of the two surgical contexts.

The same two genes appear in the 2026 human OLV bronchoalveolar-lavage
proteomics report `[R21]` (with its companion thesis, C1). Concordance in gene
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
step re-analysis chain; a larger study exists `[R05]` but its full statistics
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
8. **Layer 3.** MIMIC-IV credentialing is under review; Layer 3 is `LOCKED`.
   There is no clinical endotype clustering, no Berlin ARDS phenotyping, no CAPS
   external validation and no AUC reproduction. The zero-retention rule is the
   reason for absence, not a quiet omission.
9. **Ethics.** No institutional IRB approval; public de-identified data only.
10. **Completeness of this draft.** No named repository URL or Zenodo DOI
    exists yet; the data-availability statement is a placeholder. Gate D is
    unsigned, no target journal is selected, and no journal-specific word count
    or iThenticate similarity report exists. A verified reference list does
    exist (21/21 entries, §10 and `references_verified.tsv`), but that is a
    metadata check, not a similarity or journal-metric check. Single author, no
    external funding statement beyond §8.

---

## 6 / Tables and Figures (not yet cited as evidence)

Five tables were materialised from artifacts into
`draft/manuscript/tables/`; their legends are in `table_legends.md`.
Three PNG figures were generated by `draft/config/draw_figures.R` into
`draft/manuscript/figures/`; captions are in `figure_captions.md`.

**Tables and figures are hashed into MANIFEST as of the 2026-11-09 release.**
This draft still contains **no** "Figure X shows…" evidence statement: a
submission version must add figure citations only after the target journal's
figure policy is checked and the captions are final. Figure 3 deliberately
does **not** draw a null density: the 10,000-permutation null distribution was
not retained, only its median, 95% interval and permutation count.

Table 1 (instruments / R² / power), Table 2 (4 official coloc regions),
Table 3 (three correction families, explicitly separated), Table 4 (Layer 2
primary + 3 executed + 2 non-executable sensitivities) and Table 5
(replication source-duplication audit) are referenced above by number only;
their cells are artifact-derived.

The supplementary material is in `draft/manuscript/supplement/`: nine tables
(S1–S9) are byte-for-byte copies of hashed artifacts or a mechanical parse
of a hashed audit document, `methodsS1_amendments.md` reproduces both
post-hoc amendments in full, and `supplementary_numeric_audit.tsv` resolves
every statistical value in the supplement. No figure or table is cited as
evidence here; the supplement reports data, not additional conclusions.

---

## 8. Declarations (placeholders are explicit)

**Data availability.** `[PLACEHOLDER — NOT SUBMITTABLE]` A named repository URL
under the research account `yyx-4113`, a version tag and MANIFEST checksums
must be inserted **after the remote repository and Zenodo DOI actually exist**.
The phrases "available on request" and "reproducible via repository" are
prohibited until then. No URL, DOI or tag is invented in this draft. The
exact fields to fill, and their acceptance criteria, are enumerated in
`draft/manuscript/submission/submission_checklist.md`.

**Code availability.** Analysis scripts and their versions are listed in the
project README and MANIFEST; the repository will be released under the MIT
license with `CITATION.cff` once the remote is created. Software versions:
R 4.4.3, `coloc 5.2.3`, `susieR 0.14.2`, Python 3.x.

**Ethics.** Public summary GWAS statistics and de-identified public GEO data
only. No institutional IRB approval was obtained; this is disclosed in Methods
§4.4 and Limitations §7.9. MIMIC-IV remains credentialed and `LOCKED`.

**Funding.** This work received no specific external funding. *(To be confirmed
by the author before submission.)*

**Conflict of interest.** The author declares no competing interests. *(To be
confirmed by the author before submission.)*

**Author contributions.** Yongxin Yang: conceptualisation, data curation,
formal analysis, methodology, software, validation, visualisation, writing —
original draft, writing — review and editing. Single author.

**Acknowledgements.** None declared at this drafting stage.

**Registration / protocol statement.** This study was not prospectively
registered. Two post-hoc amendments are disclosed verbatim in Methods §4.1 and
Limitations §7 (2026-11-07 estimator; 2026-11-08 primary question). The
pre-amendment protocol is preserved at git tag `v0.1.0-w0`.

**References.** Twenty-one entries `[R01]`–`[R21]` are listed in §10. Each was
verified against the Europe PMC REST API (Crossref for `[R16]`, the
non-biomedical statistics journal, and `[R21]`, a conference abstract not
indexed by Europe PMC) on 2026-11-09 and recorded, with its query and returned
metadata, in `draft/manuscript/references_verified.tsv`; the machine-formatted
list is `draft/manuscript/references.md`. One further source (C1) has no
DOI/PMID, so it is verified against its institutional DSpace REST API in
`draft/manuscript/companion_sources_verified.tsv` and cited by persistent
handle, not as a numbered journal reference. No citation, journal metric,
impact factor, quartile or accession is stated from memory.

---

## 9. Drafting-round corrections ledger (internal; retained from v0.1)

> This ledger is an internal audit record. It must be removed from the file
submitted to a journal; the release-frozen v0.1 and this v1.0 preserve it
as evidence. Removal is listed in `submission_checklist.md`.

| # | Finding | Action taken | Still pending |
|---|---|---|---|
| 1 | Historical 8-protein "Bonferroni = 1" contradicts artifact `[A29]` and the same document's L803 | Results/Table 3 cite the artifact value; reconciliation TSV written | **CLOSED 2026-11-09**: Addendum 5 corrected in place with dated note, full ledger in Addendum 6 |
| 2 | "40 disease-endpoint tests null" is false at nominal α `[A45–A47]` | Results §5.4 rewritten as 1 nominal hit / 0 FDR survivors | **CLOSED 2026-11-09**: all four downstream documents corrected; old fingerprints re-scanned |
| 3 | `p_BH64` column rank/index misalignment; document "min BH(64) = 0.208, no survival" derived from it | BH(64) recomputed from `p` `[A55, A56]`; R verification **8/8 PASS**; bug disclosed in §5.2 and §7 | **CLOSED 2026-11-09**: `config/decode_mr_replication.py` fixed, hashed artifact repaired (only `p_BH64`, `[A79]` cells), post-repair mismatch `[A57]`, full downstream consistency scan done; see Addendum 6 / ROADMAP §7.10 |
| 4 | Figures generated but not hashed into MANIFEST | no "Figure X shows…" evidence statement in this draft | **CLOSED 2026-11-09**: tables/figures registered in CORE, MANIFEST regenerated, Gate E re-run, release tagged; figure citations remain deliberately absent |
| 5 | Gate D executed only to the automatable extent | see the 2026-11-09 revision of `draft/gate_d_automated_report.md` | iThenticate report, named remote URL + Zenodo DOI, journal metrics and author signature |
| 6 | Status block, Limitations #10 and §4.3 contradicted the completed sections, the verified reference list and §5.5's "no hard-coded count" claim | all four corrected in place 2026-11-09; Gate D now asserts the absence of these stale patterns | none |
| 7 | 2026-11-09 live competitor re-check found a 2026 ATS/AJRCCM abstract and a University of Manitoba thesis reporting ENPP2 and PSME2 upregulation in human OLV BALF proteomics of postoperative respiratory failure | recorded in `gates/gate_d_novelty_check.md` and the Gate D report; **no priority or "first" claim was added** to the text | **CLOSED 2026-11-09**: resolved by ledger item 8 |
| 8 | Author confirmed the 21st reference on 2026-11-09; Europe PMC has no record for the ATS abstract, and the companion thesis has no DOI/PMID | added `[R21]` via Crossref (DOI 10.1093/ajrccm/aamag162.4663) and companion source C1 via the institutional DSpace REST API; §10, `references.md`, `references_verified.tsv` and Gate D item 9 synchronised; Introduction/Discussion gained disclosure-only sentences with an explicit non-validation / no-priority boundary | none; R16 also gained the volume/issue/pages already returned by Crossref (`57(1):289-300`) |
| 9 | 2026-11-09: A-route manuscript completed to content-v1.0 | supplementary material (9 tables + Methods S1 + an artifact-derived numeric audit) assembled from hashed artifacts with a reproducible generator; journal-neutral submission package (title page, cover letter, checklist, measured word counts) written; status block and section table updated; the scientific body is byte-identical to v0.1 and no `[A##]` value, estimate or conclusion changed | named repository URL + Zenodo DOI, target journal and live-verified format/metrics, iThenticate report, author signature, journal-specific restructuring and removal of this internal ledger, 11-20 MIMIC decision |

---

## 10. References

All entries were resolved on 2026-11-09 by `draft/config/verify_references.py`
against Europe PMC (Crossref for `[R16]` and `[R21]`, neither of which is
indexed by Europe PMC); `status = VERIFIED` for 21/21 in
`draft/manuscript/references_verified.tsv`. No journal metric (impact factor,
JCR/CAS quartile, CiteScore, SCIE status) is stated anywhere in this draft.

R01. Ferkingstad E, Sulem P, Atlason BA, et al. Large-scale integration of the plasma proteome with genetics and disease. Nat Genet. 2021;53:1712-1721. doi:10.1038/s41588-021-00978-w. PMID: 34857953.

R02. Guillen-Guio B, Suarez-Pajes E, Tosco-Herrera E, et al. Genome-wide association study of susceptibility to acute respiratory distress syndrome. EBioMedicine. 2025;120:105951. doi:10.1016/j.ebiom.2025.105951. PMID: 41033104.

R03. Sun BB, Maranville JC, Peters JE, et al. Genomic atlas of the human plasma proteome. Nature. 2018;558:73-79. doi:10.1038/s41586-018-0175-2. PMID: 29875488.

R04. Sun BB, Chiou J, Traylor M, et al. Plasma proteomic associations with genetics and health in the UK Biobank. Nature. 2023;622:329-338. doi:10.1038/s41586-023-06592-6. PMID: 37794186.

R05. Du M, Garcia JGN, Christie JD, et al. Integrative omics provide biological and clinical insights into acute respiratory distress syndrome. Intensive Care Med. 2021;47:761-771. doi:10.1007/s00134-021-06410-5. PMID: 34032881.

R06. Giambartolomei C, Vukcevic D, Schadt EE, et al. Bayesian test for colocalisation between pairs of genetic association studies using summary statistics. PLoS Genet. 2014;10:e1004383. doi:10.1371/journal.pgen.1004383. PMID: 24830394.

R07. Wang G, Sarkar A, Carbonetto P, et al. A simple new approach to variable selection in regression, with application to genetic fine mapping. J R Stat Soc Series B Stat Methodol. 2020;82:1273-1300. doi:10.1111/rssb.12388. PMID: 37220626.

R08. Brion MJ, Shakhbazov K, Visscher PM. Calculating statistical power in Mendelian randomization studies. Int J Epidemiol. 2013;42:1497-1501. doi:10.1093/ije/dyt179. PMID: 24159078.

R09. Hemani G, Zheng J, Elsworth B, et al. The MR-Base platform supports systematic causal inference across the human phenome. Elife. 2018;7:e34408. doi:10.7554/elife.34408. PMID: 29846171.

R10. Ritchie ME, Phipson B, Wu D, et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Res. 2015;43:e47. doi:10.1093/nar/gkv007. PMID: 25605792.

R11. Wu T, Hu E, Xu S, et al. clusterProfiler 4.0: A universal enrichment tool for interpreting omics data. Innovation (Camb). 2021;2:100141. doi:10.1016/j.xinn.2021.100141. PMID: 34557778.

R12. ARDS Definition Task Force, Ranieri VM, Rubenfeld GD, et al. Acute respiratory distress syndrome: the Berlin Definition. JAMA. 2012;307:2526-2533. doi:10.1001/jama.2012.5669. PMID: 22797452.

R13. Bellani G, Laffey JG, Pham T, et al. Epidemiology, Patterns of Care, and Mortality for Patients With Acute Respiratory Distress Syndrome in Intensive Care Units in 50 Countries. JAMA. 2016;315:788-800. doi:10.1001/jama.2016.0291. PMID: 26903337.

R14. Boyle EA, Li YI, Pritchard JK. An Expanded View of Complex Traits: From Polygenic to Omnigenic. Cell. 2017;169:1177-1186. doi:10.1016/j.cell.2017.05.038. PMID: 28622505.

R15. Skrivankova VW, Richmond RC, Woolf BAR, et al. Strengthening the Reporting of Observational Studies in Epidemiology Using Mendelian Randomization: The STROBE-MR Statement. JAMA. 2021;326:1614-1621. doi:10.1001/jama.2021.18236. PMID: 34698778.

R16. Benjamini Yoav, Hochberg Yosef. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society Series B: Statistical Methodology. 1995;57(1):289-300. doi:10.1111/j.2517-6161.1995.tb02031.x.

R17. 1000 Genomes Project Consortium, Auton A, Brooks LD, et al. A global reference for human genetic variation. Nature. 2015;526:68-74. doi:10.1038/nature15393. PMID: 26432245.

R18. Sollis E, Mosaku A, Abid A, et al. The NHGRI-EBI GWAS Catalog: knowledgebase and deposition resource. Nucleic Acids Res. 2023;51:D977-D985. doi:10.1093/nar/gkac1010. PMID: 36350656.

R19. Liu W, Liu Y, Zeng Z. The Identification and Experimental Validation of Monocyte/Macrophage-Related Inflammatory Hub Genes in Ventilator-Induced Lung Injury. Cureus. 2026;18:e112627. doi:10.7759/cureus.112627. PMID: 42597971.

R20. Wang Y, Chen L, Yao C, et al. Early plasma proteomic biomarkers and prediction model of acute respiratory distress syndrome after cardiopulmonary bypass: a prospective nested cohort study. Int J Surg. 2023;109:2561-2573. doi:10.1097/js9.0000000000000434. PMID: 37528797.

R21. Chernet D, Rosa S D S, Kormish J, et al. A103-03 The Impact of One-Lung Ventilation on Development of Postoperative Respiratory Failure During Lung Surgery: A Proteomic Approach for Uncovering Biomarkers. American Journal of Respiratory and Critical Care Medicine. 2026;212(Supplement_1):aamag162.4663. doi:10.1093/ajrccm/aamag162.4663.

**Companion source (verified, not numbered).** The thesis accompanying
`[R21]` has no DOI/PMID and is not assigned an `[R##]` number. Its metadata
was read from the institutional DSpace REST API on 2026-11-09 and recorded
in `draft/manuscript/companion_sources_verified.tsv`; the persistent handle
is the citation. It reports the same nested case-control study as `[R21]`,
not an independent replication.

C1. Chernet, Dagem. Effect of one-lung ventilation in developing postoperative respiratory failure after lung resection surgery. 2026-08-15. http://hdl.handle.net/1993/39952. Repository record uuid a90a6e92-bd14-45cc-8e6e-1a3556a96741 (DSpace REST API, VERIFIED 2026-11-09).
