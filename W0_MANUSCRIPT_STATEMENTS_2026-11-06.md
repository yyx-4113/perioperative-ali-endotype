# W0 — Manuscript-level statements (Layer 1 pQTL cis-MR: instrument availability & power)

> **Status of these statements (read first).** Every number below is measured from a real,
> downloaded source (deCODE Ferkingstad 2021 per-protein GWAS, 15 candidate files = 14.30 GB,
> byte-verified; GWAS-Catalog harmonised ARDS outcome GCST90700332). These statements are a
> **DRAFT for the manuscript** and are internally consistent with the current (**POST-LD-CLUMP**)
> artifacts:
> - `config/decode_pqtl_counts.tsv` (per-protein cis counts, RAW)
> - `layer1/decode_cis_instruments.tsv` (2,386 cis instruments matched to outcome)
> - `layer1/decode_cis_instruments_harmonised.tsv` (1,966 harmonised, POST-Excluded)
> - `layer1/decode_cis_clumped.tsv` (19 independent leads, EUR 1000G)
> - `layer1/decode_mr_power_mrnd_clumped.tsv` (POST-CLUMP mRnd binary power)
> - `layer1/mr_power.tsv` + `config/pqtl_instrument_counts.tsv` (prot-a fallback, measured)
>
> **All refinements complete (POST-LD-CLUMP + POST-EXCLUDED), AND actual MR + colocalisation
> analyses are now complete (see Addendum 2).** deCODE *Excluded variants* (52 MB) filter applied
> 2026-11-06 (dedicated link `download.decode.is/file/081e6f34-d422-4f66-b376-0f1ab6cf5079`;
> `assocvariants.excluded.txt.gz` 53.55 MB / 3,725,210 variants; harmonised 1,971→1,966,
> CD163 309→304, other 8 genes unchanged). CD163 was excluded because all its cis SNPs are absent
> from the 1000G EUR LD panel (Iceland-specific variants). The bottleneck is the 716-case ARDS
> outcome, **not** instrument scarcity. The POST-CLUMP figures are quotable; no pending step can
> turn a negative/neutral result positive — they only tighten the bound.
>
> **Addendum 2 (MR + coloc) is the current inference-level status:** all 8 evaluable proteins
> are null (min p = 0.116, Bonferroni p = 1); colocalisation is **indeterminate, not negative**
> (no ARDS-side association signal; PP.H4 prior-driven). **Do not write "no colocalisation".**
> Additional quotable artifacts: `layer1/decode_mr_estimates.tsv`,
> `layer1/decode_mr_primary_summary.tsv`, `layer1/decode_coloc.tsv`,
> `layer1/decode_coloc_sensitivity.tsv`.
>
> **Addendum 4 is now the current inference-level status for the three follow-up
> questions** (SuSiE multi-signal decomposition, non-UKB replication, larger-ARDS-GWAS
> trigger). It **SUPERSEDES IN PART** Addendum 3's statement that all three
> prior-robust decidable pairs support H3. The ARDS conclusions in Addendum 2 are
> unchanged. Read Addendum 4 before quoting any H3/H4 or replication claim.

---

## 2.x Methods — Instrument selection for cis-MR (Layer 1)

Protein quantitative trait loci (pQTLs) were used as genetic instruments for the exposure
(proteins hypothesised to anchor the perioperative-ALI endotype, H1 anchor set, n = 19 genes).
Candidate instruments were defined as cis-acting: genome-wide significant
(P < 5 × 10⁻⁸) and located within ±1 Mb of the encoding gene's transcription start site (hg38).
Three pQTL resources were evaluated for feasibility and licensing:

1. **deCODE Ferkingstad 2021** (Nat Genet 53:1712; SomaScan v4; 35,559 Icelanders; 4,907
   aptamers). Summary statistics were obtained directly from the study under a
   "scientific use only, no redistribution" agreement; per-protein GWAS files for the 15
   candidate proteins present on the deCODE panel were downloaded locally (14.30 GB, byte-level
   verified) together with the study's extra annotation file (effectAlleleFreq; 441.7 MB).
   deCODE is an Icelandic cohort and is therefore **independent of the UK Biobank–derived**
   ARDS discovery sample, minimising sample overlap in the two-sample framework.
2. **UKB-PPP (Sun 2023, Olink; 2,923 proteins; 54,219 UKB participants)** — the most modern
   resource, but it is UK Biobank–based and therefore **shares samples with the ARDS outcome**
   (which includes UKB in its discovery cohorts). It was retained only as a flagged sensitivity
   analysis pending quantification/removal of overlap, not as the primary exposure.
3. **OpenGWAS `prot-a` (Sun 2018, INTERVAL SomaScan; N = 3,301)** — measured as a callable
   fallback only. It was found to cover only 8/19 candidate genes and to provide a cis
   instrument for just 1/19 (MMP9), confirming it cannot serve as the primary exposure.

deCODE was selected as the **primary pQTL exposure** on the basis of (i) adequate
cis-instrument coverage of the candidate set, (ii) European ancestry compatible with the
outcome, and (iii) Icelandic (non-UKB) origin that preserves two-sample independence for the
ARDS outcome. The ARDS outcome was the GWAS-Catalog harmonised summary statistics for
GCST90700332 (Guillen-Guio et al., EBioMedicine 2025; 716 discovery cases / 4,399 at-risk
controls; CC0). Because deCODE is reported in hg38 and the outcome in hg37, instruments were
matched to the outcome **by rsID** (coordinate-system independent), requiring no liftover.
For each protein with ≥1 cis instrument, instrument strength was assessed via the F statistic
(F = R²(n−2)/(1−R²), with R² = 2·EAF·(1−EAF)·β²), and statistical power was computed as the
minimum detectable odds ratio (OR) at α = 0.05 and 80% target power.

---

## 3.x Results — pQTL instrument availability

Of the 19 H1-anchor candidate proteins, **15 were present on the deCODE panel**; four
(NPC2, PPARG, EGR1, CCR1) are not measured by the deCODE SomaScan and are out of scope for the
cis-MR primary analysis (they remain addressable via UKB-PPP or alternative sources).
Among the 15 panel-covered candidates, **9 carried at least one cis pQTL instrument** at
genome-wide significance (Table). The remaining 6 (CCL2, IL10, IL1B, IL6, IL36G, CTSL) showed
genome-wide-significant associations only in *trans* and therefore yield no cis instrument
under the ±1 Mb rule.

**Table. deCODE Ferkingstad 2021 cis-pQTL instruments per candidate protein (RAW, pre-LD-clump).**

| Candidate gene | On deCODE panel | cis instruments (RAW) | Matched to ARDS outcome |
|---|---|---|---|
| ENPP2 | Yes | 2,174 | 1,328 |
| CD163 | Yes | 529 | 371 |
| TXNDC5 | Yes | 494 | 280 |
| ANXA1 | Yes | 294 | 164 |
| PSME2 | Yes | 266 | 162 |
| HMOX1 | Yes | 132 | 54 |
| TLR2 | Yes | 47 | 17 |
| CXCL8 | Yes | 22 | 3 |
| MMP9 | Yes | 19 | 7 |
| CCL2 | Yes | 0 (trans only) | 0 |
| IL10 | Yes | 0 (trans only) | 0 |
| IL1B | Yes | 0 (trans only) | 0 |
| IL6 | Yes | 0 (trans only) | 0 |
| IL36G | Yes | 0 (trans only) | 0 |
| CTSL | Yes | 0 (trans only) | 0 |
| NPC2 | **No** | — | — |
| PPARG | **No** | — | — |
| EGR1 | **No** | — | — |
| CCR1 | **No** | — | — |

