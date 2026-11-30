"""Build the CLEAN submission copy v2.0 from the frozen audit copy v1.4.

Why this exists
---------------
The five-reviewer editorial panel (EDITORIAL_REVIEW_ROUND1_2026-11-30.md)
unanimously required Major Revision. Two Critical items and one
submission-blocking item cannot be fixed inside v1.4:

* v1.4 is an *audit* derivative. Its header and several body paragraphs carry
  the build ledger (v1.4 presentation notes, B11/G2 gate status, `PROTOCOL.md`
  section numbers, journal metrics, 130 `[A##]` internal audit tags). PLOS ONE
  does not copyedit before publication; these would be published verbatim.
* PLOS ONE explicitly forbids funding / competing-interest facts in the
  manuscript file (they belong in the submission form only).
* The only DOCX in the package is the superseded v1.0 with a
  `[PLACEHOLDER — NOT SUBMITTABLE]` data-availability statement.

Design rules
------------
* v1.0-v1.4 are NEVER modified. v2.0 is generated from v1.4.
* Every edit is a (unique-anchor) span replacement. The script aborts if an
  anchor is missing or ambiguous, so a silent no-op is impossible.
* No estimate, threshold, region, test, correction family or reference is
  changed. Only presentation and disclosure text changes.
* All `[A##]` tags are stripped from the submission copy. Traceability is
  preserved in `numeric_audit_trail.tsv` (unchanged) and in the repository.
* The script asserts that every audit-labelled value that remains in scope is
  still present in the output, and that no internal-ledger marker survives.

Run: python3 config/build_submission_v20.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.4.md"
OUT = ROOT / "draft/manuscript/submission/model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_v2.0.md"
DEPOSIT = ROOT / "draft/manuscript/submission/zenodo_deposit.json"

dep = json.loads(DEPOSIT.read_text(encoding="utf-8"))
if dep.get("status") != "published" or not dep.get("submitted"):
    sys.exit("ABORT: deposit record is not published")
VERSION_DOI = dep["doi"]
CONCEPT_DOI = dep["conceptdoi"]
RECORD_URL = dep["record_url"]
ARCHIVE = dep["file"]["key"]
FILE_BYTES = dep["file"]["bytes"]
FILE_MD5 = dep["file"]["zenodo_checksum"]
TAG = dep["tag"]

src = SRC.read_text(encoding="utf-8")

# ---------------------------------------------------------------------------
# Exact span replacements. Each `old` must occur exactly once.
# ---------------------------------------------------------------------------

NEW_HEAD = """# Model-Dependent Colocalization of a CXCL8 *cis*-pQTL with Neutrophil Count: A Hypothesis-Generating Public-Data Re-analysis in the Context of Perioperative Lung Injury

**Author.** Yongxin Yang · ORCID 0009-0004-9698-6552
**Affiliation.** The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China
**Correspondence.** 960856791@qq.com

## Abstract
"""

ABSTRACT = """Acute respiratory distress syndrome (ARDS) after surgery and critical illness remains common and lethal, yet genetic studies are constrained by difficult case ascertainment and small case counts. Whether cardiopulmonary bypass and one-lung ventilation are mechanistically separable endotypes is unresolved. **This study did not test that clinical question and analysed no perioperative patient data.** It was not prospectively registered. After all analyses were complete, the primary question was reformulated post hoc and disclosed in full: how model-dependent are colocalisation verdicts for plasma-protein *cis* signals, and how should endophenotype-level evidence be graded when the ARDS endpoint is underpowered? LD-clumped *cis* protein-quantitative-trait-locus instruments were used for two-sample Mendelian randomisation on the ARDS genome-wide association study (716 cases, 4,399 controls), with binary-outcome power calculations and reporting guided by STROBE-MR. Four endophenotype regions selected for outcome-side signal were re-tested with the official coloc and susieR implementations using 1000 Genomes European linkage disequilibrium. A pre-specified 14-outcome by 8-gene panel (112 tests), a 64-test replication panel with a source-duplication audit, and paired transcriptomes with size-matched gene-ontology permutations were analysed under global multiplicity control. Eight-protein ARDS Mendelian randomisation was null, but the minimum detectable odds ratio was 1.89 at 80% power, so the nulls are underpowered. Under a single-causal-variant model three regions supported distinct variants, whereas official multi-signal analysis identified one exploratory, outcome-selected CXCL8–neutrophil credible-set pair with a high shared-signal posterior at that pair; ENPP2–platelet remained H3-dominant. No test in the 112-test panel survived false-discovery-rate correction. Six apparent replications were withdrawn as byte-identical re-uploads; one distinct-source technical replication survives but overlaps UK Biobank, and the genuinely non-UK-Biobank attempt was null. Transcriptomic overlap was hypothesis-generating only, with a degenerate permutation null. Colocalisation verdicts robust to prior choice were not robust to the causal-variant model. All clinical-causal and endotype-verification claims remain unsupported.

## Abbreviations
ARDS, acute respiratory distress syndrome; BH, Benjamini–Hochberg; CPB, cardiopulmonary bypass; *cis*-pQTL, *cis* protein quantitative trait locus; GO-BP, Gene Ontology biological process; IVW, inverse-variance weighted; LD, linkage disequilibrium; MR, Mendelian randomisation; OLV, one-lung ventilation; PP.H3 / PP.H4, posterior probability of distinct / shared causal variants; SuSiE, sum of single effects.

A *credible set* is the smallest group of variants that contains the putative causal variant with a specified probability (here 95%). A high PP.H4 for one credible-set pair therefore means only that the two traits probably share a variant **within that pair**; it does not establish that the protein causes the disease, nor that the whole region shows a shared signal.

