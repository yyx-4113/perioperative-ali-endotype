# PROTOCOL Amendment — 2026-11-07
## Primary MR estimator after the W0 instrument-count probe

**Status: POST-HOC AMENDMENT (explicitly disclosed, not a pre-specified change).**
This amendment was written **after** the W0 primary MR estimates had been computed
and inspected. It is recorded here to make the change auditable, not to present it
as part of the original pre-registration. The pre-amendment PROTOCOL is preserved
verbatim in git tag `v0.1.0-w0`; this file and the post-amendment files are
released under tag `v0.2.0-protocol-amendment`.

---

## 1. What changed

### 1.1 Original wording (PROTOCOL.md §4.2, items 1–2; §9 Gate B row; config)

> §4.2.1 **主分析 = 单 cis 工具 Wald ratio + 共定位**：对每个经核实的蛋白 ID 提取 cis 工具 → harmonise → Wald ratio；报告 n_iv、β/SE、95% CI、power、多重校正结果，**无论方向**。单 SNP 蛋白不因"IV<3"被整体丢弃。

> §4.2.2 **多 IV 子集敏感性**：仅当 n_iv ≥ 3 时做 IVW / Cochran's Q / MR-Egger intercept / weighted median / MR-PRESSO / LOO；**明确报告该子集大小**；禁止对单 SNP 执行或声称这些检验。

> §9 Gate B：**主分析为单 cis Wald ratio（不因 IV<3 丢弃蛋白）**；多 IV 子集才做 IVW / Q / MR-Egger / PRESSO / LOO 并报告子集大小。

> `config/central_config.yaml`：`primary_method: "single cis-instrument Wald ratio + colocalisation"`；
> `multi_iv_sensitivity: "IVW / Cochran Q / MR-Egger / MR-PRESSO only for the subset with >=3 usable instruments; report that subset size explicitly"`；
> `thresholds.mr_min_iv_for_ivw: 3`.

### 1.2 Amended wording (effective 2026-11-07)

**§4.2.1 (amended)** — 主分析按每个蛋白的**实测 LD-clumped 独立 cis lead 数**分层：
- `n_iv == 1` → **单工具 Wald ratio**；
- `n_iv >= mr_min_iv_for_ivw (3)` → **固定效应 IVW**（inverse-variance weighted Wald ratios of the independent leads），并同时报告 Cochran's Q / MR-Egger intercept / weighted median / MR-PRESSO 作为**同一蛋白的敏感性**；
- `2 <= n_iv < 3` → **该蛋白的估计仅作探索性报告（`EXPLORATORY_ONLY`）**，不进入主分析推断与其多重校正家族；
- 无论分层，**不因 IV<3 丢弃任何蛋白**，报告全部 8 个蛋白的 n_iv、β/SE、95% CI、power、多重校正结果，无论方向。

**§4.2.2 (amended)** — 多 IV 方法在 `n_iv >= 3` 子集作为 primary estimator 的组成部分执行；`n_iv < 3` 时**禁止**执行或声称 Cochran's Q / MR-Egger / weighted median / MR-PRESSO / LOO。子集大小必须明确报告。

**§9 Gate B (amended)** — 逐行断言 `method × n_iv × analysis_role` 与
`thresholds.mr_primary_method_contract` 一致；该 contract 是方法规则的**单一真源**，
由 `config/central_config.yaml` 派生，禁止在 gate 中硬编码方法名或期望值。
方法族用正则判定，禁止精确字符串黑名单。显著性永远不是通过条件。

---

## 2. Why this is a legitimate amendment rather than estimator shopping

1. **The factual premise of the original clause expired.** §4.2 was written under the
   Sun 2018 `prot-a` measurement (**2,995 proteins / 1,927 pQTL, mean <1 instrument
   per protein**, recorded in §4.2 item 0 and §10). Its legislative purpose was to
   prevent discarding most proteins for having `IV < 3`. The W0 probe — which §4.2
   item 0 itself mandated as a hard prerequisite before fixing the analysis — replaced
   the exposure source with deCODE and measured **19 independent LD-clumped cis leads
   across 8 MR-eligible proteins**, with 4 proteins carrying >=2 leads. The original
   "one instrument per protein" premise no longer holds.
2. **IVW over LD-clumped independent leads is the better estimator here.** The leads
   were clumped at `r2 = 0.001 / 1000 kb` against 1000G EUR, so the independence
   assumption of fixed-effect IVW is the design, not a post-hoc convenience. All four
   multi-lead proteins show no heterogeneity evidence (Cochran Q_p = 0.305 / 0.137 /
   0.982 / 0.927). Discarding independent leads to force a single-SNP Wald ratio
   would further reduce power in a study already limited to a minimum detectable
   OR of about 1.89 on 716 ARDS cases.