*Summary: 15/19 candidates on panel; 9/15 with ≥1 cis instrument (3,977 RAW cis signals,
2,386 matched to the outcome); 6/15 on-panel but cis-null; 4/19 absent from deCODE. After EUR
1000G LD clumping, 8/9 cis-instrumented proteins retained independent instruments (19 leads;
CD163 excluded — its cis SNPs are absent from the 1000G EUR panel).*

This directly contradicts the earlier assumption (derived from the 2018 INTERVAL resource) that
candidate proteins are instrument-poor. The 2018 resource covered only 8/19 candidates and
provided a cis instrument for just MMP9 (1 independent IV); the deCODE resource shows that the
candidate set is, in fact, richly instrumented. The apparent "weak-instrument problem" was a
property of the older, smaller source, not of the biology.

---

## 3.y Results — Statistical power of cis-MR for ARDS

After EUR 1000G LD clumping, **8 of the 9 cis-instrumented proteins retained independent
instruments** (19 independent leads total; CD163 lost all instruments because its cis SNPs are
absent from the 1000G EUR LD panel — an Iceland-specific variant limitation, confirmed by
`ld/reflookup`). The 8 eligible proteins matched the ARDS outcome by rsID; every clumped
instrument exceeded the strength threshold (**minimum F > 10**; range 32.7–204.3 across the
eight proteins), so **no weak-instrument concern applies**. ENPP2 and TXNDC5 each retain 5
independent leads; HMOX1 3; PSME2 2; ANXA1, CXCL8, MMP9, TLR2 1 each.

The limiting factor is the **outcome sample size**, not the instruments. With 716 ARDS cases,
the POST-CLUMP minimum detectable OR at 80% power and α = 0.05 is: **single most-powered
instrument (empirical, real logistic SE) 2.90 (ENPP2) – 69.58 (TLR2)**; mRnd binary-closed-form
cross-check 2.11–4.34; **IVW over independent leads (empirical) 1.89 (ENPP2) – 69.58 (TLR2)**,
mRnd 1.89–4.17. The most strongly instrumented candidates (ENPP2, TXNDC5; mRnd IVW ~1.9) permit
the tightest bounds; sparsely instrumented candidates (TLR2, CXCL8, MMP9; single lead) are only
informative for extreme effect sizes. Observed-effect power is ~5%: the design has essentially
no discriminatory ability for biologically plausible (small-to-moderate) effects.

---

## 4.x Sensitivity analysis — FinnGen ARDS outcome

A FinnGen ARDS GWAS was reserved as a sensitivity outcome. Two releases exist and were
deliberately not conflated:
- **Plan A (default):** OpenGWAS `finn-b-J10_ARDS` — 165 cases / 216,363 controls (FinnGen
  early release, 2021, GRCh37). Verified callable; zero additional download; consistent with
  the OpenGWAS stack already in use.
- **Plan B (only if the extra cases are explicitly required):** FinnGen R12 `J10_ARDS` —
  431 cases / 493,301 controls, downloaded directly from FinnGen (it is **not** in the
  OpenGWAS catalogue) and explicitly flagged as "not OpenGWAS".

Because generic ARDS MR is, in any case, underpowered at a few hundred cases, the choice between
165 and 431 cases is a sensitivity-analysis detail and does not alter the primary conclusion
skeleton. Plan A is the default to avoid introducing a second non-OpenGWAS source with its
attendant version/format risk.

---

## 5.x Strengths and limitations

**Strengths.**
- Instrument selection and power are **measured from real, downloaded summary statistics**, not
  assumed. The prior "instrument-poor" inference is empirically reversed.
- The primary pQTL exposure (deCODE, Icelandic) is **independent of the UKB-derived ARDS
  outcome**, reducing sample-overlap bias that would affect a UKB-PPP-based primary analysis.
- rsID-based harmonisation makes the hg38↔hg37 coordinate mismatch irrelevant (no liftover
  needed), removing a common source of dropped instruments.

**Limitations (stated honestly).**
- **EUR 1000G LD clumping is complete**; 19 independent leads remain across 8 proteins. **CD163
  was excluded** because all its cis SNPs are absent from the 1000G EUR LD panel (the deCODE
  Icelandic cohort carries Iceland-specific variants not represented in the 1000G EUR reference
  panel) — this is a panel-coverage limitation, not a data error, and is reported transparently.
- deCODE's **Excluded variants** (quality exclusions, 52 MB) were applied on 2026-11-06 via the
  dedicated download link (the per-protein `4bf0365f` folder does not contain them); this
  marginally reduced counts (harmonised 1,971→1,966; CD163 309→304; the 8 eligible proteins
  unchanged), and does not alter any conclusion.
- **Allele-direction harmonisation is complete** for instrument selection (palindromic and
  allele-mismatch variants removed); the power bounds use the real harmonised effect sizes.
  Causal-effect point estimates still require the MR estimation step and are not reported here.
- The **716-case ARDS outcome** caps achievable power; this is an inherent limitation of the
  available ARDS genetics, not remediable by instrument choice. Multi-cohort meta-analysis or
  the R12 FinnGen outcome (Plan B) are the available routes to more power.
- Four candidates (NPC2, PPARG, EGR1, CCR1) are **absent from deCODE**; if any prove central to
  H1, they require UKB-PPP or an alternative source.

---

## 6.x Claim-type statement (what this permits)

The evidence supports an **exploratory / neutral** claim, not a positive causal claim:
> "Candidate perioperative-ALI endotype proteins are adequately instrumented by cis-pQTLs in a
> modern Icelandic resource (deCODE), and the resulting cis-MR is free of weak-instrument
> bias; however, the available ARDS outcome (716 cases) limits statistical power such that only
> very large protein→ARDS effects are detectable. A null or non-significant cis-MR result must
> therefore be interpreted as underpowered, not as evidence of no effect, until larger ARDS
> genetics or multi-protein panel approaches are applied."

This is strictly distinct from the earlier (refuted) framing of "no usable cis instruments →
insufficient evidence." A positive causal claim remains deferred pending (i) LD-clumped
instruments, (ii) completed direction harmonisation with causal-effect estimation, and
(iii) mRnd cross-validation of the power bounds.

---

## Addendum — post-harmonisation + mRnd + LD clumping (2026-11-06; POST-LD-CLUMP)

The statements above are validated and unchanged in conclusion. Two refinements were added
after the draft, both reproducible from the real downloaded data (no token required):

1. **Full allele-direction harmonisation** (`config/decode_harmonise.py`). Of the 2,386 cis
   instruments matched to the ARDS outcome by rsid, **1,971 were retained as harmonised**
   after removing 324 palindromic (A/T, G/C; strand-ambiguous) and 88 allele-mismatch
   variants. Exposure alleles/effect-allele frequencies were taken from the deCODE *Extra
   annotation* file (the corrected source), **not** ImpMAF and **not** the per-protein files
   (which carry a multiallelic `effectAllele=otherAllele` bug that the annotation corrects).
   This is the formal completion of step "complete direction harmonisation": it removes
   SNPs whose orientation cannot be determined, which the earlier `|β|`-based power probe
   silently kept.

2. **mRnd binary-outcome power cross-check** (`config/decode_power_mrnd.R`), formula verified
   against the official CNSGenomics/mRnd `binary_derivation.md` (K = 716/5115 = 0.1400; the
   ARDS outcome is case-control, so a binary correction applies):
   - **Empirical single-instrument minimum detectable OR = 2.90–27.96** (ENPP2 best,
     TLR2 worst). This uses the *actual* logistic standard error of the ARDS outcome and is
     the accurate post-hoc bound; it is numerically identical to the earlier `|β|` probe
     (harmonisation only flips signs, not magnitudes).
   - **mRnd closed-form single-instrument OR = 2.11–4.34**, a more optimistic prospective
     cross-check that assumes average outcome precision (N·K(1−K)) rather than the per-SNP
     empirical SE; the two agree on ranking.
   - **Combined IVW OR is PRE-CLUMP and inflated** (ENPP2 R²_combined = 3.38 > 1 is
     physically impossible — correlated SNPs counted as independent). **Combined power is
     NOT quotable until EUR 1000G LD clumping is applied.**

