# PROTOCOL Amendment 2 (DRAFT) — 2026-11-08
## Re-registration of the primary research question for the A-route manuscript

> **STATUS: CONFIRMED AND IN FORCE — 2026-11-08.**
> **POST-HOC AMENDMENT #2, written after every analysis in this project had been
> completed and inspected.** The user directed the recorded closure chain
> (merge §2 into `PROTOCOL.md` §1 → register both files in `make_manifest.sh`
> CORE → re-seal MANIFEST / Gates → git commit + annotated tag) to be executed
> on 2026-11-08; that direction constitutes the confirmation. §2 is now merged
> into `PROTOCOL.md` §1 as **v1.2**; `config/central_config.yaml` remains
> unchanged; **no analysis was re-run**. This file and the manuscript outline
> are registered in MANIFEST. The immediately preceding protocol state is
> preserved at git tag `v0.2.1-family-correction-panel-labels`.
>
> The `_DRAFT` suffix in this filename is retained as a **provenance marker** of
> its drafting origin and does NOT mean the amendment is unenforced.

---

## 0. Scope and provenance

| Item | State |
|---|---|
| Supersedes | **Nothing numerically.** Only the designation of which research question is *primary* (PROTOCOL §1.1–§1.3). |
| Builds on | `PROTOCOL_AMENDMENT_2026-11-07.md` (post-hoc amendment #1: primary MR estimator). Both amendments must be disclosed. |
| Preserved verbatim | pre-amendment protocol at git tag `v0.1.0-w0`; post-amendment-#1 state at `v0.2.0-protocol-amendment`; current full state at `v0.2.1-family-correction-panel-labels`. |
| NOT changed | any β/SE/p/CI/OR, any coloc PP, any Jaccard, any permutation result, `mr_min_iv_for_ivw = 3`, `coloc_pp_h4 = 0.70`, the 112-test panel, the 7-protein PRIMARY family, Gate B/C/E logic, `new_ards_outcome.yaml` (`PENDING`), Layer 3 (`LOCKED`). |
| Author | Yongxin Yang (single author; ORCID 0009-0004-9698-6552). No postgraduate degree suffix in any byline or submission form. |

---

## 1. Why this amendment is being proposed

The registered primary question (PROTOCOL §1.1) was: *are CPB-ARDS and OLV lung
injury two mechanistically separable endotypes?* That question became
**unanswerable at the registered claim level** before any manuscript existed:

1. **G0 Go/No-Go = No-Go (2026-11-06)** — no downloadable human OLV paired
   transcriptome; H1 was already demoted to hypothesis-generating (§1.2, §5.5).
2. **Six non-comparable dimensions** (species / tissue / cell composition /
   platform / age / timepoint) between the two Layer 2 arms; the pre-registered
   timepoint-matched sensitivity reduced the Jaccard from **0.265928 to
   0.0741325** (`layer2/overlap_permutation.tsv`).
3. **Layer 1 has zero discriminating power for that question by design**
   (PROTOCOL §2: one shared generic-ARDS outcome for both arms).
4. **The ARDS endpoint is underpowered**: 716 cases / 4,399 controls (K = 0.139980),
   minimum detectable OR **1.894674** at the BEST_ENPP2 R² = 0.01862801
   (`layer1/decode_ards_power_forecast.tsv`); 8/8 proteins null, 9/9 ARDS coloc
   INDETERMINATE. A manuscript whose *primary* question is the registered one
   can therefore only report a null — but the analyses did produce four classes of
   **quantitative, reproducible, reportable findings** (§2.2).

Keeping the old question as "primary" while headlining those findings would be
**HARKing by omission**. Re-registering the question explicitly, with the
post-hoc status disclosed in both Methods and Limitations, is the only honest
route that does not require new data.

---

## 2. Proposed amended text for PROTOCOL §1

### 2.1 §1.1 Research question — before / after

**Before (v1.1):**
> 围术期急性肺损伤（perioperative ALI / post-CPB ARDS 与 OLV 肺损伤）是否为两种机制可分的 endotype？

**After (proposed, effective only on confirmation):**
> **Primary question (methodological / genetic-architecture, NOT a clinical or
> ARDS-causal question):** In perioperative-ALI-relevant inflammatory loci, do
> colocalisation conclusions depend on the single-causal-variant assumption, and
> what is the evidentiary grade of the resulting endophenotype signals once
> public-database duplication and cross-arm transcriptomic confounding are
> accounted for? The CXCL8–neutrophil-count region is used as the worked example.
>
> **Secondary questions:** (i) what fraction of apparent "replication" in a public
> GWAS resource is attributable to byte-identical re-uploads; (ii) how large is
> the two-arm pathway overlap under a pre-registered permutation null, and how
> analysis-choice-dependent is it; (iii) what effect size the current ARDS GWAS
> can and cannot detect.

### 2.2 §1.2 / §1.3 — re-labelling of the evidence tiers (no new tests)

| Tier | Content | Permitted claim level | Source artifact |
|---|---|---|---|
| **PRIMARY (re-registered, post-hoc)** | Official `coloc.susie` verdicts in all 4 high-signal regions; the shared credible-set pair at CXCL8 × Neutrophil_count | model-dependent genetic-architecture finding; **hypothesis-generating**, not ARDS causality | `layer1/coloc_susie_official_all_regions.tsv`, `_all_pairs.tsv`, `_all_cs.tsv` |
| **SECONDARY 1** | OpenGWAS byte-identical re-upload audit; withdrawal of pseudo-replication | resource-quality / methodological finding | `W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` A3; `W0_PROBE_RESULTS_2026-11-06.md` §13.3; `layer1/decode_mr_replication.tsv` |
| **SECONDARY 2** | Two-arm GO-BP Jaccard + 10,000 permutations + 3 executed / 2 non-executable sensitivities | hypothesis-generating, explicitly analysis-choice-dependent | `layer2/overlap_permutation.tsv` |
| **SECONDARY 3 (power boundary)** | 8-protein ARDS MR (7 PRIMARY + 1 EXPLORATORY_ONLY), amended-family correction, strict-Wald parallel track, coloc INDETERMINATE, mRnd trigger thresholds | **underpowered null**, explicitly NOT "no effect" | `layer1/mr_pqtl_ards.tsv`, `mr_primary_amended_family_summary.tsv`, `coloc_eqtl_ards.tsv`, `decode_ards_trigger_thresholds.tsv` |
| **EXPLORATORY, reported in full** | 112-test 14-outcome × 8-gene panel, 64-test replication panel, ENPP2 non-UKB replication failure, FinnGen sensitivity | nominal signals only; no FDR survival | `layer1/decode_mr_panel_estimates.tsv`, `decode_mr_nonukb.tsv`, `decode_mr_replication.tsv` |

**Hard rule:** re-labelling does **not** authorise deleting or de-emphasising any
null result. All 112 panel tests, all 64 replication tests, all 8 primary MR
rows, all 9 ARDS coloc rows, both estimator tracks, and all 5 Layer 2 sensitivity
rows remain reported with their corrections.

### 2.3 §1.4 "不做的事" — additions (proposed)

- 不把主要科学问题写成「验证两种 endotype」或「蛋白→ARDS 因果」。
- 不因重新登记而追加任何新的结局、估计量、区域或检验；不做事后结局挑选。
- 不把 CXCL8 共定位称为 "confirmed shared causal variant" 而不附「同区域亦含 H3 信号、且终点是中性粒细胞计数而非 ARDS」的限定语。

---

## 3. Why this is not HARKing — and what it still costs

**Safeguards (all verifiable):**

1. Every analysis used as a headline finding was **pre-specified before its own
   results were seen**: the 14-outcome × 8-gene panel (PROTOCOL §4 / Addendum 3),
   the four-region official `coloc.susie` verification (Addendum 4 / A4.7), and
   the Jaccard + 10,000-permutation test (PROTOCOL §5.5, seed 20261107).
2. This amendment changes **which question is called primary**, not a single
   number, threshold, estimator, region, or p-value. No analysis is re-run.
3. The global correction families are unchanged: BH(112) for the panel,
   BH/Bonferroni over the **7-protein PRIMARY family**, BH(64) for replication.
   The panel's minimum global q = **0.1055** did not cross FDR and must be stated.
4. The CXCL8 Bayesian evidence is **not** a frequentist test and is therefore not
   "rescued" by the panel's FDR failure — but it is also not exempt from being
   labelled model-dependent and post-hoc at the question level.
5. Independent recomputation already exists for the numerical claims
   (`config/verify_amended_family_correction.R` 14/14 PASS, max diff 1.11e-16;
   official `coloc 5.2.3 / susieR 0.14.2 / coloc.susie` 4/4 regions).

**Cost (non-negotiable):** because the reformulation happened **after all results
were known**, the manuscript is a **hypothesis-generating / methodological**
paper. It may not use "pre-specified primary analysis", "confirmatory",
"validated", "prospective", or "independent confirmation". A confirmatory claim
would require a prospectively registered protocol on independent data.

### 3.1 Mandatory disclosure — exact English text for BOTH Methods and Limitations

> **Methods:** The primary research question was reformulated on 2026-11-08,
> after all analyses had been completed, because the originally registered
> endotype-separation question was rendered untestable at the registered claim
> level by the absence of human OLV paired transcriptomes, six-dimensional
> cross-arm non-comparability, and an ARDS GWAS limited to 716 cases. The
> reformulation changed only which question was designated primary; no estimate,
> threshold, region, or test was added, removed, or re-run, and all pre-specified
> results — including all null results — are reported with their original
> multiplicity corrections.
>
> **Limitations:** The reformulated primary question is post hoc. Consequently
> all findings, including the CXCL8–neutrophil shared-signal credible-set pair,
> are hypothesis-generating and model-dependent, and no confirmatory or
> ARDS-causal inference is made. An earlier post-hoc amendment (2026-11-07)
> changed the primary MR estimator after the W0 instrument-count probe; both
> estimator tracks are reported and all eight proteins remain null under both.

Without **both** paragraphs, the phrase "pre-specified primary analysis" remains
prohibited (inheritance from `PROTOCOL_AMENDMENT_2026-11-07.md` §7 / Addendum 5).

---

## 4. Claim boundaries (inheritance + additions)

**Permitted:** "official `coloc.susie` run" for exactly the four high-signal
endophenotype regions (CXCL8–Neutrophil, ENPP2–Platelet, ENPP2–CRP,
CD163–Monocyte); "PP.H4 = 0.968145 for one shared credible-set pair containing
rs72652916"; "model-dependent colocalisation"; "byte-identical re-uploads
withdrawn as replication"; "underpowered null"; "hypothesis-generating";
"p ≤ 1e-4" for the permutation test.

**Prohibited (cumulative with Addendum 3/A4.4/Addendum 5):**
- ARDS 因果 / "protein causes ARDS" / "ARDS conclusions changed";
- "no colocalisation" for INDETERMINATE ARDS coloc;
- "two endotypes validated / 三层闭环互证 / 验证两种 endotype";
- "independently replicated ENPP2" / "replicated in non-UKB cohorts"
  (non-UKB Gieger2011 p = 0.949776, `NOT_replicated`);
- "no larger ARDS GWAS exists" / "a larger ARDS GWAS is publicly usable"
  (correct: no **directly usable, public full-summary-statistics** larger GWAS;
  Du 2021 `GCST012418` has 1,637 cases but no public full stats);
- "pre-specified primary analysis" before both disclosures;
- "available on request", "reproducible via repository" before a named remote
  repository URL + version tag + real Zenodo DOI exist;
- quoting the permutation p as an exact value or as strong evidence;
- any IF / JCR quartile / SCI status / CiteScore stated from memory.

---

## 5. Compatibility with the existing gate and audit chain

| Check | Effect of this DRAFT |
|---|---|
| `scripts/make_manifest.sh` | **No change.** Its `CORE` array is an explicit list; these two new `.md` drafts are not listed, so MANIFEST stays at 168 rows. |
| Gate E (`gates/gate_e_repro.R`) | **No re-run needed.** 168/168 SHA-256 matches remain valid because no hashed file was touched. |
| Gate B / Gate C | Unaffected; `central_config.yaml` (hashed in MANIFEST) was deliberately NOT edited. |
| `.gitignore` | Deliberately NOT edited (it is hashed in MANIFEST). The drafts therefore appear as **untracked** files in `git status` — expected and intentional. |
| ARDS 7-step chain | `config/new_ards_outcome.yaml` stays `PENDING`; trigger thresholds 2,185 / 5,852 / 12,885 cases unchanged. |
| Layer 3 | stays `LOCKED` (`credentialed-active` hard gate). |

**On confirmation, the mandatory closure sequence is:**
1. merge §2 text into `PROTOCOL.md` §1 (bump version row in §0), add both files to
   `scripts/make_manifest.sh` `CORE`, and append a dated section to `ROADMAP.md` §7;
2. `bash scripts/make_manifest.sh` → `Rscript gates/gate_e_repro.R` (expect 170 rows
   and all PASS); re-run Gate B/C to confirm no regression;
3. git commit + annotated tag; only then may the manuscript's Methods cite the
   amendment as "registered".

---

## 6. Layer 3 / 2026-11-20 decision rule (unchanged from PROTOCOL §5.5)

`MIMIC-IV_CREDENTIALING.md` §13: credentialing submitted 2026-11-06, **S3 under
review**, official review window 1–2 weeks, *estimated* result ~2026-11-20 — an
estimate, not a guarantee. S4 (DUA) and S5 (BigQuery; billing project still
`UNSET` in `central_config.yaml`) remain outstanding; PROTOCOL §9 allows 2–3
weeks after access. MIMIC data are **zero-retention**: never sent to any cloud
LLM; only SQL / local scripts executed by the user in the controlled environment.

| 2026-11-20 outcome | Action |
|---|---|
| Approved **and** G2 met (DUA + BigQuery + sufficient P/F coverage) | Start Layer 3 under the existing pre-specified §6 plan; **hold the A-route manuscript from submission** and merge into one three-layer paper. Layer 3 must be registered before its analysis begins. |
| Refused / delayed / G2 No-Go / G3 No-Go | Execute the §5.5 downgrade; submit the A-route manuscript as-is; MIMIC appears only in Limitations as unavailable controlled data. |

**If the A-route manuscript is submitted first and MIMIC results arrive later,
they may NOT be inserted as pre-specified results.** They must either be a
revision analysis explicitly labelled post hoc, or a separate paper with a
distinct research question (not salami slicing of the same hypothesis).

*Collision to manage on 2026-11-20: the same date is the OpenGWAS JWT expiry
(`ROADMAP.md:188`); token re-issue requires the user's own browser login.*

---

## 7. Multiplicity and numeric provenance (do not mix the three sets)

| Set | n | min p | min BH q | min Bonferroni | Artifact |
|---|---|---|---|---|---|
| Historical 8-protein family | 8 | 0.116326 | 0.761548 | 0.930604 | `layer1/mr_pqtl_ards.tsv` (historical columns) |
| **Amended 7-protein PRIMARY family** | **7** | **0.116326** (MMP9) | **0.76154781914077696** | **0.814278784647664** | `layer1/mr_primary_amended_family_summary.tsv` |
| Strict single-lead Wald sensitivity, restricted to the same 7 | 7 | 0.116326 | 0.631805350261021 | 0.814278784647661 | `layer1/mr_primary_amended_family_summary.tsv` |

PSME2 (`n_iv = 2`) is `EXPLORATORY_ONLY` and excluded from both 7-protein families.
The primary-track BH q being numerically identical to the historical value is a
BH step-up coincidence, **not** permission to cite the historical derivation.
Panel: 13 nominal p<0.05 of 109 tests with instruments (expected 5.45, 2.3853×),
global BH(112) min q = **0.105479024**, Bonferroni min = 0.105479024
(coincidence), **0** FDR survivors; of 40 disease-endpoint tests, **1** nominal
hit (PSME2 × Sepsis_critical_care, p = 0.0430228) and **0** FDR survivors.
Replication: min BH(64) = **1.6555584×10⁻⁵**, **1** FDR survivor
(ENPP2–Platelet_repl), a UK Biobank-overlapping distinct-source *technical*
replication, not independent-sample replication.
*(2026-11-09 erratum: original text said "40 disease-endpoint tests null";
earlier documents said "min BH(64) = 0.208, no survival". See Addendum 6.)*

**Numeric-provenance warning — RESOLVED 2026-11-09.**
`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 5 had described the historical
8-protein family as "Bonferroni = 1", whereas
`layer1/mr_primary_amended_family_summary.tsv` derives
`min_bonferroni_historical = 0.93060432531161597`. The artifact value is
authoritative: 7 of the 8 Bonferroni rows are clipped to 1 and Addendum 5
mistook that row value for the family minimum. The erratum is applied in
Addendum 5 and recorded in Addendum 6; do not quote "1" as the family minimum.
This does not affect any amended (7-protein) value. The panel, replication and
family numbers are now all materialised in `draft/layer1/derived_*.tsv` with an
independent R check (8/8 PASS); the `p_BH64` rank/index bug found during that
work was repaired in `config/decode_mr_replication.py` and in the hashed
artifact without re-running any MR.

---

## 8. Delivery red lines carried into the manuscript

- Single author: **Yongxin Yang** — no MD / PhD / MS suffix; B.M. only if a system
  demands a degree; ORCID 0009-0004-9698-6552;
  The Second Affiliated Hospital of Fujian University of Traditional Chinese
  Medicine, Fuzhou, Fujian 350003, China; 960856791@qq.com.
- Research GitHub account: `yyx-4113` (never cite `yongxinyang`).
- Data availability must name a **real** repository URL + version tag + MANIFEST
  checksum; `CITATION.cff` `repository-code` is still `planned`; no
  "available on request".
- No IRB of this institution: public summary GWAS and de-identified public data
  only; disclose transparently (PROTOCOL §10).
- Target journal: **TBD**. Before recommending any journal, verify live SCIE
  indexing, latest JIF / quartile, word limit and formatting; none of those
  values appear in this amendment.
- Gate D (similarity + competitor de-duplication) not yet executed.

---

## 9. Status of this amendment

> **The table below is the drafting-time snapshot (morning of 2026-11-08), kept
> verbatim as history.** The confirmed closure results are recorded in
> `ROADMAP.md` §7.8, in the git commit, and at annotated tag
> `v0.3.0-a-route-re-registration`. Do not read this table as the current state.

| Step | Status |
|---|---|
| Draft text (§0–§8) | ✅ written 2026-11-08 |
| User confirmation of the re-registration | ⏳ **PENDING — required before anything is effective** |
| Merge into `PROTOCOL.md` / `ROADMAP.md` / `make_manifest.sh` | ⛔ not done (would invalidate MANIFEST) |
| MANIFEST + Gate E re-seal, git tag | ⛔ not done |
| Any analysis re-run | ⛔ not done, and not required |

> This document is now an **in-force post-hoc amendment**. It changes only the
> designation of the primary research question; no estimate, threshold, region,
> test, or claim about ARDS causality was altered. The companion file
> `shared-cxcl8-genetic-signals-model-dependent_outline_v0.1.md` remains a
> manuscript **outline**, not a manuscript. Execution evidence: `ROADMAP.md`
> §7.8 + annotated tag `v0.3.0-a-route-re-registration`.