3. **The amendment cannot create a positive result (verified by independent
   recomputation).** Below both estimators are reported side by side. Both give
   **8/8 null**, identical minimum `p = 0.116326` (MMP9), no `p < 0.05`, and global
   BH minimum `q` of 0.7615 (IVW primary) versus 0.6243 (strict Wald). Changing the
   estimator therefore does **not** change any direction-of-evidence or significance
   conclusion. Had the alternative estimator produced a significant association, this
   amendment would have been rejected outright.

---

## 3. Impact assessment — both estimators reported, neither hidden

Independent recomputation of the strict single-lead Wald ratio, selecting the lead with
the smallest **exposure-side** pQTL p-value (outcome-blind; no outcome data used in the
selection). Source: `layer1/decode_cis_clumped.tsv`; reproducible artifact
`layer1/mr_primary_method_comparison.tsv`.

| protein | n_iv | IVW primary OR / p | strict Wald OR / p | effect direction |
|---|---|---|---|---|
| ANXA1 | 1 | 0.727 / 0.5023 | 0.727 / 0.5023 | same |
| CXCL8 | 1 | 0.277 / 0.2329 | 0.277 / 0.2329 | same |
| ENPP2 | 5 | 1.187 / 0.5948 | 1.261 / 0.5415 | same |
| HMOX1 | 3 | **0.789 / 0.7364** | **2.081 / 0.4081** | **FLIPPED** |
| MMP9 | 1 | 0.245 / 0.1163 | 0.245 / 0.1163 | same |
| PSME2 | 2 | 1.582 / 0.4172 | 1.602 / 0.5463 | same |
| TLR2 | 1 | 3.179 / 0.4450 | 3.179 / 0.4450 | same |
| TXNDC5 | 5 | 1.118 / 0.7615 | 1.146 / 0.7779 | same |

**Honest caveat:** "strict Wald" is not a harmless formal-compliance variant. HMOX1
flips from OR 0.789 to OR 2.081 depending on which single lead is used. PROTOCOL §4.2
never specified how to choose one lead when several exist; the exposure-side
strongest-lead rule above is a **temporary, outcome-blind sensitivity rule created for
this comparison**, not an interpretation of the original protocol. This sensitivity is
precisely why the amended primary estimator pools independent leads. Both tracks are
reported; neither is silently substituted for the other.

---

## 4. PSME2 (n_iv = 2): deviation resolved by demotion, not by relaxing the threshold

`config/decode_mr.R` applied IVW (and attempted MR-Egger / weighted median) at
`n_iv = 2`, below the pre-registered `mr_min_iv_for_ivw: 3`. **`mr_min_iv_for_ivw`
is NOT changed to 2.** Resolution: the PSME2 row is labelled `EXPLORATORY_ONLY` in
`layer1/mr_pqtl_ards.tsv`, excluded from the primary inferential family and its
multiple-testing interpretation, reported only as an exploratory estimate with an
explicit reason. Its numeric cells are **unchanged** — no estimate was silently
re-run. The 112-test mechanism panel has the same `n_iv = 2` situation; its method
labels were corrected **in place** in the third round (see section 8) and the
full disposition is recorded in `config/method_label_errata_20261107.tsv`.

---

## 5. Gate B: tightened first, then earned a PASS

Gate B previously (a) matched a hard-coded exact blacklist `["IVW","MR Egger",
"Weighted median","MR-PRESSO"]` against actual labels `IVW_fixed` / `MR_Egger` /
`Weighted_median`, and (b) never checked the §9 clause "primary == single cis Wald
ratio" at all. It therefore passed while four deviations were present.

Order of operations, preserved as evidence:
1. Gate B logic was rewritten to derive the method contract from config and to use
   family-based detection; with the **pre-amendment contract** it was run and
   **FAILED**, catching all deviations — see
   `gates/gate_b_precheck_fail_20261107.txt`.
2. Only after this amendment, the config contract and the `analysis_role` labelling
   were updated, and Gate B was re-run to PASS. The gate logic was not edited to
   force a pass.

---

## 6. What was NOT done

- No primary MR estimate was re-run or overwritten. All 8 primary rows keep their
  original β/SE/p/CI values with verbatim provenance.
- `mr_min_iv_for_ivw: 3` was not lowered; `coloc_pp_h4: 0.70` was not changed.
- No estimator was selected because of its p-value. Both tracks are reported.
- The 112-test mechanism panel was **not** re-run: its generator requires a live
  OpenGWAS JWT and re-fetches association data, which would replace 112 hashed
  estimates. Its generator's method labels were corrected for future runs, and in
  the third round the historical `note` column was corrected **in place** with zero
  non-label changes (section 8). `config/method_label_errata_20261107.tsv`
  records both the original imprecision and the correction.