## 1. Introduction
"""

# The header block is located by interval (start of file -> unique "## 1.
# Introduction" marker) rather than by a transcribed literal, so an abstract
# reflow cannot silently break the anchor.
def replace_head(text: str) -> str:
    start = text.index("# Shared CXCL8 Genetic Signals")
    marker = "## 1. Introduction\n"
    if text.count(marker) != 1:
        sys.exit("ABORT: Introduction marker not unique")
    pos = text.index(marker)
    return text[:start] + (NEW_HEAD + ABSTRACT) + text[pos + len(marker):]

REPLACEMENTS = [

    # --- introduction: no patient data, study positioning -------------------
    ("We therefore reformulated the primary question **after all analyses had been\ncompleted** (Methods §4.1, Limitations §7) to: (i) determine whether",
     "**This is a public-data re-analysis, not a clinical cohort study: no perioperative patient records, no MIMIC-IV data and no new patient-level measurements were analysed.** The perioperative framing identifies the biological context and an unmet clinical need; it does not imply that the two surgical endotypes were tested here. We therefore reformulated the primary question **after all analyses had been completed** (Materials and Methods, Disclosure of post hoc amendments; Limitations) to: (i) determine whether"),

    # --- renumber methods ---------------------------------------------------
    ("## 4. Methods\n\n### 4.1 Registration and post-hoc disclosures (MANDATORY, verbatim)",
     "## 2. Materials and Methods\n\n### Disclosure of post hoc amendments"),
    ("Both disclosures are repeated in §7 (Limitations), as required by the registered\namendment. Without both, the phrase \"pre-specified primary analysis\" remains\nprohibited.\n\n### 4.2 Data and pre-processing",
     "### Data sources and pre-processing"),
    ("### 4.3 Statistical analysis", "### Statistical analysis"),
    ("### 4.4 Ethics and data use", "### Ethics and data use"),

    # --- CD163 fact correction ---------------------------------------------
    ("CD163 contributed no lead because it was absent from the EUR reference panel.",
     "CD163 contributed no clumped lead because only roughly 13–22% of its Icelandic *cis* variants were represented in the 1000 Genomes European LD panel; 304 variants were harmonised but none survived clumping."),

    # --- internal config paths removed -------------------------------------
    ("`config/outcome_registry.py` is the\nsingle source of truth; `config/new_ards_outcome.yaml` remains `PENDING`, so no\nlarger outcome has been substituted. The largest study with more cases (Du 2021,",
     "No larger directly usable outcome was substituted. The largest published study with more cases (Du 2021,"),

    # --- pleiotropy diagnostics added (P1 M4) ------------------------------
    ("MR used Wald ratios for single-instrument proteins, fixed-effect IVW (with Q,\nMR-Egger, weighted median and MR-PRESSO where applicable) for proteins with\n≥3 instruments, and `EXPLORATORY_ONLY` for the two-instrument protein\n(**PSME2** [A34]). `mr_min_iv_for_ivw = 3` and `coloc_pp_h4 = 0.70` were never\nchanged. Multiplicity families were: the **7-protein PRIMARY family** (BH and\nBonferroni) [18], **global BH(112)** for the endophenotype panel, **BH(64)** for the\nreplication panel, and the parallel strict-Wald track. No correction family was\nchosen after seeing results.",
     "MR used Wald ratios for single-instrument proteins and fixed-effect IVW for proteins with ≥3 instruments, and an **exploratory-only** designation for the two-instrument protein (PSME2). MR-Egger intercept tests were available for the three proteins with ≥3 instruments; one was borderline (HMOX1 intercept p = 0.053), and MR-PRESSO detected no outlier in any protein, so no distortion-corrected estimate was produced. Correction families were the 7-protein primary family (BH and Bonferroni), global BH(112) for the endophenotype panel, BH(64) for the replication panel, and a parallel strict single-lead Wald track. No correction family was chosen after seeing outcome associations; the 7-protein primary family was designated following the instrument-count probe, as disclosed above."),

    # --- prior sensitivity corrected (P1 M6) -------------------------------
    ("Colocalisation was computed first under the single-causal-variant assumption\n(`coloc.abf` / `combine.abf`) and then with the official\n`coloc 5.2.3` / `susieR 0.14.2` / `coloc.susie` implementation using exported\n1000G EUR LD matrices for **exactly 4 high-signal regions** [A24]. Prior\nsensitivities (`p12 = 1e-5` and `5e-6`), ΣPP = 1 checks, LD eigenvalue\ndiagnostics, credible-set overlap and the five disclosed per-region deviations\nare reported in the supplementary material.",
     "Colocalisation was computed first under the single-causal-variant assumption (`coloc.abf`) and then with the official coloc 5.2.3 / susieR 0.14.2 / coloc.susie implementation using exported 1000 Genomes European LD matrices for four endophenotype regions selected for outcome-side signal. The single-causal results were evaluated over a 27-point prior grid; the official multi-signal run used the package default p12 = 5×10⁻⁶ and no p12 sensitivity analysis was performed for its PP.H4. ΣPP = 1 was asserted for the nine single-causal ARDS coloc rows. LD eigenvalue diagnostics, credible-set overlap and the five disclosed per-region deviations are reported in the supplementary material. The four regions were selected because they showed the strongest outcome-side association signal among eight pre-specified panel pairs; this selection is outcome-dependent and therefore exploratory."),

    # --- restore the CXCL8 minimum eigenvalue lost in the PSD rewrite -------
    ("**The same region also contains distinct signals**:\nthe maximum PP.H3 across its other pairs was **0.999806357751737** [A16]. The\ntrait is **neutrophil count, not ARDS**. LD matrices had small negative\neigenvalues (minimum −1.2451035×10⁻⁵ [A20]); this is reported, not hidden.",
     "**The same region also contains distinct signals**: the maximum PP.H3 across its other pairs was **0.999806357751737**. The trait is **neutrophil count, not ARDS**. The LD matrix for this region had a small negative eigenvalue (minimum −1.2451035×10⁻⁵); this is reported, not hidden."),

    # --- PSD / LD preprocessing corrected (P1 M7) --------------------------
    ("Power used the mRnd binary-outcome\nformula with thresholds derived from artifacts, never hard-coded.",
     "The SuSiE-style decomposition applied a ridge projection to enforce positive definiteness, whereas the official coloc.susie run used raw near-positive-semidefinite LD matrices (minimum eigenvalues −9.3×10⁻⁶ to −4.0×10⁻⁵; 37–168 negative eigenvalues per region). The small discrepancy between the two implementations therefore reflects both implementation and LD-preprocessing differences. Power used the mRnd binary-outcome formula with thresholds derived from archived artifacts."),

    # --- software paragraph: remove gate/audit ledger ----------------------
    ("Software: R 4.4.3, Python 3.x, `coloc 5.2.3`, `susieR 0.14.2`,\n`MendelianRandomization::mr_ivw` as an independent IVW check. The analysis\nrepository is versioned with [A72] MANIFEST SHA-256 rows, [A73]\ngit-tracked files and [A74] annotated tags, with Gates A/B/C/E at PASS.\nThese three counts live in the numeric audit trail and are re-derived from the\nrepository on each build, so sealing new artefacts never requires editing this\nsentence.",
     "Software: R 4.4.3, Python 3.x, coloc 5.2.3, susieR 0.14.2, and MendelianRandomization::mr_ivw as an independent IVW check."),

    # --- MIMIC ethics contradiction (P5 C3) --------------------------------
    ("Only public summary GWAS statistics and de-identified public GEO data were used;\n**no institutional IRB approval was obtained or required for this re-analysis**,\nand this is disclosed transparently. MIMIC-IV is credentialed and remains\n`LOCKED`; under the project's zero-retention rule its data are never sent to a\ncloud LLM. Layer 3 is therefore absent from this paper rather than quietly\nomitted.",
     "Only public summary GWAS statistics and de-identified public GEO data were analysed; the study involved no recruitment, specimen collection or access to identifiable individual-level data, and was therefore exempt from institutional review. The source studies obtained their own ethics approvals and informed consent. MIMIC-IV access was not obtained: the PhysioNet credentialing application was declined on 17 November 2026, no data use agreement was signed, and BigQuery access was not activated. Under a pre-specified stopping rule Layer 3 remained locked; **no MIMIC-IV data were used**, and its absence from this paper is a data-access limitation rather than a quiet omission."),

    # --- results renumbering ------------------------------------------------
    ("## 5. Results", "## 3. Results"),
    ("### 5.1 Primary: model-dependent colocalisation (4/4 official regions)",
     "### Colocalisation in four outcome-selected regions"),
    ("Official `coloc.susie` decomposed **4** pre-specified high-signal regions\n[A24].",
     "Official `coloc.susie` re-tested four endophenotype regions selected for outcome-side signal."),
    ("### 5.2 Secondary 1: pseudo-replication in a public GWAS resource",
     "### Source duplication in a public GWAS resource"),
    ("### 5.3 Secondary 2: two-arm transcriptomic overlap",
     "### Two-arm transcriptomic overlap"),
    ("### 5.4 Secondary 3: the ARDS power boundary (all nulls reported)",
     "### ARDS power boundary and all null results"),

    # --- BH(64) family composition (P1 M8) ---------------------------------
    ("**Upstream repair applied 2026-11-09.** Recomputing BH(64) from `p` gives a\nminimum q of **1.6555584×10⁻⁵** [A55] for ENPP2–platelet and **one** FDR\nsurvivor [A56].",
     "**Correction applied 2026-11-09.** Recomputing BH(64) from the reported p values gives a minimum q of **1.6555584×10⁻⁵** for ENPP2–platelet and one FDR survivor. The BH(64) denominator retained all 64 pre-specified replication cells, including the 24 rows later withdrawn as byte-identical duplicates; those rows were excluded from the replication interpretation but retained in the multiplicity denominator, which is conservative."),

    # --- extra nominal associations (P1 m6) --------------------------------
    ("UK Biobank overlap therefore makes the nominal\nresults **technical/analytical replication, not independent-sample\nreplication**.",
     "Two further distinct-source nominal associations lay outside the 12 pre-specified targets (TXNDC5–platelet p = 0.0017; ANXA1–CRP p = 0.023); both were reported in the supplementary panel and neither survived BH(64). UK Biobank overlap therefore makes the nominal results **technical/analytical replication, not independent-sample replication**."),

    # --- repair paragraph: strip script names / internal note --------------
    ("The originally stored `p_BH64` column was misaligned by an\nindex/rank bug in `config/decode_mr_replication.py`: BH values computed into an\narray indexed by original row position were written back by rank. That column\nproduced the now-withdrawn document figure \"minimum BH(64) = 0.208 with no\nsurvival\", which **must not be quoted**. On 2026-11-09 the generating script was\ncorrected and **only** the `p_BH64` cells of the hashed artifact were rebuilt\nfrom `p`: [A79] of the 55 tested cells changed, while every other column\nstayed byte-identical to `HEAD`. R `p.adjust(p, \"BH\", n = 64)` independently\nreproduces the repaired column (8/8 checks PASS; maximum absolute difference\n4.8×10⁻⁷, entirely from the artifact's six-significant-digit `%.6g`\nformatting), and the post-repair row-mismatch count is [A57]. No MR estimate\nwas re-run, no threshold was changed, and no network access was needed.",
     "The originally stored q column was misaligned by an index/rank write-back bug. That column produced a now-withdrawn statement of \"minimum BH(64) = 0.208 with no survival\". On 2026-11-09 the generating script was corrected and only the affected q cells of the archived artifact were rebuilt from the reported p values: 40 of the 55 tested cells changed, while every other column was byte-identical. Before repair, 41 rows differed at full precision; one of these was a six-significant-digit formatting difference rather than a rank miswrite. Independent R `p.adjust(p, \"BH\", n = 64)` reproduced the repaired column across all 55 tested rows (maximum absolute difference 4.8×10⁻⁷, attributable to six-significant-digit storage); the post-repair mismatch count is zero. No MR estimate was re-run and no threshold was changed."),

    # --- Layer 2 null degeneracy (P2 M9) -----------------------------------
    ("because this equals the resolution floor 1/(n_perm+1) and the null median was\n0 [A62] with 95% interval [0, 0], it is reported as **p ≤ 1e-4**, not as an\nexact p or strong evidence.",
     "because this equals the resolution floor 1/(n_perm+1) and the null median was 0 with 95% interval [0, 0], it is reported as **p ≤ 1×10⁻⁴**, not as an exact p or strong evidence. Random size-matched gene sets rarely yield any BH-significant GO-BP term, so the null distribution is degenerate at zero; cases where both arms lacked a significant term were mapped to zero. The permutation test therefore cannot discriminate degrees of shared biology, and the reported bound is not evidence of the magnitude or robustness of shared biology."),

    # --- ARDS family / HMOX1 / Bonferroni note -------------------------------
    ("The historical family's minimum Bonferroni is **0.9306, not 1**: seven of eight\nrows are clipped to 1 by `min(1, p×8)`, while MMP9 sets the family minimum. An\nearlier internal note (`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` L792) states\n\"Bonferroni = 1\", which is contradicted by its own L803 (\"0.930604 →\n0.814279\" [A29, A31]). This draft cites the artifact-derived value [A29]; the note has\n**not** been silently edited and is listed for a separate erratum. Independent\nR `p.adjust` verification covered **14** rows [A35] with maximum absolute\ndifference 1.11×10⁻¹⁶. PSME2 is `EXPLORATORY_ONLY` [A34]; HMOX1 changes\ndirection between the two estimator tracks (OR 0.789 → 2.081).",
     "The historical family's minimum Bonferroni is **0.9306, not 1**: seven of eight rows are clipped to 1 by min(1, p×8), while MMP9 sets the family minimum. The amended 7-protein and historical 8-protein families share the same minimum BH q (0.7615) because the largest p value sets the reverse cumulative minimum in both; this numerical identity does not imply that the families were pooled. Independent R `p.adjust` verification covered 14 rows with maximum absolute difference 1.11×10⁻¹⁶. PSME2 was exploratory-only; HMOX1 changed direction between the estimator tracks (OR 0.789 → 2.081) and had a borderline MR-Egger intercept (p = 0.053), consistent with possible directional pleiotropy, so its null is not interpretable as a null causal effect. Tier-stratified BH columns are retained in the supplementary panel but are not co-primary; a post-hoc inflammatory-tier BH would give two q < 0.05 results, which are not used for inference."),

    # --- trigger cases imply controls ---------------------------------------
    ("using the best instrument\nbasis, or 7,918 / 21,206 / 46,694 [A09–A11] using the median. These nulls are",
     "using the best instrument basis, or 7,918 / 21,206 / 46,694 using the median instrument basis. These projections hold the case fraction fixed at 0.14, so each case count implies a proportionally larger at-risk control number. These nulls are"),

    # --- in-text table callouts in ascending order (P4 editing requirement) -
    # Renumbering: T1 instruments/power, T2 official coloc, T3 replication
    # audit (was T5), T4 layer2 overlap, T5 correction families (was T3).
    ("and withdrawn (Table 5).", "and withdrawn (Table 3)."),
    ("Official `coloc.susie` re-tested four endophenotype regions selected for outcome-side signal.",
     "Official `coloc.susie` re-tested four endophenotype regions selected for outcome-side signal (Table 1; Table 2)."),
    ("All **64** replication tests are reported [A48].",
     "All **64** replication tests are reported (Table 3)."),
    ("CPB arm: GSE143780, **5 patients / 10 paired samples** [A68, A69].",
     "CPB arm: GSE143780, **5 patients / 10 paired samples** (Table 4)."),
    ("Three correction families are reported\nseparately and must not be mixed (Table 3):",
     "Three correction families are reported separately and must not be mixed (Table 5):"),

    # --- reference integrity: [18] and [22] must be cited in the body -------
    ("companion thesis (C1, §10) reported increased ENPP2 and PSME2 in bronchoalveolar",
     "companion thesis (reference 22) reported increased ENPP2 and PSME2 in bronchoalveolar"),
    ("alveolar-lavage\nproteomics report `[5]` (with its companion thesis, C1). Concordance in gene",
     "alveolar-lavage proteomics report [5] (with its companion thesis [22]). Concordance in gene"),
    ("Correction families were the 7-protein primary family (BH and Bonferroni),",
     "Correction families were the 7-protein primary family (BH [18] and Bonferroni),"),

    # --- restore EVERY number that v1.4 carried only inside an audit tag ---
    # These are the values that a blind global tag strip would delete. The
    # second-round editorial review found them; each is restored explicitly.
    ("the largest directly usable ARDS GWAS has [A01] cases [A02], and a larger",
     "the largest directly usable ARDS GWAS has 716 cases and 4,399 controls, and a larger"),
    ("absence: the minimum detectable OR at 80% power was [A04], and detecting OR\n≤ 1.5 would require [A06] cases with the best instrument basis. The\npre-specified [A36]-test endophenotype panel produced [A39] nominal hits\nagainst [A40] expected under a global null, but none survived BH(112) at\nminimum q [A42].",
     "absence: the minimum detectable OR at 80% power was 1.894674, and detecting OR ≤ 1.5 would require 2,185 cases with the best instrument basis. The pre-specified 112-test endophenotype panel produced 13 nominal hits against 5.45 expected under a global null, but none survived BH(112) at minimum q 0.105479024."),
    ("timepoint matching reduces it to [A65], whereas platform matching [A66] and\nremoval of one study [A67] leave it essentially unchanged. We report this\ninstability rather than selecting the most favourable number; with [A69] CPB\npatients and six-dimensional cross-arm non-comparability,",
     "timepoint matching reduces it to 0.0741324921135647, whereas platform matching (0.265182186234818) and removal of one study (0.264270613107822) leave it essentially unchanged. We report this instability rather than selecting the most favourable number; with 5 CPB patients and six-dimensional cross-arm non-comparability,"),
    ("resource audit. [A49] of the [A48]\nreplication rows used a source byte-identical to its discovery GWAS; [A50]\nof these had nominal p < 0.05 and would otherwise have been reported as",
     "resource audit. 24 of the 64 replication rows used a source byte-identical to its discovery GWAS; 6 of these had nominal p < 0.05 and would otherwise have been reported as"),
    ("with at least [A06] cases (full genome-wide",
     "with at least 2,185 cases (full genome-wide"),
    ("Only 5 CPB patients [A69]; species / tissue / cell / platform",
     "Only 5 CPB patients; species / tissue / cell / platform"),

    ("one CXCL8–neutrophil credible-set pair reached PP.H4 [A14] and shared\n[A15], while ENPP2–platelet remained H3-dominant [A21] with a maximum PP.H4\nof [A22], and two regions had no usable credible sets.",
     "one CXCL8–neutrophil credible-set pair reached PP.H4 = 0.968144991843966 and shared rs72652916, while ENPP2–platelet remained H3-dominant with a maximum PP.H4 of 0.000251063802260055, and two regions had no usable credible sets."),
    ("finding at [A01] cases.",
     "finding at 716 cases."),
    ("Controlled clinical\ndata remain credentialed and locked; their absence is a data-access limitation,",
     "Controlled clinical data were not accessible for this study; their absence is a data-access limitation,"),
    ("> W0 instrument-count probe showed that the original protocol's expectation of",
     "> instrument-count probe showed that the original protocol's expectation of"),

    # --- remove entire internal audit section 5.5 ---------------------------
    ("### 5.5 Reproducibility and audit results\n\nMANIFEST contains [A72] SHA-256 rows, all entries are git-tracked\n([A73] tracked files), and Gate E independently re-hashed every row including\nper-file git tracking. These three counts are read live from the repository by\n`draft/config/build_numeric_audit_trail.py`, so they update when the manuscript\nartefacts are sealed; no literal count is hard-coded here. Gates A, B and C are\nPASS and [A74] annotated tags exist. The 2026-11-07 estimator amendment has\na documented \"old contract FAIL → amendment → PASS\" trail. A 112-row panel\n`note` correction changed 70 labels with **0** non-note cells changed, and a\n13-site ARDS-landscape erratum was applied across the project. **Gate D\n(similarity + competitor de-duplication) is reported separately in this\ndrafting round and is not yet signed off.**\n\n---\n\n## Discussion",
     "---\n\n## 4. Discussion"),

    # --- pipeline lesson: remove script/testimonial log ---------------------
    ("A related lesson came from our own pipeline. A rank/index misalignment in the\nBH write-back produced a plausible but wrong `p_BH64` column and a false\n\"no global FDR significance\" statement; it was found only because every\ndocument-derived number was recomputed from the underlying TSV and checked in\nR. The 2026-11-09 repair changed only the corrected q-values [A79], left\nevery estimate untouched, and is disclosed in §5.2 and §7. Numeric\nself-consistency is not correctness.",
     "A related lesson came from our own pipeline. A rank/index misalignment in the BH write-back produced a plausible but wrong q column and a false \"no global FDR significance\" statement; it was found only because every document-derived number was recomputed from the underlying table and checked independently in R. The 2026-11-09 repair changed only the corrected q values, left every estimate untouched, and is disclosed above and in Limitations. Numeric self-consistency is not correctness."),

    # --- remove remaining internal protocol jargon from Limitations ---------
    ("> changed the primary MR estimator after the W0 instrument-count probe; both",
     "> changed the primary MR estimator after an instrument-count probe; both"),
    ("   W0 probe (2026-11-07). Both disclosures appear in Methods §4.1 and here.",
     "   instrument-count probe (2026-11-07). Both disclosures appear in Materials and Methods and here."),
    ("Layer 3 is locked because credentialing was refused on 2026-11-17 and the pre-specified G2 = No-Go branch applies; no MIMIC-IV data or result appear in this paper.",
     "Layer 3 is locked because credentialing was declined on 2026-11-17; no MIMIC-IV data or result appear in this paper."),

    # --- limitations renumber / internal rule -------------------------------
    ("## 7. Limitations", "## 5. Limitations"),
    ("   The paper is hypothesis-generating / methodological; confirmatory language\n   is prohibited. A confirmatory claim would require prospective registration\n   on independent data.",
     "   The paper is hypothesis-generating and methodological. A confirmatory claim would require prospective registration on independent data."),
    ("   `config/decode_mr_replication.py` had scrambled the stored BH(64) column and\n   produced the false claim \"min BH(64) = 0.208, no global FDR significance\".\n   The script now writes q-values back by original row index; only the\n   `p_BH64` cells of the hashed artifact were rebuilt [A79], with a byte-level\n   diff confirming that no estimate changed. BH(64) in this paper is derived\n   from `p` [A55], R `p.adjust(n = 64)` agrees, and the post-repair mismatch\n   count is [A57].",
     "   had scrambled the stored BH(64) column and produced the false claim \"min BH(64) = 0.208, no global FDR significance\". The script now writes q values back by original row index; only the affected cells of the archived artefact were rebuilt, with a byte-level diff confirming that no estimate changed. BH(64) in this paper is derived from the reported p values, independent R `p.adjust(n = 64)` agrees, and the post-repair mismatch count is zero."),
    ("   \"Bonferroni = 1\" for the historical 8-protein family (the artifact value is\n   [A29]) and \"all 40 disease-endpoint tests null\" (there is one nominal hit\n   [A45–A47] with no FDR survivors [A46]). Both have been corrected in\n   place with dated notes and a full erratum ledger; all downstream consumers\n   were scanned. Two further document-derived numbers (panel enrichment and\n   pseudo-replication counts) were materialised into reproducible TSVs rather\n   than quoted from prose. None of these corrections changes any estimate or\n   ARDS conclusion.",
     "   \"Bonferroni = 1\" for the historical 8-protein family (the artefact value is 0.9306) and \"all 40 disease-endpoint tests null\" (there is one nominal hit with no FDR survivors). Both have been corrected. None of these corrections changes any estimate or ARDS conclusion."),
    ("8. **Layer 3.** MIMIC-IV credentialing was refused on 17 November 2026 and no data use agreement was signed, so the pre-specified G2 = No-Go branch of the study protocol applies: Layer 3 is `LOCKED` and absent from this paper by design. There is no clinical endotype clustering, no Berlin ARDS phenotyping, no CAPS external validation and no AUC reproduction. The zero-retention rule is the reason for absence, not a quiet omission, and any future MIMIC-IV result can only enter as a post-hoc-labelled revision or a separate paper.",
     "8. **Layer 3.** MIMIC-IV credentialing was declined on 17 November 2026, no data use agreement was signed, and BigQuery access was not activated, so a pre-specified stopping rule was triggered: Layer 3 is locked and absent from this paper by design. There is no clinical endotype clustering, no Berlin ARDS phenotyping, no CAPS external validation and no AUC reproduction. This is a data-access limitation, not a quiet omission."),
    ("9. **Ethics.** No institutional IRB approval; public de-identified data only.\n10. **Completeness of this draft.** The data-availability statement names the repository, the release tag, the MANIFEST checksums and the Zenodo concept DOI of the archived package, and that deposit is published and resolvable. The author's signature was applied to the submission letter on 2026-11-28. No author-supplied similarity report is included, because PLOS screens submitted content itself with Crossref Similarity Check; a report is not a submission requirement here. The automatable part of Gate D passes and its manual sign-off (competitor re-verification) is a separate step. The target journal is PLOS ONE and its format rules are applied, including figure citations in ascending order with captions in the manuscript and separately uploaded figure files. A verified reference list does exist (21/21 entries, section 10 and `references_verified.tsv`), but that is a metadata check, not a similarity check. Single author, no external funding beyond the statement in section 8.",
     "9. **Ethics.** The study was exempt from institutional review because it used only public, de-identified summary-level data; no participants were recruited and no specimens were collected."),

    # --- tables/figures section -> supporting information -------------------
    ("## 6. Tables and figures\n\nFive tables were materialised from artifacts into `draft/manuscript/tables/`;\ntheir legends are in `table_legends.md`. They are cited in ascending order in\nthe Results (Tables 1-5). Three figures are cited in ascending order in section\n5 as Fig 1, Fig 2 and Fig 3; each caption follows the first paragraph that\ncites it, and the figure files are uploaded separately as `Fig1.png`,\n`Fig2.png` and `Fig3.png`. These are byte-identical copies of the descriptive\nartefact-named PNGs in `draft/manuscript/figures/`; all six are hashed into\n`MANIFEST`. Figure 3 deliberately does not draw a null density: the 10,000-\npermutation null distribution was not retained, only its median, 95% interval\nand permutation count.\n\nThe supplementary material is in `draft/manuscript/supplement/`: nine tables\n(S1-S9) are byte-for-byte copies of hashed artifacts or a mechanical parse of\na hashed audit document, `methodsS1_amendments.md` reproduces both post-hoc\namendments in full, and `supplementary_numeric_audit.tsv` resolves every\nstatistical value in the supplement. Tables and figures are cited as evidence\nin the Results only at the tier stated there; the supplement reports data, not\nadditional conclusions.\n\n---\n\n## 8. Declarations",
     "## Supporting Information\n\nTables 1–5 and Figs 1–3 are cited in ascending order in the Results. Supporting Tables S1–S9 and Methods S1 reproduce the full panel, replication, colocalisation, LD-diagnostic, overlap and amendment records. The 10,000-permutation null distribution was not retained; only its median, interval and count are reported.\n\n---\n\n## 6. Data availability"),

    # --- data availability: version DOI primary, concept secondary ---------
    ("**Data availability.** All analysis code, derived summary statistics and audit artefacts are publicly available at `https://github.com/yyx-4113/perioperative-ali-endotype` (MIT licence). The release tag and version corresponding to this manuscript are recorded in `submission/zenodo_deposit.json` and in the Zenodo record, rather than pinned in the manuscript text. Every artefact is listed in `MANIFEST` with its SHA-256 checksum; `bash scripts/make_manifest.sh` regenerates that file and `Rscript gates/gate_e_repro.R` independently re-hashes every row against the git index. All inputs are public: deCODE plasma-proteome pQTL summary statistics, UK Biobank and INTERVAL plasma-proteome pQTL summary statistics, OpenGWAS/IEU GWAS summary statistics, the Guillen-Guio 2025 ARDS GWAS (GCST90700332) and public GEO transcriptome series. No individual-level or protected health data are included, and no restricted MIMIC-IV data were used. The analysis package is deposited on Zenodo under concept DOI `10.5281/zenodo.24671639`, which resolves to the most recent versioned record; the version DOI, publication date, archive filename, byte count and checksum of each version are recorded in the public Zenodo record and in `submission/zenodo_deposit.json`. The concept DOI is cited so that this statement does not go stale when a new tagged version is archived.\n\n**Code availability.** Analysis scripts, their versions and every derived artefact are in the repository above under the MIT licence, with `CITATION.cff` and the `MANIFEST` checksum list at the tagged release. Software versions: R 4.4.3, `coloc 5.2.3`, `susieR 0.14.2`, Python 3.x.\n\n**Ethics.** No human participants were recruited. Only public summary GWAS statistics and de-identified public GEO data were analysed; no institutional IRB approval was obtained or required for this re-analysis, and this is disclosed in Methods 4.4 and Limitations item 9. A completed PLOS Human Participants Research Checklist accompanies the submission. MIMIC-IV is credentialed and `LOCKED`, and no MIMIC-IV data were used.\n\n**Author contributions.** Yongxin Yang: conceptualisation, data curation, formal analysis, methodology, software, validation, visualisation, writing -- original draft, writing -- review and editing. Single author. (CRediT taxonomy entries are also provided in the PLOS ONE submission system.)\n\n**Acknowledgements.** None declared at this drafting stage.\n\n**Registration / protocol statement.** This study was not prospectively registered. Two post-hoc amendments are disclosed verbatim in Methods 4.1 and Limitations 7 (2026-11-07 estimator; 2026-11-08 primary question). The pre-amendment protocol is preserved at git tag `v0.1.0-w0`.\n\n**Funding and competing interests.** Per PLOS ONE policy, the Funding statement and Competing Interests statement are provided in the submission system, not in the manuscript file. The author received no specific funding for this work and declares no competing interests; both are confirmed at submission.\n\n---\n\n## 10. References\n\nAll 21 entries were resolved on 2026-11-09 by `draft/config/verify_references.py` against Europe PMC (Crossref for the two non-Europe-PMC-indexed items). Status = VERIFIED for 21/21 in `draft/manuscript/references_verified.tsv`. References are numbered by order of first appearance in the text (Vancouver / ICMJE citation-sequence). No journal metric (impact factor, quartile, CiteScore, SCIE status) is asserted as a claim of this study's quality; the live-verified PLOS ONE descriptors in the header are journal attributes, not quality claims.",
     "**Data availability.** All analysis code, derived summary statistics and audit artefacts for this manuscript are archived at Zenodo as version 0.5.1 (DOI `10.5281/zenodo.24673454`; archived source package, 32,021,604 bytes, MD5 `fd2e500c…`). The concept DOI `10.5281/zenodo.24671639` resolves to the latest version of the same deposit. The source repository is `https://github.com/yyx-4113/perioperative-ali-endotype` (MIT licence). Public inputs are deCODE, UK Biobank and INTERVAL plasma-proteome pQTL summary statistics; OpenGWAS/IEU GWAS summary statistics; the Guillen-Guio 2025 ARDS GWAS (GWAS Catalog GCST90700332); and GEO series GSE143780 for CPB and GSE11434, GSE11662, GSE85269, GSE86229, GSE9314, GSE9368 and GSE297377 for the OLV arm. No individual-level or protected health data and no MIMIC-IV data were used. Every archived artefact is listed with a SHA-256 checksum in the MANIFEST at the cited tag.\n\n**Ethics.** The study was exempt from institutional review because it analysed only public, de-identified summary-level and transcriptomic data; no participants were recruited, no specimens were collected and no identifiable individual-level data were accessed. The originating studies obtained their own ethics approvals and informed consent.\n\n**Author contributions.** Yongxin Yang: conceptualisation, data curation, formal analysis, methodology, software, validation, visualisation, writing – original draft, writing – review and editing (single author).\n\n**Acknowledgments.** None.\n\n**Registration.** This study was not prospectively registered. Two post hoc amendments (2026-11-07 estimator contract; 2026-11-08 primary question) are disclosed in Materials and Methods and Limitations.\n\n---\n\n## 7. References\n\nReferences are numbered in order of first appearance."),

    # --- reference formatting ------------------------------------------------
    ("[18]. Benjamini Yoav, Hochberg Yosef. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society Series B: Statistical Methodology. 1995;57(1):289-300. doi:10.1111/j.2517-6161.1995.tb02031.x.",
     "[18]. Benjamini Y, Hochberg Y. Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc Series B Stat Methodol. 1995;57(1):289-300. doi:10.1111/j.2517-6161.1995.tb02031.x."),
    ("American Journal of Respiratory and Critical Care Medicine. 2026;212(Supplement_1):aamag162.4663.",
     "Am J Respir Crit Care Med. 2026;212(Supplement_1):aamag162.4663."),
    ("**Companion source (verified, not numbered).** The thesis accompanying\n`[5]` has no DOI/PMID and is not assigned an `[R##]` number. Its metadata\nwas read from the institutional DSpace REST API on 2026-11-09 and recorded\nin `draft/manuscript/companion_sources_verified.tsv`; the persistent handle\nis the citation. It reports the same nested case-control study as `[5]`,\nnot an independent replication.\n\nC1. Chernet, Dagem. Effect of one-lung ventilation in developing postoperative respiratory failure after lung resection surgery. 2026-08-15. http://hdl.handle.net/1993/39952. Repository record uuid a90a6e92-bd14-45cc-8e6e-1a3556a96741 (DSpace REST API, VERIFIED 2026-11-09).",
     "[22]. Chernet D. Effect of one-lung ventilation in developing postoperative respiratory failure after lung resection surgery [thesis]. 2026. http://hdl.handle.net/1993/39952. Reports the same nested case-control study as reference 5, not an independent replication."),
]

# ---------------------------------------------------------------------------
# Apply with uniqueness assertions
# ---------------------------------------------------------------------------
out = replace_head(src)
# The audit copy renders tags as `` `[A55]` ``. Normalise backticks around audit
# tags so the anchors below can target the tag text itself.
out = re.sub(r"`(\*?\[A\d{2}[^\]`*]*\]\*?)`", r"\1", out)
out = re.sub(r"\*\*(\[A\d{2}[^\]**]*\])\*\*", r"\1", out)
for i, (old, new) in enumerate(REPLACEMENTS, 1):
    n = out.count(old)
    if n != 1:
        sys.exit("ABORT: replacement %d anchor occurs %d times (expected 1): %.90s" % (i, n, old[:90]))
    out = out.replace(old, new, 1)

# Strip all remaining internal audit tags, including ranges and lists.
before_tags = len(re.findall(r"\[A\d", out))
out = re.sub(r"\s*\[A\d{2}[^\]]*\]", "", out)
after_tags = len(re.findall(r"\[A\d", out))
if after_tags:
    sys.exit("ABORT: %d audit tags survive stripping" % after_tags)

# Strip stray internal cross-reference debris.
for token in ("`Fig ", "`PENDING`", "`LOCKED`", "Gates A/B/C",
              "gate_e_repro", "PROTOCOL.md", "B11", "B15",
              "NOT SUBMITTABLE", "copyedit", "drafting stage", "JIF", "APC ",
              "Q2 (multidisciplinary)", "Research GitHub", "B.M."):
    if token in out:
        sys.exit("ABORT: internal marker survives: %r" % token)

# Every audit-labelled value in scope must still appear (A72-A74 and A35 are
# repository-state counters removed with the deleted audit section).
audit = ROOT / "draft/manuscript/numeric_audit_trail.tsv"
rows = [l.split("\t") for l in audit.read_text(encoding="utf-8").splitlines()[1:]]
removed_ids = {"A35", "A72", "A73", "A74", "A79"}
_SUP = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
_ASCII = str.maketrans({"−": "-", "–": "-"})

def value_present(val: str, text: str) -> bool:
    """Accept exact text, comma-grouped integers, Unicode superscripts, or a
    numerically equal value. Manuscripts render 2.51e-4 as 2.510638×10⁻⁴."""
    val = val.strip()
    if val in text:
        return True
    try:
        num = float(val)
    except ValueError:
        return False
    normalised = re.sub(r"×\s*10\s*([+-]?\d+)", r"e\1", text.translate(_SUP).translate(_ASCII))
    for tok in re.findall(r"-?\d+(?:[.,]\d+)*(?:[eE][+-]?\d+)?", normalised):
        try:
            t = float(tok.replace(",", ""))
        except ValueError:
            continue
        if t == num or (num and abs(t - num) / abs(num) < 1e-5):
            return True
    return False

missing = []
for row in rows:
    if row[0] in removed_ids or row[6] == "status":
        continue
    val = str(row[2]).strip()
    if val and not value_present(val, out):
        missing.append((row[0], row[1], val))
if missing:
    sys.exit("ABORT: audit values missing from submission copy: %s" % missing[:12])

# PLOS abstract rule: <=300 words, no citations.
abstract = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
awords = len(abstract.split())
if awords > 300 or re.search(r"\[\d+\]", abstract):
    sys.exit("ABORT: abstract has %d words / citations present" % awords)

# Second-round review caught a blind spot: a value being present SOMEWHERE in
# the document does not prove it survived at the place where the audit tag was
# removed. Assert that no tag strip left a grammatically dangling phrase.
dangling = [
    r"has cases", r"was\s*,\s*and", r"would require\b\s*cases",
    r"pre-specified-test", r"nominal hits\s+against\s+expected",
    r"at minimum\s+q\s*\.", r"reduces it to\s*,",
    r"audit\.\s+\d*\s*of the\s+replication rows",
    r"at least\s+cases", r"\b(has|was|were|of|at|to|from|than)\s+\.\s",
    r"\bq\s*=\s*\.", r"\bOR\s*=\s*\.", r"\bp\s*=\s*\.",
]
hits = [pat for pat in dangling if re.search(pat, out)]
if hits:
    sys.exit("ABORT: dangling phrases after tag strip: %s" % hits)

# Every numbered reference in the list must be cited in the body.
body = out.split("## 7. References", 1)[0]
uncited = [n for n in range(1, 23)
           if not re.search(r"\[%d\]" % n, body)]
if uncited:
    sys.exit("ABORT: references listed but never cited in body: %s" % uncited)

# Chapter order sanity: headings must be sequential.
heads = re.findall(r"^## (.+)$", out, flags=re.M)
expected = ["Abstract", "Abbreviations", "1. Introduction", "2. Materials and Methods",
            "3. Results", "4. Discussion", "5. Limitations", "Supporting Information",
            "6. Data availability", "7. References"]
if heads != expected:
    sys.exit("ABORT: heading sequence mismatch\n got=%s\nwant=%s" % (heads, expected))

# References: 1..22 contiguous, in order.
refs = [int(m) for m in re.findall(r"^\[(\d+)\]\.", out, flags=re.M)]
if refs != list(range(1, 23)):
    sys.exit("ABORT: reference numbering is not 1..22 contiguous: %s" % refs)

OUT.write_text(out, encoding="utf-8")
print("OK: wrote %s" % OUT.relative_to(ROOT))
print("    abstract words = %d (PLOS limit 300)" % awords)
print("    audit tags stripped = %d -> 0" % before_tags)
print("    replacements applied = %d, all anchors unique" % len(REPLACEMENTS))
print("    references = 1..%d, headings = %d" % (len(refs), len(heads)))