**LD clumping is now complete (2026-11-06).** Because `ieugwasr::ld_clump` segfaults on
Windows R-4.4.3 (the httr layer against `gwas-api.mrcieu.ac.uk`, which is also unreachable from
this sandbox), clumping was performed by calling `https://api.opengwas.io/api/ld/clump` directly
with a Bearer JWT (parameters `rsid/pval/pthresh=5e-8/r2=0.001/kb=1000/pop=EUR`). The 1,971
harmonised IVs (POST-Excluded, 1,966) collapsed to **19 independent leads across 8 proteins**; CD163 dropped to zero
(all cis SNPs absent from the 1000G EUR panel, confirmed by `ld/reflookup`). The POST-CLUMP mRnd
binary power is in `layer1/decode_mr_power_mrnd_clumped.tsv` and is **quotable** (single-
instrument empirical min OR 2.90–69.58; mRnd 2.11–4.34; IVW empirical 1.89–69.58, mRnd
1.89–4.17; all clumped min_F > 10). The deCODE *Excluded variants* filter (52 MB) was applied 2026-11-06 (dedicated link; harmonised 1,971→1,966, CD163 309→304), marginally reducing counts;
the conclusion (outcome-limited, not instrument-limited power) is unaffected.

---

## Addendum 2 — MR estimates and colocalisation (2026-11-06; actual inference)

> **Status:** the refinement chain (harmonisation → Excluded → LD clumping → mRnd) is closed,
> **and the actual MR and colocalisation analyses are now complete**. All findings are null;
> the cause is the 716-case ARDS outcome, consistent with the a priori power bound.

### A2.1 Methods (quotable)

We estimated the effect of each genetically predicted protein on ARDS risk using the
LD-clumped independent cis instruments (19 lead variants across 8 proteins). Exposure
effects were deCODE pQTL betas in SD units of the rank-inverse-normal-transformed protein
level; outcome effects were log-odds ratios from the ARDS GWAS (GCST90700332; Guillen-Guio
et al., *EBioMedicine*, 2025; 716 cases and 4,399 at-risk controls from GEN-SEP, SepNet and
UK Biobank; N = 5,115). We applied inverse-variance weighted (IVW) regression (fixed- and
random-effects), MR-Egger, and weighted-median estimators (R package
`MendelianRandomization`); proteins with a single lead variant were assessed by the Wald
ratio. Heterogeneity was quantified by Cochran's Q and directional pleiotropy by the
MR-Egger intercept; a distortion test with Bonferroni-corrected studentised residuals and a
global F test (MR-PRESSO-style) was applied to proteins with ≥3 instruments. Primary
p-values were corrected for 8 proteins by Bonferroni and Benjamini–Hochberg procedures.
**AMENDMENT NOTE (2026-11-07, see Addendum 5):** the estimator described here was
amended *after* these results were seen; Methods and Limitations must both disclose
this, and this paragraph must not be labelled "pre-specified" without them.

For colocalisation we used **all** variants within ±1 Mb of each gene's transcription start
site that carried summary statistics for both traits (n = 3,935–5,873 per region; 43,379
variants in total), deliberately avoiding the ascertainment bias that would result from
restricting the analysis to genome-wide-significant pQTL instruments. Variants were matched
by rsID and harmonised for allele direction; palindromic and allele-mismatched variants and
deCODE quality-excluded variants were removed. Because the `coloc` R package could not be
installed in the analysis environment, we reproduced the published `coloc.abf` algorithm
verbatim from its source (Wakefield approximate Bayes factors; `sd.prior` = 0.15·sdY for
the quantitative trait with sdY = 1, and 0.2 for the case-control trait; log-sum-exp
enumeration under a single-causal-variant-per-trait model; priors p1 = p2 = 1e-4,
p12 = 1e-5). We additionally evaluated a prior-sensitivity grid (p1 = p2 ∈ {1e-5, 1e-4,
1e-3}; p12 ∈ {1e-6, 1e-5, 1e-4, 1e-3}).

### A2.2 Results (quotable)

> **AMENDMENT NOTE (2026-11-07):** the numbers below are from the original run and
> remain correct, but the BH-FDR value refers to the historical 8-protein family.
> See Addendum 5 before quoting them in a manuscript.

> Genetically predicted circulating levels of none of the eight evaluable proteins were
> associated with ARDS risk (all IVW or Wald p ≥ 0.116; Bonferroni-adjusted p = 1;
> Benjamini–Hochberg FDR = 0.762). ORs per 1-SD higher protein level ranged from 0.245
> (MMP9, 95% CI 0.042–1.417) to 3.179 (TLR2, 0.163–61.848); all 95% confidence intervals
> included unity. Random-effects IVW, MR-Egger, weighted-median and MR-PRESSO-style
> analyses were concordant: no outliers were detected in ENPP2, HMOX1 or TXNDC5, no
> heterogeneity was evident (minimum Q p = 0.137), and no MR-Egger intercept indicated
> directional pleiotropy (minimum p = 0.053 in HMOX1, based on only three instruments and
> therefore not considered reliable). Instrument strength was adequate throughout
> (minimum clumped F > 10). CD163 could not be evaluated because all 304 harmonised cis
> variants were absent from the 1000 Genomes EUR LD reference panel.

### A2.3 Colocalisation — indeterminate, **not** negative (critical wording)

> Colocalisation posterior probabilities under default priors were PP.H4 = 0.018–0.103,
> with PP.H1 (protein association only) dominating (0.401–0.723). **We do not interpret
> these values as evidence against a shared causal variant.** The summed log approximate
> Bayes factor for ARDS was 8.03–9.58 in every region, essentially equal to log(n)
> (8.28–8.68), the expectation under the global null of no ARDS association; i.e. the
> ARDS GWAS carried no detectable association signal in any of these cis regions. Under a
> prior-sensitivity grid, PP.H4 ranged from 1e-4 to 0.99, confirming that the posterior was
> driven by the prior rather than by the data. Colocalisation is therefore **indeterminate
> rather than negative**, and cannot be resolved without a larger ARDS GWAS. Regional
> variants were not LD-pruned because deCODE's Iceland-specific variants lack coverage in
> the 1000 Genomes EUR reference; this limitation does not affect the conclusion, which is
> driven by the absence of outcome-side signal.

### A2.4 Integrated claim (quotable)

> These null findings are consistent with the a priori power bound (mRnd minimum
> detectable OR 2.11–4.34 for 80% power at α = 0.05 with 716 cases) and reflect outcome
> sample size, not instrument scarcity. We therefore report W0 as an **outcome-limited,
> instrument-adequate** feasibility result: the cis-MR backbone is technically executable,
> but any future test of these protein–ARDS hypotheses requires a substantially larger ARDS
> GWAS. We make no claim of a protective or causal effect, and no claim of excluded
> colocalisation.

### A2.5 Artifacts

`config/decode_mr.R`, `config/decode_coloc_region.py`, `config/decode_coloc_abf.R`;
`layer1/decode_mr_estimates.tsv`, `layer1/decode_mr_primary_summary.tsv`,
`layer1/decode_coloc_regions.tsv`, `layer1/decode_coloc.tsv`,
`layer1/decode_coloc_sensitivity.tsv`. Full numerical tables and audit trail:
`W0_PROBE_RESULTS_2026-11-06.md` §12. Both the coloc ABF and the IVW estimator were
independently recomputed in Python from scratch and matched the R artifacts to machine
precision (maximum absolute PP difference 3.33e-16; IVW identical to six decimals).

---

## Addendum 3 — Increasing information, not changing estimators (2026-11-06)

**Status: exploratory / hypothesis-generating. This addendum does NOT replace Addendum 2's
ARDS conclusions and must never be cited as evidence of an effect on ARDS.**