- No ARDS causal claim, no "no colocalisation" claim, no claim that ENPP2 was
  independently replicated. INDETERMINATE coloc results stay INDETERMINATE.

---

## 7. Mandatory manuscript disclosure

Because this is a **post-hoc** amendment, the manuscript must state, in **both**
Methods and Limitations:

> The primary estimator was amended on 2026-11-07 after the W0 instrument-count
> probe showed that deCODE yields multiple independent cis leads per protein,
> invalidating the original single-instrument premise. Both the amended IVW
> primary and the strict single-lead Wald ratio are reported; all eight proteins
> remain null under both (minimum p = 0.116), and no significance or causal
> conclusion changes. The pre-amendment protocol is preserved at git tag
> `v0.1.0-w0`. One protein (PSME2, n_iv = 2) is reported as exploratory only.

Without both disclosures the phrase "pre-specified primary analysis" must not be used.

---

## 8. Third-round closure of the two recorded gaps (2026-11-07)

The second round deliberately left two items open rather than silently
recomputing a primary analysis. Both are now closed by **derivation**, not by
re-running any estimate. This section is a dated addendum; sections 1–7 are
unchanged in substance.

**8.1 Amended 7-protein primary family correction.** `config/recompute_primary_family_correction.py`
takes the `analysis_role == PRIMARY` rows of `layer1/mr_pqtl_ards.tsv`, derives
BH-FDR and Bonferroni over that family, and writes
`layer1/mr_primary_amended_family_correction.tsv` (14 rows = 7 proteins x 2
tracks) plus `layer1/mr_primary_amended_family_summary.tsv`. Role labels and
`mr_min_iv_for_ivw` are parsed from `central_config.yaml`; the family size is
**not** hard-coded. `config/verify_amended_family_correction.R` independently
recomputes the same quantities with base R `p.adjust(method = "BH")` and re-reads
p values from the original source artifacts: **14/14 PASS**, max absolute
difference 1.11e-16, and zero p-value drift.

| Track | n | min p | min BH q (amended) | historical 8-family q | min Bonferroni (amended) | historical |
|---|---|---|---|---|---|---|
| Amended IVW primary | 7 | 0.116326 | **0.761547819140777** | 0.761547819140777 | **0.814278784647664** | 0.930604325311616 |
| Strict single-lead Wald sensitivity | 7 | 0.116326 | **0.631805350261021** | 0.624339421945732 | **0.814278784647661** | 0.930604325311612 |

The primary-track BH q is **numerically identical** to the historical value
because BH step-up takes a reverse cumulative minimum and the largest p (TXNDC5)
remains in the family. This is a coincidence, **not** a licence to quote the
historical 8-protein derivation; the corrected value must be cited from the new
artifact. Bonferroni changes on both tracks. All 7 primary proteins remain null,
no p or q < 0.05, so no significance or ARDS conclusion changes. Historical
`p_fdr` / `p_bonferroni` columns stay verbatim in `mr_pqtl_ards.tsv` and are now
flagged as historical in its `transform` provenance column.

**8.2 Panel method labels.** `config/materialize_panel_method_labels.py` rewrites
only the `note` column of all 112 `decode_mr_panel_estimates.tsv` rows, applying
the **same templates** as `config/decode_mr_panel.py` lines 305–332 (asserted
against the generator source so the two cannot drift). Labels are derived **per
row from that row's own `n_iv`**, which varies by gene x outcome — a per-gene
lookup would be wrong. Result: 70 labels changed (55 single-IV Wald, 15 `n_iv=2`
exploratory, 39 multi-IV `IVW_fixed`, 3 `NO_HARMONISED_IV` unchanged), **0
non-note cells changed**, verified byte-for-byte against tag
`v0.2.0-protocol-amendment` (PASS) and recorded in
`layer1/decode_mr_panel_note_correction_audit.tsv` + `_summary.tsv`.

**Correction of an earlier statement in this project:** the second round said
fixing these labels "requires a live OpenGWAS JWT". That was wrong — it conflated
*correcting a metadata label* with *re-running the analysis*. No JWT and no
network access were used in this round. A full generator re-run still needs a
live JWT, would re-fetch association rows and could silently replace 112 hashed
estimates; it was therefore deliberately **not** performed.

**Still out of scope:** remote push / named repository URL / Zenodo DOI; MIMIC-IV
DUA (Layer 3 LOCKED); the ARDS 7-step re-run chain remains `PENDING`; no
manuscript file exists yet. Endophenotype / blood-cell findings are still not
ARDS causal evidence, and INDETERMINATE coloc is still not "no colocalisation".