### Why changing the estimator cannot change the ARDS result

The negative ARDS findings are **uninformative**, not evidence of absence. Across the nine
cis regions the ARDS GWAS showed mean Z² = 0.809–1.446 (global-null expectation 1.0),
maximum |Z| = 2.91–4.44 (expected maximum of n tests under the null 4.21–4.30), and
outcome-side `sum(lABF) − log(n)` = −0.33 to +0.90 (all nine classified
`NO_OUTCOME_SIGNAL`). Wakefield Bayes factors for the eight MR effects were 0.884–1.035
(prior W = 0.2² on the log-OR scale), i.e. **8/8 UNINFORMATIVE**; the 95% CIs excluded
only OR > 1.42–61.85. IVW, MR-Egger, weighted median, MR-PRESSO and a 108-point coloc
prior grid had already been applied (Addendum 2) and were concordant. Because the
information is absent from the 716-case outcome, no re-analysis of these data can
generate a signal; the only legitimate remedy is to increase the information.

**Quotable:** *"The ARDS null findings were uninformative rather than evidence of no
effect: outcome-side regional test statistics were indistinguishable from the global
null, and approximate Bayes factors for the MR effects ranged 0.88–1.04."*

### Information gain from a pre-specified larger-outcome panel

Sample sizes and case counts were verified on 2026-11-06 against the full OpenGWAS
`gwasinfo` metadata (50,066 datasets), not from memory. With the same 19 clumped leads,
the mRnd minimum detectable OR (α=0.05, power=0.80, R²=0.01) fell from **2.23** for
ARDS (716 cases, N=5,115) to **1.26** for sepsis (11,643 cases, N=486,484) and **1.19**
for pneumonia (22,567 cases, N=486,484). Blood-cell endophenotypes had N up to 600,968.

### Pre-specified 14-outcome × 8-gene panel: all tests reported

Fourteen mechanism-related outcomes were fixed before results were seen; all 112 tests
are reported, with a single global BH(112) correction. API coverage was 249/266
lead×outcome cells (93.6%), all harmonised. There were **13 nominal p<0.05 results
versus 5.5 expected under the global null (2.4-fold enrichment)**, with biologically
coherent directions (ENPP2 inversely associated with CRP, GlycA, platelet and white-cell
counts; CXCL8 and MMP9 positively associated with neutrophil/white-cell counts; HMOX1
and TLR2 positively associated with ferritin). **However, no test survived global
BH(112) (minimum q = 0.105479024), and none of the 40 disease-endpoint tests
(sepsis, pneumonia, critical-care sepsis) survived FDR; one of them
(PSME2 × Sepsis_critical_care, p = 0.0430228) was nominally significant.**
*(2026-11-09 erratum: the original sentence read "all 40 disease-endpoint tests
were null". Recomputed from the 112-row `layer1/decode_mr_panel_estimates.tsv`
in `draft/layer1/derived_panel_multiplicity.tsv`; see Addendum 6.)* The Python IVW estimator was independently
recomputed with `MendelianRandomization::mr_ivw` in R and matched to six decimals.

### Replication, with an explicit source-duplication audit

Eight same-trait GWAS from different studies were tested against all eight genes (64
tests, all reported). Six replication p-values were identical to discovery; direct API
comparison showed that OpenGWAS contains **byte-identical re-uploads** of several blood-cell
GWAS (`ieu-b-30` ≡ `ebi-a-GCST90002374`; `ieu-b-34` ≡ `ebi-a-GCST90002351`;
`ieu-b-32` ≡ `ebi-a-GCST90002316`; 100% identical beta/SE). These were reclassified
`DUPLICATE_SOURCE_NOT_A_REPLICATION` and **withdrawn as replication**. Of 12 pre-specified
replication targets, only five had a distinct source, and two replicated nominally:
**ENPP2–platelet count** (discovery p=0.00225; replication p=2.59×10⁻⁷, Q_p=0.273) and
**ENPP2–GlycA** (p=0.00435; replication p=0.00773). ENPP2–CRP did not replicate in a
much smaller, sparsely covered dataset (2 instruments only), and the ferritin
replication had no available instruments.

⚠️ **These GWAS overlap in UK Biobank participants. This is a technical/analytical
replication (different genotyping, imputation and phenotype definitions), NOT an
independent-sample replication.** Recomputed from the `p` column, the minimum
BH(64) is **1.6555584×10⁻⁵** (ENPP2–platelet), i.e. **one** of the 64 tests
survives global FDR. This is still a distinct-source *technical* replication
with UK Biobank overlap, **not** independent-sample replication.
*(2026-11-09 erratum: the original "smallest BH(64) = 0.208, no global FDR
significance" was derived from a rank/index-misaligned `p_BH64` column; the
generating script and the hashed artifact have been repaired. See Addendum 6.)*
Robustness of ENPP2–platelet:
IVW random-effects p=0.051, weighted median p=0.0015, MR-Egger intercept p=0.70
(underpowered with five instruments), discovery Q_p=0.043 (moderate heterogeneity,
two of five Wald ratios reversed), replication Q_p=0.273 (no heterogeneity).

### The positive, hypothesis-generating finding

**Genetically predicted ENPP2 (autotaxin) was consistently inversely associated with
platelet count and the systemic inflammatory marker GlycA in two distinct-source GWAS.**
This is biologically coherent: autotaxin is the secreted lysoPLD that generates
extracellular LPA, which is released by activated platelets, induces IL-8/CXCL8
secretion, increases endothelial permeability and promotes pulmonary oedema
(*Front Med* 2018, doi:10.3389/fmed.2018.00180) — directly relevant to the
perioperative acute lung injury endotype hypothesis. CXCL8/IL-8 is the canonical
neutrophil chemoattractant. By contrast, online verification showed that the **dominant
GWAS locus for serum bilirubin is UGT1A1, not HMOX1** (Chen 2011, PMID 22085899);
the HMOX1 → bilirubin pair must therefore be described as a biochemical hypothesis,
not an established genetic association. **Critically, this MR association must NOT be
upgraded to a molecular causal claim**: in the same ENPP2 region, colocalisation with
platelet count was prior-robustly negative (see below), implying that the MR signal is
more likely due to distinct-but-correlated cis variants, horizontal pleiotropy or a
neighbouring-gene effect than to a single variant acting through ENPP2.

### Colocalisation on large outcomes: indeterminate becomes decidable

Eight pre-specified gene–outcome pairs were analysed over the full ±1 Mb cis regions
(3,496–5,055 two-trait SNPs per pair; no p-value ascertainment) with the verbatim
`coloc.abf` model and a 27-point prior grid. Unlike ARDS, the outcome side now carried
real signal in four pairs (`sum lABF − log n` = +5.36 to +659.0). Three pairs gave
**prior-robust, decidable answers**: CXCL8–neutrophil count (PP.H3 = 0.9993,
PP.H4 = 2.0×10⁻⁵; PP.H4 ≤ 0.019 across all priors), ENPP2–platelet count
(PP.H3 = 1.0000, PP.H4 = 1.1×10⁻⁵; PP.H4 ≤ 0.011) and CD163–monocyte count
(PP.H3 = 0.9964, PP.H4 = 3.5×10⁻⁵; PP.H4 ≤ 0.033). These support **distinct causal
variants (H3), not a shared variant (H4)** — an informative, decidable conclusion
rather than the prior-driven indeterminacy seen with ARDS.

> **[SUPERSEDED-IN-PART — see Addendum 4.]** The sentence above is valid ONLY under
> the single-causal-variant `coloc.abf` model. SuSiE-style multi-signal decomposition
> subsequently identified a credible-set pair in the CXCL8–neutrophil region supporting
> a **shared** variant (PP.H4 = 0.964). Do NOT quote "all three pairs support distinct
> variants" without this qualification.

The other five pairs remained indeterminate: ENPP2–CRP looked decisive under default
priors (PP.H3 = 0.937) but PP.H4 rose to 0.981 across the prior grid (**self-correction:
do not call this "no colocalisation"**); MMP9–neutrophil, HMOX1–ferritin,
HMOX1–bilirubin (only 9.9% API coverage) and PSME2–critical-care sepsis had absent or
weak outcome-side signal. An independent R recomputation of ENPP2–platelet PP.H0..H4
matched the Python artifact (maximum absolute difference 4.49×10⁻⁷).

**Mandatory caveat:** `coloc.abf` assumes a single causal variant per region. These
large blood-trait GWAS regions contain multiple independent signals, which inflates H3;
the correct wording is *"under a single-causal-variant model, colocalisation was not
supported"*, and SuSiE / `coloc.susie` decomposition is required before a definitive
claim (not performed **at the Addendum 3 stage**: the `coloc` package cannot be installed
in this environment). **[UPDATED — see Addendum 4.]** A SuSiE-style decomposition based
on the official `coloc` v5.2.3 source has since been run; it is assumption-dependent
and does NOT constitute an official `coloc.susie` run.
Regional SNPs were not LD-pruned because Iceland-specific variants lack a 1000G EUR
reference panel.

**Quotable:** *"With larger endophenotype GWAS the outcome side carried genuine
association signal, and colocalisation became decidable in three of eight regions;
all three supported distinct rather than shared causal variants, tempering the
causal interpretation of the corresponding MR associations."*

### Hard claim boundaries (must be respected in the manuscript)

1. These are associations with **sepsis / pneumonia / blood–immune endophenotypes**,
   **not** with ARDS. Addendum 2's ARDS conclusions stand unchanged.
2. The outcome panel was fixed before results were seen, but **pair prioritisation was
   informed by the exploratory panel** → label **hypothesis-generating**, never
   confirmatory; all 112 and all 64 tests are reported with correction.
3. Global BH(112) did not cross FDR (min q = 0.105479024), whereas **one**
   BH(64) test does (ENPP2–platelet, q = 1.6555584×10⁻⁵); replication cohorts
   overlap UK Biobank, so this is technical, not independent-sample,
   replication. Report p=2.59×10⁻⁷ **together with** both caveats.
   *(2026-11-09 erratum; see Addendum 6.)*
4. Prohibited phrasings: "identified novel causal ARDS proteins", "independently
   replicated", "colocalisation with ARDS confirmed", "negative ARDS result excluded
   an effect".
5. For the three decidable pairs the answer is **H3 (distinct variants)** *under the
   single-causal-variant model* **[SUPERSEDED-IN-PART for CXCL8 — see Addendum 4]**,
   never "colocalisation confirmed"; for ENPP2–CRP and the four weak-signal pairs the
   answer remains **indeterminate**, never "no colocalisation". Always attach the
   single-causal-variant / SuSiE caveat.

### Artifacts

`config/decode_mr_panel.py`, `config/decode_informativeness.py`,
`config/decode_mr_replication.py`, `config/decode_coloc_panel.py`,
`config/decode_panel_verify.R`; `layer1/decode_mr_panel_associations.tsv`,
`decode_mr_panel_estimates.tsv`, `decode_mr_panel_power.tsv`,
`decode_null_informativeness.tsv`, `decode_outcome_signal_diagnostics.tsv`,
`decode_mr_replication.tsv`, and the `decode_coloc_panel_*.tsv` set.
Full audit trail: `W0_PROBE_RESULTS_2026-11-06.md` §13.

---

## Addendum 4 — Three follow-ups (2026-11-06): SuSiE, non-UKB replication, larger-ARDS trigger

> **Status.** This Addendum is the current inference-level status for the three
> follow-up questions. It **SUPERSEDES IN PART** Addendum 3's blanket statement that
> all three prior-robust decidable pairs support H3. Addendum 2's ARDS conclusions
> (null MR; colocalisation **indeterminate, not negative**) are **unchanged**.
> Every number below traces to a hashed artifact in `layer1/`.

### A4.1 Multi-signal decomposition: the H3 answer is model-dependent

The `coloc` / `susieR` packages could not be installed in this environment (CRAN
index unreachable, no Rtools). We therefore reproduced the published mathematics
from the official `chr1swallace/coloc` tag v5.2.3 sources (`R/susie.R`,
`R/claudia.R`) and `susieR`'s `gaussian_ser_lbf`, using OpenGWAS 1000G EUR LD
matrices. **This is a SuSiE-style / `coloc.susie`-style re-implementation, not an
official `coloc.susie` run.** Five explicit deviations are disclosed in
`W0_PROBE_RESULTS` §14.1 (fixed prior variance instead of EM, `null_weight=0.5`,
no `trim_by_posterior`, no null-column rescaling, external rather than in-sample LD).

> **[UPDATED 2026-11-07 — see A4.6.]** The packages were subsequently installed
> from CRAN Windows binaries and the **CXCL8 × neutrophil count** region was
> re-run with the real `coloc 5.2.3` / `susieR 0.14.2`. The H4 result is
> **confirmed** (official PP.H4 = 0.968 vs 0.964 here).
> **[SECOND UPDATE 2026-11-07 — see A4.7.]** The remaining three regions were
> subsequently verified with the official implementation too, so the "not an
> official run" qualification above is now **historical for all four regions**.
> No conclusion was reversed: ENPP2–platelet was confirmed as H3, and
> ENPP2–CRP / CD163–monocyte remained indeterminate.

**Result.** Two of the four high-signal regions had usable credible sets:
- **CXCL8 × neutrophil count** (p=864 SNPs; 2 pQTL / 9 outcome credible sets):
  at least one credible-set pair supported a **shared** causal variant
  (**PP.H4 = 0.964**, vs 2.0×10⁻⁵ under single-causal `coloc.abf`). The two sets
  genuinely share **`rs72652916`** (pQTL CS1: 4 SNPs, purity 0.846; outcome CS5:
  1 SNP, purity 1.0). Other set pairs in the same region still give PP.H3 ≈ 0.999,
  so the region contains **both distinct and shared signals**. Prior-variance
  sensitivity (0.25× / 4×) gave PP.H4 = 0.966 / 0.958.
- **ENPP2 × platelet count** (p=2,030; 10 / 2 sets) remained H3
  (PP.H3 = 0.999, maximum PP.H4 = 1.6×10⁻⁴) with a multi-signal caveat.
- **ENPP2 × CRP** and **CD163 × monocyte count** were indeterminate (no usable
  credible set on one trait); CD163 additionally has only 13.2–21.6% coverage in
  the 1000G EUR panel because its cis variants are Iceland-specific.

**Independent verification (not circular).** The exact per-SNP log-BF vectors for
all 38 credible-set pairs were written to `layer1/decode_susie_lbf.tsv` and
re-analysed in R using the **official** `combine.abf` / `logsum` / `logdiff`
bodies (`config/coloc_official_combine.R`): maximum |official − Python| over
PP.H0..H4 = **4.94×10⁻¹³**. An initial 4.94×10⁻⁷ discrepancy was traced to the
Python artifact storing PP with only 6 significant digits; raising it to 12 digits
resolved it. This was a disk-rounding artefact, not a formula error, and the
verification threshold was not relaxed.

**Quotable:** *"Under a single-causal-variant model, three of eight regions supported
distinct rather than shared causal variants. A SuSiE-style multi-signal decomposition
qualified this conclusion: in the CXCL8–neutrophil region, one pair of credible sets
sharing rs72652916 supported a shared causal variant (PP.H4 = 0.964), while other
signal pairs in the same region remained distinct. The colocalisation answer in these
multi-signal regions is therefore assumption-dependent rather than uniformly negative."*

**Never write:** "official `coloc.susie` confirmed colocalisation", "all three
prior-robust H3 pairs support distinct variants", or "the ENPP2 MR signal is
colocalisation-supported".

### A4.2 ENPP2 is not replicated in an independent non-UKB cohort

Source composition was verified online. Vuckovic 2020 (563,946 EUR) combines
408,112 UK Biobank with 154,973 BCX participants; Astle 2016 (*Cell*, N=173,480)
is UK Biobank + INTERVAL. Neither is independent of UKB. **Gieger 2011**
(*Nature*, N=66,867, 13-country pre-UKB consortium) is genuinely non-UKB; Biobank
Japan / Sakaue 2021 / Chen 2020 are cross-ancestry (EAS).

A pre-specified panel of **20 GWAS × 13 discovery nominal targets = 34 tests** was
reported in full with global BH correction and an empirical per-SNP source-duplication
audit (0/20 duplicate uploads). Seven tests reached nominal p<0.05, but **all seven
were UKB-containing, unverified-non-UKB, or cross-ancestry** (smallest global
BH q = 2.09×10⁻⁴ for ENPP2 × platelet count in Astle 2016). In the genuinely
independent non-UKB cohort, **ENPP2 × platelet count was not replicated**
(Gieger 2011: 3 instruments, p = 0.950); the two ferritin targets had no instrument
coverage. A direction-consistency defect in the replication script (a no-op
direction check) was corrected by reading `discovery_beta` from the authoritative
panel artifact and requiring concordant sign; all seven nominal hits are
direction-consistent, so **no verdict changed**, but the criterion is now auditable.

**Quotable:** *"The genetically predicted ENPP2–platelet association was nominally
reproduced in UK Biobank-containing and cross-ancestry datasets, but not in a
genuinely independent pre-UKB consortium (Gieger 2011; p = 0.950). We therefore
describe it as a hypothesis-generating association rather than an independently
replicated finding."*

**Never write:** "independently replicated", "replicated in non-UKB cohorts", or
"validated across populations".

### A4.3 No directly usable larger ARDS GWAS; a quantitative re-analysis trigger is in place

> **ERRATUM 2026-11-07.** The original heading and first sentence stated that no larger ARDS case-control GWAS exists. That statement was inaccurate and is corrected below. No statistic, threshold or conclusion is changed; the trigger remains `PENDING`.

Online verification on 2026-11-06, **corrected on 2026-11-07**, establishes that
Guillen-Guio 2025 (`GCST90700332`; 716 cases / 4,399 at-risk controls) is the
largest ARDS case-control GWAS with publicly downloadable full genome-wide summary
statistics. A GWAS with more cases **does exist**: Du 2021 (`GCST012418`;
*Intensive Care Medicine*; PMID 34032881) reports 1,637 cases / 1,970 controls
(1,250/1,583 European; 387/387 African-American). However, the GWAS Catalog holds
only three top SNPs for that study; the paper places iSPAAR genotypes in dbGaP
`phs000631.v1.p1` (controlled access), states that MESSI / African-American
submission is forthcoming, and makes full summary statistics available only on
request to the authors. No full summary statistics are publicly downloadable from
the GWAS Catalog, OpenGWAS, or any other repository, so Du 2021 cannot be fed into
the pre-specified 7-step chain. FinnGen R12 `J10_ARDS` (431 cases), FinnGen DF13
(486 cases) and UK Biobank WGS 2025 (`GCST90473721`; 408 cases) are all smaller;
Suarez-Pajes 2026 is a biomarker-pQTL / whole-exome study. Even if the Du 2021
statistics were obtained, the phenotype (all-cause vs sepsis-associated ARDS),
the case fraction (K≈0.441 vs the K=0.1400 projection used here) and possible
cohort overlap (VALID / GenoSEPSIS vs iSPAAR / MESSI) would require separate
justification, and 1,637 cases is still below the 2,185-case trigger. We
therefore did **not** substitute a different endpoint or invent data. Using the
mRnd binary-outcome formula with instrument strength taken
from `decode_mr_power_mrnd_clumped.tsv` (independent reproduction:
max absolute difference 3.11×10⁻¹⁵), the case counts required for 80% power are
**2,185** (OR ≤ 1.5), **5,852** (OR ≤ 1.3) and **12,885** (OR ≤ 1.2) for the
strongest ENPP2 instrument set (7,918 / 21,206 / 46,694 for the median set).

A single-source-of-truth outcome registry (`config/outcome_registry.py`) now drives
every W0 consumer, so a new GWAS can be activated by editing one config block
(`config/new_ards_outcome.yaml`, `status: READY`) with **no script edits**. A
5/5 passing self-test covers the READY override, hard failure on a missing file
(no silent fallback to the 716-case GWAS), and hard failure on config drift.
Re-running the two upstream scripts after this change reproduced both artifacts
byte-for-byte (`c5801689…`, `d447a19f…`), confirming zero computational side effects.

**Quotable:** *"The 716-case ARDS outcome remains the binding power constraint. We
pre-specified the case counts at which the minimum detectable OR would fall below
1.5, 1.3 and 1.2, and parameterised the full re-analysis chain so that all
conclusions can be returned to the ARDS endpoint when a sufficiently large GWAS
becomes available. Until then, the endophenotype findings are not ARDS findings."*

**Never write:** "no larger ARDS GWAS exists" (a larger one exists but is not
publicly usable), "a larger ARDS GWAS is available / usable", "ARDS conclusions
changed", or any claim that the endophenotype associations demonstrate an ARDS
effect.

### A4.4 Updated hard claim boundaries

1. Addendum 2's ARDS conclusions stand unchanged; all A4.1–A4.2 findings concern
   **sepsis / pneumonia / blood–immune endophenotypes**, not ARDS.
2. The SuSiE result is **assumption-dependent**. For **CXCL8 × neutrophil count**
   it was confirmed by the official `coloc.susie` (A4.6; PP.H4 0.968 vs 0.964,
   difference 0.0042) and the five deviations are now **quantified** for this
   region. **[UPDATED 2026-11-07 — see A4.7]** All four high-signal regions have
   now been run with the official `coloc.susie`; no conclusion was reversed.
   The five deviations remain disclosed, and their numerical effect must be
   quoted **per region**, never extrapolated from CXCL8.
3. "The three decidable pairs all support H3" is **SUPERSEDED-IN-PART**; CXCL8 has
   one shared-signal credible-set pair.
4. ENPP2 is **not independently replicated**; global FDR was not crossed in the
   discovery panel, and replication cohorts overlap or are cross-ancestry.
5. Prohibited phrasings (in addition to Addendum 3's list): "colocalisation
   confirmed" **for ARDS**, "independently replicated ENPP2", "replicated in
   non-UKB cohorts", "no larger ARDS GWAS exists", "a larger ARDS GWAS is publicly usable", "ARDS conclusions changed".
   **[UPDATED 2026-11-07 — see A4.7]** "official `coloc.susie` run" is now
   **permitted for all four high-signal endophenotype regions** (CXCL8–neutrophil,
   ENPP2–platelet, ENPP2–CRP, CD163–monocyte) and for no others; the permitted
   claim is region-specific and must state that only CXCL8 yielded H4 support.
   "Confirmed shared causal variant" is permitted only with the explicit
   qualifier that the same region also contains distinct (H3) signals and that
   the finding concerns neutrophil count, **not ARDS**.

### A4.5 Artifacts

`config/outcome_registry.py`, `outcome_registry_selftest.py`, `new_ards_outcome.yaml`,
`decode_susie_prep.py`, `decode_susie_coloc.py`, `coloc_official_combine.R`,
`decode_susie_verify.R`, `decode_mr_nonukb.py`, `decode_ards_power_forecast.py`;
`layer1/susie_*.npz`, `decode_susie_alignment.tsv`, `decode_susie_signals.tsv`,
`decode_susie_coloc.tsv`, `decode_susie_lbf.tsv`, `decode_susie_summary.tsv`,
`decode_susie_verify.tsv`, `decode_mr_nonukb{,_associations,_source_audit}.tsv`,
`decode_ards_{power_forecast,trigger_thresholds,reanalysis_readiness}.tsv`.
Full audit trail: `W0_PROBE_RESULTS_2026-11-06.md` §14.

### A4.6 Official `coloc` / `susieR` verification (2026-11-07)

The 2026-11-06 blocker was an environment snapshot, not a permanent limitation.
CRAN Windows 4.4 binary zips were reachable (`coloc 5.2.3`, `susieR 0.14.2`, plus
`mixsqp`, `reshape`, `viridis`); Rtools was not needed. They were installed into
the isolated library `C:/Users/Administrator/w0_rlib/lib` (SHA256 5/5 verified,
7/7 functional checks pass, `coloc.abf` smoke test sum(PP.H0..H4) = 1).
Record: `layer1/coloc_susie_env.tsv`. Reproduce with
`config/fetch_coloc_susie_bins.py` then `config/install_coloc_susie.R`.

Two independent checks were run with the **real packages**:

1. `coloc:::combine.abf` recomputed all 38 credible-set pairs from
   `layer1/decode_susie_lbf.tsv`: max |official − python| = **4.94×10⁻¹³**.
2. `coloc.susie` was run on CXCL8 × neutrophil count using the same 864-SNP
   1000G EUR LD matrix. It returned **2 pQTL / 9 outcome credible sets** (identical
   to the re-implementation), 18 CS pairs aligned **18/18** with identical top
   hits, and a maximum **PP.H4 = 0.968145** vs 0.963915 (difference **0.0042**).
   The two best credible sets genuinely share **`rs72652916`** in the official
   run as well. Both `runsusie` fits converged.

**Quotable (CXCL8 only):** *"A multi-signal decomposition using the official
`coloc.susie` implementation (`coloc` 5.2.3 / `susieR` 0.14.2) identified one
credible-set pair supporting a shared causal variant for CXCL8 and neutrophil
count (PP.H4 = 0.968), while other pairs in the same region supported distinct
variants; the finding concerns an immune endophenotype and is not an ARDS
finding."*

**Never write (as of the A4.6 snapshot):** that the official run covered all
four regions; that the five implementation deviations were shown to be
negligible outside CXCL8; that H4 confirms an ARDS effect; or that the external
1000G EUR LD panel is in-sample LD.
**[UPDATED 2026-11-07 — A4.7]** The first item is superseded: the official run
now **does** cover all four high-signal regions. The remaining three items
stand unchanged.

### A4.7 Official `coloc.susie` verification extended to all four regions (2026-11-07)

The three remaining high-signal regions were exported from their existing
`layer1/susie_*.npz` files and re-analysed with the real `coloc 5.2.3` /
`susieR 0.14.2`. The single-region script hard-coded CXCL8, so a genuinely
parameterised batch script (`config/verify_official_coloc_susie_all.R`) was
written; CXCL8 was retained as a **positive control** and reproduced its A4.6
value to **5.55×10⁻¹⁶**. All eight `runsusie` fits converged.

| Region | Official CS (pQTL / outcome) | Max PP.H4 (official / style) | Max PP.H3 (official) | Official verdict |
|---|---|---|---|---|
| CXCL8 × neutrophil count | 2 / 9 | 0.968 / 0.964 | 0.9998 | H4 confirmed (shared `rs72652916`) |
| ENPP2 × platelet count | 10 / 2 | 2.51×10⁻⁴ / 1.64×10⁻⁴ | 0.9998 | H3 confirmed; no H4; no shared SNP in the best pair |
| ENPP2 × CRP | 9 / **0** | not estimable | not estimable | Indeterminate (no outcome credible set) |
| CD163 × monocyte count | **0** / 2 | not estimable | not estimable | Indeterminate (no pQTL credible set) |

No conclusion was reversed (`no_H4_verdict_reversal = TRUE`); 10/10 explicit
gate assertions passed (`layer1/coloc_susie_official_all_gate.tsv`). Across the
38 aligned credible-set pairs the largest |ΔPP.H4| between implementations was
**0.00423** (CXCL8); for ENPP2–platelet it was **8.76×10⁻⁵**.

Two methodological findings must accompany any use of these numbers. First,
the two implementations **do not number credible sets identically**: a fixed
index alignment produced 10/20 mismatched lead labels and five apparently
"disjoint" sets for ENPP2–platelet. One-to-one matching on SNP-set Jaccard
(`layer1/coloc_susie_official_cs_overlap.tsv`) showed 31/35 sets to be the same
signal (12/12 for ENPP2–platelet, eight with Jaccard = 1.0), i.e. index rotation
plus different within-set lead labelling, **not** different signals. Second,
CD163's indeterminate result is driven by **insufficient LD-panel coverage**:
after projection onto the 1000G EUR panel its pQTL-side minimum p value is only
2.07×10⁻⁴ (max |z| = 3.71), consistent with the 13.2% coverage of Icelandic
cis variants. All four LD matrices are blockwise-assembled **near-PSD**
(minimum eigenvalue −9.3×10⁻⁶ to −4.0×10⁻⁵; `layer1/official_susie_ld_diagnostics.tsv`).

**Quotable:** *"Verification with the official `coloc.susie` implementation
across all four high-signal endophenotype regions confirmed one shared-signal
credible-set pair for CXCL8 and neutrophil count (PP.H4 = 0.968), confirmed
distinct rather than shared variants for ENPP2 and platelet count (PP.H3 > 0.999),
and left ENPP2–CRP and CD163–monocyte indeterminate because one trait lacked a
credible set; no ARDS conclusion follows from any of these results."*

**Never write:** that H4 was confirmed outside CXCL8; that the two indeterminate
regions showed "no colocalisation" (they lacked a credible set on one trait, and
for CD163 this reflects external-LD coverage, not evidence of absence); that the
0.0042 CXCL8 difference is a general error bound; that the 1000G EUR panel is
in-sample LD; or that official verification changes any ARDS conclusion.

---

## Addendum 5 — post-hoc amendment to the primary MR estimator (2026-11-07)

**Scope.** Applies to A2.1 (Methods), A2.2 (Results) and to any sentence describing
the analysis as "pre-specified primary analysis". Full rationale, verbatim
before/after clauses and impact assessment: `PROTOCOL_AMENDMENT_2026-11-07.md`.
The pre-amendment protocol is preserved at git tag `v0.1.0-w0`.

**What happened.** The IVW / Wald stratification described in A2.1 did not match the
2026-11-06 PROTOCOL section 4.2, which registered a *single cis-instrument Wald
ratio* as the only primary estimator. The W0 probe measured 19 independent
LD-clumped cis leads across 8 deCODE proteins, invalidating the Sun 2018 premise
("mean <1 instrument per protein") on which that clause was written. On
2026-11-07 section 4.2 was amended **after the results had been seen**:
`n_iv == 1` → Wald ratio; `n_iv >= 3` → fixed-effect IVW; `2 <= n_iv < 3`
(PSME2 only) → `EXPLORATORY_ONLY`, excluded from the primary inferential family.
`mr_min_iv_for_ivw = 3` was **not** lowered. Gate B was tightened first and run
under the old contract to produce a documented FAIL
(`gates/gate_b_precheck_fail_20261107.txt`) before the amendment was applied.

**Required quotable text (put in BOTH Methods and Limitations):**

> The primary estimator was amended on 2026-11-07 after the W0 instrument-count
> probe showed that deCODE yields multiple independent cis leads per protein,
> invalidating the original single-instrument premise. Both the amended IVW
> primary and the strict single-lead Wald ratio are reported; all eight proteins
> remain null under both (minimum p = 0.116), and no significance or causal
> conclusion changes. The pre-amendment protocol is preserved at git tag
> `v0.1.0-w0`. One protein (PSME2, n_iv = 2) is reported as exploratory only.

**How to cite the A2.2 numbers (updated 2026-11-07, third round).** There are
now THREE distinct, explicitly labelled sets of numbers; never mix them.

- **Historical 8-protein family** (original run, still factually correct for that
  run): `p >= 0.116`, **min Bonferroni = 0.93060432531161597** (MMP9),
  `BH-FDR = 0.762`. Label as *historical*. *(2026-11-09 erratum: the original
  "Bonferroni = 1" described the 7 of 8 rows clipped to 1, not the family
  minimum; see Addendum 6 and
  `draft/layer1/derived_family_bonferroni_reconciliation.tsv`.)*
- **Amended 7-protein PRIMARY family** (PSME2 excluded as `EXPLORATORY_ONLY`),
  derived **without re-running any estimate** in
  `layer1/mr_primary_amended_family_correction.tsv` +
  `layer1/mr_primary_amended_family_summary.tsv`, independently verified against
  R `p.adjust` (`config/verify_amended_family_correction.R`, 14/14 PASS, max
  absolute difference 1.11e-16): min p = **0.116326** (MMP9), min BH q =
  **0.761547819140777**, min Bonferroni = **0.814278784647664** (MMP9). The BH q
  is **numerically identical** to the historical 0.762 because BH step-up takes a
  reverse cumulative minimum and the largest p (TXNDC5) remains in the family;
  this is a coincidence, **not** permission to quote the historical derivation.
  Bonferroni genuinely changes (0.930604 → 0.814279). All 7 remain null; no
  p or q < 0.05.
- **Parallel strict single-lead Wald sensitivity track** (NOT the primary
  family): 8/8 null, min p = 0.116326, min BH q = 0.624339 for the 8-protein
  run; restricted to the same amended 7-protein family its min BH q =
  **0.631805** and min Bonferroni = **0.814279**. Both tracks must be reported;
  neither may silently replace the other.

**Disclose the sensitivity.** Under the strict single-lead rule HMOX1 changes
direction (OR 0.789 under IVW → 2.081 under the strongest single lead). This is
not a significance change but must not be hidden; PROTOCOL 4.2 never specified how
to choose one lead when several exist, and the exposure-side strongest-lead rule
used for the comparison is a temporary outcome-blind sensitivity rule.

**Forbidden before both disclosures are in place:** "pre-specified primary
analysis" / "as pre-registered" describing the estimator; calling the amendment
prospective; reporting only one of the two tracks; writing that the amendment
changed any ARDS conclusion; describing INDETERMINATE coloc as "no colocalisation".

**Third-round closure (2026-11-07): both recorded gaps are now closed.**
(1) The amended 7-protein family correction was derived reproducibly (above) and
verified independently in R; no MR estimate was re-run. (2) The 112-row mechanism
panel `note` column was corrected **in place** by
`config/materialize_panel_method_labels.py`: 70 labels changed (55 single-IV Wald,
15 `n_iv = 2` exploratory, 39 multi-IV `IVW_fixed`, 3 `NO_HARMONISED_IV`
unchanged), **0 non-note cells changed** (byte-level cross-check against tag
`v0.2.0-protocol-amendment` PASS; audit in
`layer1/decode_mr_panel_note_correction_audit.tsv` + `_summary.tsv`). No live
OpenGWAS JWT and no re-fetch were needed, because each row already carries its
own harmonised `n_iv`; a full generator re-run would have replaced 112 hashed
estimates and was deliberately avoided. Neither closure changes any p value,
effect size, significance verdict or ARDS conclusion.

---

## Addendum 6 — 2026-11-09 numeric errata (append-only)

**Trigger.** While materialising document-derived manuscript numbers into
reproducible artifacts, three claims in earlier addenda / probe reports were
found not to match the authoritative TSVs. Per the 2026-09-27 discipline, the
upstream generator was audited line by line, the hashed artifact was repaired,
and every downstream consumer was scanned and corrected. Nothing here changes
any MR estimate, effect size, coloc posterior, Layer 2 result, threshold or
ARDS conclusion. The four in-place corrections above carry dated notes quoting
the superseded original wording.

| # | Superseded statement | Correct value / source | Upstream cause |
|---|---|---|---|
| 1 | Historical 8-protein family `Bonferroni = 1` (Addendum 5 A2.2) | min Bonferroni = **0.93060432531161597** (MMP9); 7 of 8 rows are clipped to 1 — `layer1/mr_primary_amended_family_summary.tsv` `min_bonferroni_historical`; `draft/layer1/derived_family_bonferroni_reconciliation.tsv` | Documentation took a *row* value as the *family* minimum; the same document A2.2/L803 already said "0.930604 → 0.814279". |
| 2 | "all 40 disease-endpoint tests were null" | 40 DISEASE rows, **1** nominal p<0.05 (PSME2 × Sepsis_critical_care, p = 0.0430228), **0** FDR survivors; global BH(112) min q = **0.105479024** — `layer1/decode_mr_panel_estimates.tsv` (112 rows), `draft/layer1/derived_panel_multiplicity.tsv` | "Null" was used for "no FDR survival" without saying so. |
| 3 | "smallest BH(64) = 0.208, no global FDR significance" | min BH(64) = **1.6555584×10⁻⁵** for ENPP2–Platelet_repl (p = 2.58681×10⁻⁷), **1** FDR survivor among 55 tested / 64 family — `layer1/decode_mr_replication.tsv` `p` → `p_BH64` | **Code bug**: `config/decode_mr_replication.py` stored `bh[]` by original row index but wrote `bh[j]` by rank, misaligning **40/55** q-values. |

**Repair of #3 (executed 2026-11-09).** `config/decode_mr_replication.py` now
writes `bh[i]` by original index. `config/repair_replication_bh64.py`
recomputed BH step-up with m = 64 from the existing `p` column and replaced
**only** the `p_BH64` cells of `layer1/decode_mr_replication.tsv`; a byte-level
diff against `HEAD` confirms that no other column changed (β, SE, p, effect,
CI, Q, verdict, source_status all verbatim), CRLF and column order preserved.
No MR was re-run and no network/JWT was used. R `p.adjust(p, "BH", n=64)`
independently reproduces the repaired column (8/8 checks PASS; max absolute
difference 4.8×10⁻⁷, entirely from the artifact's six-significant-digit
`%.6g` formatting, max relative difference 1.68×10⁻⁶). Pre-repair state is
preserved at `C:\Users\Administrator\w0_replication_bh64_backup_20261109\`,
`draft/layer1/*_PREREPAIR_20261109.tsv`, and in git history. Per-row audit:
`layer1/replication_bh64_repair_audit.tsv`.

**Interpretation boundary for #3.** The single FDR survivor is a
`DISTINCT_SOURCE_TECHNICAL_REPLICATION` in cohorts that **overlap UK Biobank**.
It is *not* independent-sample replication; the genuinely non-UKB ENPP2
attempt remains `p = 0.949776, NOT_replicated`
(`layer1/decode_mr_nonukb.tsv`). It must never be written as
"independently replicated ENPP2" or as ARDS causal evidence. It also does not
rescue the 112-test panel: no panel test survives BH(112).

**Downstream consumers corrected in this round.** This file (A2.2, A3, §13.6
analogue, Addendum 5), `W0_PROBE_RESULTS_2026-11-06.md` §13.3 / §13.6,
`shared-cxcl8-genetic-signals-model-dependent_outline_v0.1.md` §5.2 / §5.4 /
§9, `PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md` §7, `ROADMAP.md` §7.8 / §7.10,
the manuscript draft body and its numeric audit trail, and the derived-number
generators/verifiers. A grep for the superseded fingerprints was re-run after
the edits; remaining occurrences are confined to explicitly labelled
historical / errata statements.



