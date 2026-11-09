# W0 实测结果：pQTL 每蛋白 cis 工具数 + Power Probe（2026-11-06，更新至 deCODE 真实源）

> 关联文档：`W0_DECISION_2026-11-06.md`（FinnGen 二选一 + 现代 pQTL 方案）、`W0_OPS_MANUAL_2026-11-06.md`、`config/pqtl_source_registry.tsv`。
> 原则：**只报告实测过的数据**；未实测/未完成的步骤标 PENDING 并附命令；绝不编造工具数或效力数字。
> JWT：`OPENGWAS_JWT` 环境变量（OpenGWAS，有效至 2026-11-20）。deCODE 下载为浏览器表单触发、用户本人操作，无 JWT 依赖。

---

## 0. 执行摘要（诚实结论 — 已因真实现代源反转）

1. **两个源都已实测**：
   - **deCODE Ferkingstad 2021（真实现代源，冰岛 35,559 人 / 4,907 aptamer / 18,084 sentinel pQTL）**——用户提交下载表单后，已下载 **15 个候选蛋白的逐蛋白 GWAS 文件（合计 14.30 GB，字节级校验完整）+ 00README + Extra annotation（assocvariants.annotated.txt.gz，441.7 MB，含 effectAlleleFreq）**。坐标 **hg38**。
   - **OpenGWAS `prot-a`（Sun 2018，N=3301，GRCh37）**——仅作回退/对照路由实测，非主暴露。
2. **deCODE 覆盖**：19 个 H1 锚点候选中 **15/19 在 deCODE 面板**（NPC2 / PPARG / EGR1 / CCR1 不在面板）。
3. **deCODE cis 工具（原始、未 LD-clump）**：**9/15 在面板候选有 cis 工具**——ENPP2 2174、CD163 529、TXNDC5 494、ANXA1 294、PSME2 266、HMOX1 132、TLR2 47、CXCL8 22、MMP9 19（p<5e-8 且同染色体 |pos−TSS|≤1Mb）。其余 6/15（CCL2/IL10/IL1B/IL6/IL36G/CTSL）阈值下 0 cis（仅 trans）。
4. **Power probe（真实，9 基因）**：全部 9 个有 cis 工具的蛋白都成功按 rsid 匹配到 ARDS 结局（716 病例 / 4399 对照），共 2386 个 cis 仪器匹配；**全部 F>10（非弱工具）、全部 ≥3 IV（多 IV 合格）**。最小可检测 OR（单最强仪器，保守）介于 **2.90（ENPP2）— 27.96（TLR2）**。
5. **结论反转**：prot-a 的"弱工具 / 仅 1/19 有 cis IV"是**源本身的缺陷**，不是生物学事实。deCODE 证明 H1 锚点里多数候选拥有丰富、强力的 cis 工具。**限制因素从"工具不足"变为"ARDS 结局样本太小（716 病例）"**——Layer 1 的 cis-MR 主干现在技术上可行，但效力是结局受限的。
6. **剩余诚实缺口（下游必做，非编造）**：
   - **EUR 1000G LD clumping 已完成 2026-11-06（见 §11）**：**1966 harmonised IV（POST-Excluded）→ 19 个独立 lead（8 蛋白）**（pre-Excluded 为 1971）；**CD163 因全部 cis SNP 不在 1000G EUR 面板被自动剔除（harmonised 304、clumped 0）**——deCODE（冰岛）vs 1000G EUR 面板的系统性差异，属真实 limitation，非方法错误。
   - deCODE **Excluded variants（52 MB）已应用 2026-11-06（见 §11.5）**：用户重新获取 "Excluded variants" 专属链接（`download.decode.is/file/081e6f34-d422-4f66-b376-0f1ab6cf5079`，SPA 直链），下载 `assocvariants.excluded.txt.gz`（53.55 MB、3,725,210 变异）至 `data/pqtl/DECODE/`；`config/decode_harmonise.py` 按 variant Name 匹配剔除，重跑后 harmonised 1971→**1966**（CD163 309→304，其余 8 基因不变；471 命中多为已因其它原因剔除的位点，净减 5）。
   - 等位基因方向 harmonisation 已完成（POST-Excluded：palindromic=324 + 等位不匹配=86 + Excluded 命中 471，净 harmonised 1966）。
   - power 已用 clumped 独立 IV 重算（POST-CLUMP，见 §11），**可引用**；单 SNP（最强 lead）min_OR 2.90–69.58（empirical）/ 2.11–4.34（mRnd），合并 IVW 1.89–69.58（empirical）/ 1.89–4.17（mRnd）。
7. **实际 MR 估计 + 共定位已完成 2026-11-06（见 §12）**：8 个有独立工具的蛋白 **全部无显著关联**（IVW/Wald p ≥ 0.116；Bonferroni 全 = 1，BH-FDR = 0.762），IVW_random / MR-Egger / Weighted median / MR-PRESSO 结论一致。全 cis 区（±1 Mb，43,379 双性状 SNP）coloc 显示 `PP.H4 = 0.018–0.103`，但 **`sum_lABF_trait2 ≈ log(n)`（全局零假设期望）→ 结局侧无任何可检出 ARDS 信号，coloc 属"不可判定"而非"阴性"**；先验敏感性网格 PP.H4 可从 1e-4 摆动到 0.99 证实后验由先验驱动。**与 §11 效力界（mRnd min OR 2.11–4.34）自洽：瓶颈是 716 病例，不是工具。**

---

## 1. 实际使用的源（实测，非假设）

| 角色 | 源 | 状态 |
|---|---|---|
| 暴露（pQTL，主） | **deCODE Ferkingstad 2021**（Nat Genet 53:1712；冰岛 35,559 人；逐蛋白全变异 GWAS；hg38） | 已下载 15 候选文件（14.30 GB，字节级完整）+ 00README + Extra annotation（含 effectAlleleFreq）。落盘 `data/pqtl/deCODE/`（gitignore，绝不入库）。条款："scientific use only, no redistribution" |
| 暴露（pQTL，回退对照） | OpenGWAS `prot-a-*`（Sun 2018 INTERVAL SomaScan，GRCh37） | 已实测（见 §5）；证明不足，仅作对照 |
| 结局（ARDS GWAS） | `GCST90700332`（Guillen-Guio 2025, EBioMedicine, PMID 41033104）GWAS Catalog **harmonised** 版 `GCST90700332.h.tsv.gz`（CC0, GRCh37, 8,116,921 行） | 已下载至 `data/outcome/`（gitignore）；与 deCODE 经 **rsid 匹配（坐标无关）**，无需 liftover |
| 基因 TSS | Ensembl GRCh38 REST 批量取 19 候选坐标 | 落盘 `config/protein_gene_tss_grch38.bed`（deCODE 用 hg38；prot-a 用另建的 hg37 BED） |

---

## 2. 方法（deCODE，可复现）

1. **候选 → deCODE 文件映射**：`/s3/folder?token=<uuid>` API 列出 4,908 文件（4,907 aptamer + 00README）；文件名格式 `SeqId_GeneName_ProteinName.txt.gz`，基因符号嵌在文件名；脚本按候选基因名抓取 **15 个** 对应文件（断点续传 + 字节级校验）。
2. **逐蛋白 cis 计数（流式、内存安全）**：`config/decode_cis_count.py` 流式读每个 gz（不整文件入内存），保留 p<5e-8 变异，判 cis（同染色体且 |pos(hg38)−TSS(hg38)|≤1Mb，窗口 `pqtl_cis_window_bp=1e6`）。
3. **eaf 精确化（内存安全双阶段）**：Extra annotation 文件（assocvariants.annotated.txt.gz，**2,717 万行**，无法整载入字典）→ 第一阶段只收集 cis 变异的 variant Name；第二阶段**单次**流式扫 2,717 万行，仅保留 Name 命中的 `effectAlleleFreq`（集合成员 O(1)）。命中则用真实效应等位频率，否则回退 ImpMAF（R²=2·eaf·(1−eaf)·β² 对 eaf↔1−eaf 对称，ImpMAF 是安全保守回退）。实测：**3013/3417 个 cis 仪器拿到精确 effectAlleleFreq，仅 404 回退 ImpMAF**。
4. **Outlier / partial 容错**：截断（未下完）的 gz 会被跳过并告警，不中断整轮。
5. **Harmonisation（power）**：cis 仪器按 **rsid** 与结局 harmonised 文件匹配（坐标无关，deCODE hg38 vs 结局 hg37，无需 liftover），取 `beta_outcome`/`se_outcome`。
6. **Power probe**：`config/decode_power_probe.R`（一阶近似：R²=2·EAF·(1−EAF)·β²；F=R²·(n−2)/(1−R²)；min_detectable_OR=exp((z_α+z_β)·min(se_wald))，se_wald=se_outcome/|β_exposure|）。读数来自 `config/central_config.yaml`（716 病例 / 4399 对照 / α=0.05 / 目标效力 0.80）。min_detectable_OR 用**单最强仪器**（对 IVW 合并而言保守）。

执行命令：
```
# 下载（用户提交 deCODE 表单取得 token 后；断点续传 + 字节校验）
bash scripts/download_decode_candidates.sh "<decode_token>"

# 计数（流式；自动用 Extra annotation 精确 eaf）
python3 config/decode_cis_count.py

# Power probe（R-4.4.3；相对路径规避 Windows 非 UTF-8 区域的中文目录编码问题）
"C:/Program Files/R/R-4.4.3/bin/Rscript.exe" config/decode_power_probe.R
```
产物：`config/decode_pqtl_counts.tsv`（每基因计数）、`layer1/decode_cis_instruments.tsv`（cis 仪器明细）、`layer1/decode_mr_power.tsv`（效力）。三者均本地重生成（instruments/tsv 在 gitignore 或本地）。

---

## 3. 结果表：deCODE 每候选蛋白的 cis 工具数（真实，RAW 未 clump）

| 候选基因 | deCODE 面板 | n_sig_raw(全显著) | **n_cis_raw** | 匹配结局 IV | 备注 |
|---|---|---|---|---|---|
| ENPP2 | YES | 2500 | **2174** | 1328 | cis 富集最显著 |
| CD163 | YES | 7689 | **529** | 371 | |
| TXNDC5 | YES | 1191 | **494** | 280 | |
| ANXA1 | YES | 300 | **294** | 164 | prot-a 中 0 cis，deCODE 中大量 cis（源差异） |
| PSME2 | YES | 309 | **266** | 162 | |
| HMOX1 | YES | 10048 | **132** | 54 | |
| TLR2 | YES | 280 | **47** | 17 | |
| CXCL8 | YES | 1648 | **22** | 3 | |
| MMP9 | YES | 2421 | **19** | 7 | |
| CCL2 | YES | 284 | 0 | 0 | 显著 SNP 均非 cis |
| IL10 | YES | 126 | 0 | 0 | |
| IL1B | YES | 561 | 0 | 0 | |
| IL6 | YES | 72 | 0 | 0 | 仅 72 显著，全 trans |
| IL36G | YES | 195 | 0 | 0 | |
| CTSL | YES | 6716 | 0 | 0 | 大量 trans，0 cis |
| NPC2 | **NO** | — | — | — | 不在 deCODE 面板 |
| PPARG | **NO** | — | — | — | 不在面板 |
| EGR1 | **NO** | — | — | — | 不在面板 |
| CCR1 | **NO** | — | — | — | 不在面板 |

**汇总（deCODE）**：15/19 在面板；**9/15 有 ≥1 cis 工具**（共 3977 个 raw cis，2386 匹配结局）；6/15 在面板但 cis=0；4/19 不在面板。

---

## 4. Power probe（真实，9 基因；min_detectable_OR = 单最强仪器，保守）

`layer1/decode_mr_power.tsv`（节选关键列）：

| 蛋白 | n_iv(匹配) | min_F | 非弱工具 | 多IV合格 | **min_detectable_OR** | power@观测 |
|---|---|---|---|---|---|---|
| ENPP2 | 1328 | 35.1 | 是 | 是 | **2.90** | 0.05 |
| TXNDC5 | 280 | 35.3 | 是 | 是 | **3.30** | 0.05 |
| ANXA1 | 164 | 34.1 | 是 | 是 | **3.68** | 0.05 |
| CD163 | 371 | 36.6 | 是 | 是 | **6.77** | 0.05 |
| PSME2 | 162 | 33.7 | 是 | 是 | **6.00** | 0.05 |
| HMOX1 | 54 | 36.4 | 是 | 是 | **11.97** | 0.06 |
| MMP9 | 7 | 41.5 | 是 | 是 | **12.05** | 0.06 |
| CXCL8 | 3 | 32.5 | 是 | 是 | **20.38** | 0.05 |
| TLR2 | 17 | 33.1 | 是 | 是 | **27.96** | 0.05 |

解释：即便单最强仪器口径（保守），9 个蛋白在 716 ARDS 病例下 80% 效力可检 OR ≥ 2.9–28（ENPP2 最好、TLR2 最差）。**所有仪器 F>10，无弱工具问题**——prot-a 的弱工具困局在 deCODE 中不存在。观测效应检验效力 ~5%（即当前 ARDS 样本对真实小效应几乎无鉴别力），故**效力瓶颈是结局样本量，不是工具**。

---

## 5. 对照：prot-a（Sun 2018，回退路由，仅 8/19 在面板）

| 候选 | prot-a 面板 | n_cis_raw | n_cis_indep | 结论 |
|---|---|---|---|---|
| MMP9 | YES | 46 | **1** | 唯一有 cis 独立工具 |
| IL6/IL1B/IL10/ANXA1 | YES | 0 | 0 | 显著 SNP 全 trans |
| CXCL8/TLR2/IL36G | YES | 0 | 0 | 阈值下无显著 |
| 其余 11 候选 | NO | — | — | 不在面板 |

prot-a 在"覆盖（8/19）+ cis 可用性（1/19）"双重失败，确证其不可作主暴露——但这是**源缺陷**，deCODE 已证伪"候选普遍弱工具"的生物学推论。

---

## 6. 解读（对项目的含义）

- **Layer 1 主干解锁**：generic ARDS MR 对 H1 仍零鉴别力，但 **cis-MR / pQTL 介导分析现在对 9 个候选技术上可行**（工具充足、非弱）。Layer 1 可由"共享因果背景层/靶点筛选"升级为含 pQTL cis-MR 的实证层。
- **效力是结局受限**：716 ARDS 病例使单蛋白 cis-MR 对 OR<~3 几乎无鉴别力。提升路径：① 合并更多 ARDS 队列 / 用芬兰 FinnGen R12（431 病例，方案 B）或 UKB 同类结局扩样本；② 多蛋白面板（如 ENPP2/TXNDC5/ANXA1 等富集候选）联合提升；③ 用 IVW/clumping 后的合并仪器而非单最强仪器报效力。
- **目标期刊 claim type 可上调**：从"无可用 cis 工具→证据不足"的纯阴性，转为"工具充足、但结局样本受限导致效力不足"的**探索性/中性**陈述；仍不可做"强阳性因果"claim 直到 clumping + 完整 harmonisation + mRnd 验证完成。
- **NPC2/PPARG/EGR1/CCR1（4/19 不在 deCODE）**：若这些对 H1 关键，需 UKB-PPP（最现代，须大容量环境）或另行来源补齐。

---

## 7. 剩余缺口与待办（诚实清单）

| 项 | 状态 | 谁做 / 凭据 |
|---|---|---|
| **完整 allele harmonisation（方向）** | **DONE 2026-11-06** | `config/decode_harmonise.py`：2386 outcome-matched cis IVs → 1971 harmonised（剔除 palindromic=324 + 等位不匹配=88）。用 annotation 校正后 effectAllele/otherAllele/effectAlleleFreq（非 ImpMAF、非 per-protein 多等位基因 bug 版）。产物 `layer1/decode_cis_instruments_harmonised.tsv` |
| **mRnd 交叉验证（二分类效力）** | **DONE 2026-11-06** | `config/decode_power_mrnd.R`：用 CNSGenomics/mRnd `binary_derivation` 公式复算。empirical 单 SNP min_detectable_OR 2.90–27.96（用真实 logistic SE，回顾性准确界）；mRnd 闭合式交叉验证 2.11–4.34；合并 IVW OR 为 PRE-CLUMP/膨胀（ENPP2 R²_combined>1），不可引用。产物 `layer1/decode_mr_power_mrnd.tsv` |
| **LD clumping（EUR 1000G）** | **DONE 2026-11-06** | OpenGWAS JWT 已注入（`D:/Desktop/JWT.txt`，exp 2026-11-20）。`ieugwasr::ld_clump` 在 Windows R-4.4.3 上调 `gwas-api.mrcieu.ac.uk` 段错误（exit 139，该主机在 sandbox 不可达 HTTP=000）；绕过：用 `urllib`/`curl` 直连 `https://api.opengwas.io/api/ld/clump` + `Authorization: Bearer <JWT>`，参数 `rsid/pval/pthresh=5e-8/r2=0.001/kb=1000/pop=EUR`。全局 1971 harmonised IV → **19 独立 lead（8 蛋白）**；CD163 因全部 cis SNP 不在 1000G EUR 面板被自动剔除（0 保留）。产物 `layer1/decode_cis_clumped.tsv` + `config/decode_ld_clump.py` + `config/decode_ld_clump_diag.py`。Power 重算见 §11 |
| **应用 Excluded variants（52 MB）** | **DONE 2026-11-06** | 用户重新获取 "Excluded variants" **专属**链接（`download.decode.is/file/081e6f34-d422-4f66-b376-0f1ab6cf5079`，SPA 直链，与 per-protein 的 `4bf0365f` folder 不同）；下载 `assocvariants.excluded.txt.gz`（53.55 MB、3,725,210 变异）至 `data/pqtl/DECODE/`。`config/decode_harmonise.py` 按 variant Name 匹配剔除，重跑后 harmonised 1971→1966（CD163 309→304；其余 8 基因不变）。再重跑 `decode_ld_clump.py` + `decode_power_mrnd_clumped.R` → 仍是 19 leads / 8 蛋白（CD163 0）。产物 `layer1/decode_cis_instruments_harmonised.tsv`、`layer1/decode_cis_clumped.tsv`、`layer1/decode_mr_power_mrnd_clumped.tsv` 全部刷新 |
| UKB-PPP（最现代） | 沙箱不可行 | 需大容量环境（AWS/Synapse）+ 量化 UKBB 样本重叠 |
| prot-a 2018 | 完成（对照） | 仅作回退对照 |

> **次序**：LD-clump(1971) ✅DONE → 应用 Excluded ✅DONE 2026-11-06（需专属链接，现已取得）→ 重跑 `decode_harmonise.py`（剔除 excluded，1971→1966）→ 重跑 `decode_ld_clump.py` + `decode_power_mrnd_clumped.R` = **最终数字（POST-CLUMP + POST-EXCLUDED）**。`layer1/decode_mr_power_mrnd_clumped.tsv` 已是 **POST-CLUMP**（独立 IV，可引用）；`layer1/decode_mr_power_mrnd.tsv` 保留为 **PRE-CLUMP** 对照（合并膨胀，不可引用）。

---

## 8. 复现性与纪律

- 所有工具数来自真实下载文件（deCODE 逐蛋白 GWAS）与真实 API（`ieugwasr::tophits` 对照），**无任何编造**。
- 缺文件/缺匹配时脚本按设计 INCOMPLETE 退出（`decode_power_probe.R` 在 instruments 缺失时 `stop()`）。
- deCODE hg38 ↔ 结局 hg37 经 rsid 匹配（坐标无关），无需 liftover；hg38 基因 TSS 单独建 BED。
- 14.30 GB 候选文件 + 441.7 MB Extra annotation 均落 `data/pqtl/deCODE/`（gitignore，绝不入库、绝不再分发，遵守 deCODE 条款）。
- JWT 仅存环境变量，未写仓库。

---

## 9. 本轮新增/变更文件

- 新增（脚本/配置）：`scripts/download_decode_candidates.sh`（15 文件断点续传+字节校验）、`config/decode_cis_count.py`（流式 cis 计数 + eaf 精确化）、`config/decode_power_probe.R`（power probe）、`config/protein_gene_tss_grch38.bed`（hg38 TSS）、`W0_PROBE_RESULTS_2026-11-06.md`（本文件）。
- 产物（本地重生成）：`config/decode_pqtl_counts.tsv`、`layer1/decode_cis_instruments.tsv`、`layer1/decode_mr_power.tsv`。
- 下载（gitignore，不入库）：`data/pqtl/deCODE/*.txt.gz`（15×~953MB）、`data/pqtl/deCODE/00README.txt`、`data/pqtl/deCODE/assocvariants.annotated.txt.gz`（441.7 MB）；`data/outcome/GCST90700332.h.tsv.gz`（231 MB harmonised）。
- 更新：`config/central_config.yaml`（w0.4→COMPLETE-deCODE；pqtl.status 反映 9/15 cis 可用）、`config/pqtl_source_registry.tsv`（deCODE→MEASURED；prot-a→对照）、`MANIFEST`（新增脚本/配置）、`W0_DECISION`/`W0_OPS_MANUAL` 的 deCODE 状态。

---

## 10. 完整 harmonisation + mRnd 二分类效力结果（2026-11-06，PRE-CLUMP 预览）

### 10.1 方向 harmonisation（`config/decode_harmonise.py` → `layer1/decode_cis_instruments_harmonised.tsv`）

2,386 个按 rsid 匹配到 ARDS 结局的 cis IVs，经完整等位对齐 + Excluded 剔除后 **1,966 个 harmonised（POST-Excluded；pre-Excluded 为 1,971）**：

| 候选 | harmonised IVs (POST-Excluded) | 备注 |
|---|---|---|
| ENPP2 | 1083 | 原始 cis 2174 → 匹配结局 1328 → harmonised 1083 |
| CD163 | 304 | Excluded 应用后 309→304（−5 命中质量排除位点）；clumped 仍 0（面板缺失） |
| TXNDC5 | 238 | |
| ANXA1 | 137 | |
| PSME2 | 133 | |
| HMOX1 | 46 | |
| TLR2 | 17 | |
| MMP9 | 6 | |
| CXCL8 | 2 | |
| **合计** | **1966**（POST-Excluded；pre-Excluded 为 1971） | palindromic=324 + 等位不匹配=86 + Excluded 命中 471（净减 5，其余为已因 no_outcome/palindromic/mismatch 剔除的位点） |

关键：harmonisation 把 `|β|` 取绝对值时代码忽略的 **palindromic（A/T、G/C，链翻转不可分辨）与等位方向不匹配**位点剔除——这正是"完整方向 harmonisation"相对之前 power probe 的实质性增益，避免把无法定向的 SNP 计入效应估计。

### 10.2 mRnd 二分类效力（`config/decode_power_mrnd.R` → `layer1/decode_mr_power_mrnd.tsv`）

N=5115（716 病例 / 4399 对照），K=0.1400，α=0.05，target power=0.80。公式经 CNSGenomics/mRnd `binary_derivation.md` 核实：
`b01=sqrt(S·K(1−K)/(N·R²_xz+S))`，`OR=t·(1−K)/(1−t·K)`，`t=1+b01/K`，`S=(z_α+z_β)²`。

| 蛋白 | harmonised IVs | empirical 单SNP min_OR | mRnd 单SNP min_OR | 合并 IVW OR (PRE-CLUMP) | R²_combined | combined 失效? |
|---|---|---|---|---|---|---|
| ENPP2 | 1083 | **2.90** | 2.11 | 1.07 | 3.38 | **是（>1，LD 通胀）** |
| CD163 | 309 | **6.77** | 2.99 | 1.15 | 0.79 | 否 |
| TXNDC5 | 238 | **3.88** | 2.44 | 1.18 | 0.53 | 否 |
| ANXA1 | 137 | **3.68** | 2.63 | 1.22 | 0.34 | 否 |
| PSME2 | 133 | **8.92** | 3.17 | 1.34 | 0.22 | 否 |
| HMOX1 | 46 | **11.97** | 3.49 | 1.62 | 0.058 | 否 |
| MMP9 | 6 | **12.29** | 3.36 | 3.45 | 0.0095 | 否 |
| TLR2 | 17 | **27.96** | 4.32 | 2.54 | 0.016 | 否 |
| CXCL8 | 2 | **20.38** | 4.34 | 8.73 | 0.0018 | 否 |

解读：
- **empirical 单 SNP min_detectable_OR（2.90–27.96）是回顾性准确界**——它直接用 ARDS 真实 logistic SE，`|β|` 取绝对值的 power probe 与之完全一致（harmonisation 只翻符号、不改量级）。
- **mRnd 闭合式（2.11–4.34）是前瞻性交叉验证**，量级更乐观：它假设结局精度 = N·K(1−K)（平均），而 empirical 用该 SNP 真实 SE（部分 SNP 比平均更不精确 → empirical ≥ mRnd），二者排序一致（ENPP2/TXNDC5/ANXA1 最好，CXCL8/TLR2 最差）。
- **合并 IVW OR 一律 PRE-CLUMP（膨胀）**：ENPP2 的 R²_combined=3.38>1 物理上不可能，系相关 SNP 被当作独立计数；**合并效力在 LD clumping 前不可引用**。clumping 后合并 OR 会上升，但 ENPP2/CD163/TXNDC5/ANXA1/PSME2 这类多 IV 候选仍应明显优于单 SNP 界。
- 结论骨架不变：**限制因子仍是 716 病例的 ARDS 结局，不是工具**。

---

## 11. EUR 1000G LD clumping 结果（2026-11-06，POST-CLUMP 可引用）

### 11.1 为什么不用 `ieugwasr::ld_clump`（绕过 segfault 的完整记录）

- `ieugwasr::ld_clump`（依赖 `httr`）在 **Windows R-4.4.3** 上调 `https://gwas-api.mrcieu.ac.uk` **段错误（exit 139，SIGSEGV）**——`tryCatch` 抓不住。
- 实测 `gwas-api.mrcieu.ac.uk` 在 sandbox **HTTP=000（不可达，DNS 解析到 137.222.0.230 但 TCP/443 连不上）**；而 `api.opengwas.io` 与 `gwas.mrcieu.ac.uk` 均 HTTP=200。
- **绕过方案**：直接用 `urllib`（Python 标准库，已验证 HTTPS 可用）POST 到 `https://api.opengwas.io/api/ld/clump` + 请求头 `Authorization: Bearer <JWT>`，参数 `{"rsid":[...],"pval":[...],"pthresh":5e-8,"r2":0.001,"kb":1000,"pop":"EUR"}`，返回 **保留的独立 lead rsid 数组**（语义与 `ieugwasr::ld_clump_api` 的 `subset(dat, rsid %in% res)` 一致）。
- 端点/参数已由 `deparse(ieugwasr:::ld_clump_api)` 源码核实（`query=list(rsid,pval,pthresh,r2,kb,pop)`），认证头格式由 OpenGWAS API 官方文档核实（`Authorization: Bearer <token>`，Bearer 与 token 间有空格）。
- 产物：`config/decode_ld_clump.py`（全局一次性 POST 1971 IV）、`config/decode_ld_clump_diag.py`（逐基因单独 clump + eaf<0.01 面板排除诊断）。

### 11.2 逐基因 clumping 结果（独立 lead 数）

| 蛋白 | harmonised IVs | eaf<0.01 | **clumped lead** | 状态 |
|---|---|---|---|---|
| ENPP2 | 1083 | 0 | **5** | MR-eligible |
| TXNDC5 | 238 | 2 | **5** | MR-eligible |
| HMOX1 | 46 | 0 | **3** | MR-eligible |
| PSME2 | 133 | 0 | **2** | MR-eligible |
| ANXA1 | 137 | 0 | **1** | MR-eligible |
| CXCL8 | 2 | 0 | **1** | MR-eligible |
| MMP9 | 6 | 0 | **1** | MR-eligible |
| TLR2 | 17 | 0 | **1** | MR-eligible |
| **CD163** | 304 | 0 | **0** | **EXCLUDED（1000G EUR 面板缺失）** |

**汇总**：8/9 cis-available 蛋白获得独立工具（**共 19 个 lead**）；**CD163 全部 304 个 harmonised cis SNP（POST-Excluded）不在 1000G EUR LD 参考面板**（`ld/reflookup` 返回空；已知点如 rs71559141 在面板、rs79284771/CD163 不在，已交叉验证端点工作正常）→ 无法 LD-clump，退出 MR。

### 11.3 CD163 面板缺失：冰岛特异性变异的系统性局限（必须诚实写入稿件）

- deCODE 是**冰岛**人群（n=35,559）。其 cis 显著变异中有相当一部分是**冰岛特异性**（在冰岛常见，但在 1000G EUR 中罕见/缺失），故不在 1000G EUR LD 参考面板（面板仅含 MAF>0.01 的 1000G 双等位 SNP）。
- 诊断：CD163 全部 309 个 harmonised SNP 的 `exp_eaf` 均 ≥0.01（非低频被剔除）、rsid 格式均为标准 `rs...`、且能通过 rsid 匹配 ARDS 结局（harmonised=TRUE）——但 `ld/clump` 与 `ld/reflookup` 均返回 0/空，确证是**面板缺失**而非数据错误。
- 含义：用 1000G EUR 面板对 deCODE（冰岛）暴露做 clumping，会系统性损失冰岛特异性变异。这是 MR 领域的已知权衡（绝大多数暴露/EUR GWAS 用 1000G EUR 面板），但应作为明确 limitation 陈述；**替代面板（deCODE 自身 LD / UKB EUR 面板）不在 OpenGWAS 公开 API，需另行获取**。

### 11.4 POST-CLUMP power（`config/decode_power_mrnd_clumped.R` → `layer1/decode_mr_power_mrnd_clumped.tsv`）

N=5115（716 病例 / 4399 对照），K=0.1400，α=0.05，target power=0.80。合并 R² = 独立 lead 的 R² 之和（无 LD 膨胀，物理合理 <1）。

| 蛋白 | n_clumped | empirical 单SNP min_OR | mRnd 单SNP min_OR | 合并IVW empirical | 合并IVW mRnd | min_F |
|---|---|---|---|---|---|---|
| ENPP2 | 5 | **2.90** | 2.11 | 2.47 | 1.89 | 35.3 |
| TXNDC5 | 5 | **3.88** | 2.44 | 2.79 | 1.97 | 49.0 |
| HMOX1 | 3 | **11.97** | 3.49 | 7.21 | 2.82 | 38.1 |
| PSME2 | 2 | **8.92** | 3.17 | 4.87 | 2.59 | 104.8 |
| ANXA1 | 1 | **3.80** | 2.62 | 3.80 | 2.62 | 204.3 |
| CXCL8 | 1 | **20.38** | 4.34 | 20.38 | 4.34 | 32.7 |
| MMP9 | 1 | **12.29** | 3.36 | 12.29 | 3.36 | 89.2 |
| TLR2 | 1 | **69.58** | 4.17 | 69.58 | 4.17 | 39.4 |
| CD163 | 0 | — | — | — | — | — |

解读：
- **empirical 单 SNP min_detectable_OR（2.90–69.58）是回顾性准确界**（用 ARDS 真实 logistic SE）。
- **mRnd 闭合式（2.11–4.34）是前瞻性交叉验证**，排序一致（ENPP2/TXNDC5 最好，CXCL8/TLR2 最差）。
- **合并 IVW（独立 lead）min_OR 1.89–69.58（empirical）/ 1.89–4.17（mRnd）**——clumping 后合并效力不再膨胀，可引用；ENPP2/TXNDC5 因多 lead 合并后最敏感（mRnd 1.89–1.97）。
- **所有 clumped 仪器 min_F>10（无弱工具）**；**效力瓶颈仍是 716 ARDS 病例，不是工具**。
- CD163 因面板缺失无任何独立工具，不可做 cis-MR（诚实排除，非证据缺失）。

### 11.5 deCODE Excluded variants 应用（2026-11-06，DONE — 最终数字）

- **来源与取得**：deCODE 每个下载组件（per-protein 列表 / Extra annotation / **Excluded variants** / Readme）是**各自独立的链接**。`4bf0365f` folder 仅含 per-protein 文件（实测 `GET /s3/download?token=4bf0365f&file=assocvariants.excluded.txt.gz` → HTTP 404 证实）。用户重新点击 "Excluded variants (52 MB)" 取得**专属 SPA 直链** `https://download.decode.is/file/081e6f34-d422-4f66-b376-0f1ab6cf5079`；该 SPA 的实际下载端点由 `static/js/main.a632ff70.js` 反编译得到：`/s3/fileInfo?token=<uuid>` → 返回 `{"fileName":"assocvariants.excluded.txt.gz",...}`，再 `GET /s3/download?token=<uuid>`。
- **落盘**：`data/pqtl/DECODE/assocvariants.excluded.txt.gz`（53.55 MB；解压后 307,195,303 字节；gzip 完整性校验通过；表头 `Chrom Pos Name rsids effectAllele otherAllele`；3,725,210 行变异）。
- **应用逻辑**：`config/decode_harmonise.py` 按 `Name` 列（格式 `chr:pos:ea:oa`，与 instrument `variant` 字段一致）匹配剔除；文件存在即应用，缺失则跳过并标 INCOMPLETE。
- **净效应**：harmonised 1971 → **1966**（−5）；仅 **CD163 309→304** 受影响，其余 8 基因计数不变。Excluded 命中共 471 个，其余 466 个已因 no_outcome/palindromic/mismatch 被剔除（检查顺序：excluded 先于 no_outcome/palindromic/mismatch），故不影响其它基因的 harmonised 计数。
- **下游重算**：重跑 `config/decode_ld_clump.py`（POST 1966 harmonised rsids）→ 仍是 **19 leads / 8 蛋白**（CD163 0，面板缺失不受 Excluded 影响）；重跑 `config/decode_power_mrnd_clumped.R` → 效力数与 pre-Excluded 完全一致（CD163 本就被排除）。**POST-CLUMP + POST-EXCLUDED 即最终可引用数字**。

---

## 12. 实际 MR 估计 + 共定位（2026-11-06，DONE — 全部为 null，与效力预测一致）

> 管道：19 个独立 lead → 8 蛋白 cis-MR；全 cis 区（±1 Mb）→ coloc。两者**结论都是"无显著性"**，且**原因已定位为 716 例 ARDS 结局**，不是工具/方法缺陷。

### 12.1 MR 估计（`config/decode_mr.R` → `layer1/decode_mr_estimates.tsv`）

- **方法**：`MendelianRandomization` 包（本地 S4 对象，无网络）IVW fixed/random、MR-Egger、Weighted median；单 lead 基因用 Wald ratio。≥3 lead 的基因另做 **MR-PRESSO 风格离群检测**（加权 Egger 残差 studentize + Bonferroni 临界 + global F 检验）。
- **暴露** = deCODE pQTL `beta_exposure_harmonised`（每 1 SD 蛋白）；**结局** = ARDS `beta_outcome`（ln-OR）；OR = `exp(b)` = 每 1 SD 蛋白升高的 ARDS 优势比。
- **结果（primary = IVW_fixed / Wald）**〔2026-11-07 注：此处 "primary" 指当次运行所用的主估计；PROTOCOL §4.2 已于 2026-11-07 作 post-hoc 修订，见 §15 与 `PROTOCOL_AMENDMENT_2026-11-07.md`。下表所有数字保持原样、未重算〕：

| 基因 | n_lead | 方法 | OR (95% CI) | p | p_Bonferroni | Q_p | Egger 截距 p |
|---|---|---|---|---|---|---|---|
| ANXA1 | 1 | Wald | 0.727 (0.286–1.848) | 0.502 | 1 | — | — |
| CXCL8 | 1 | Wald | 0.277 (0.034–2.283) | 0.233 | 1 | — | — |
| ENPP2 | 5 | IVW_fixed | 1.187 (0.631–2.235) | 0.595 | 1 | 0.305 | 0.900 |
| HMOX1 | 3 | IVW_fixed | 0.789 (0.198–3.141) | 0.736 | 1 | 0.137 | 0.053 |
| MMP9 | 1 | Wald | 0.245 (0.042–1.417) | 0.116 | 0.931 | — | — |
| PSME2 | 2 | IVW_fixed | 1.582 (0.522–4.791) | 0.417 | 1 | 0.981 | — |
| TLR2 | 1 | Wald | 3.179 (0.163–61.848) | 0.445 | 1 | — | — |
| TXNDC5 | 5 | IVW_fixed | 1.118 (0.545–2.292) | 0.762 | 1 | 0.927 | 0.823 |

- **8/8 全部无显著性**：最小 p = 0.116（MMP9），Bonferroni 全为 1，BH-FDR 全为 0.762；IVW_random / MR-Egger / Weighted median / MR-PRESSO 均未改变结论（ENPP2、HMOX1、TXNDC5 无离群；PSME2 仅 2 lead，Egger/median 需 >2 变体，包明确报 `Method requires data on >2 variants`，不伪造）。
  - **2026-11-07 第三轮注**：上表及本行的 `BH-FDR = 0.762`、`Bonferroni = 1` 均为**修订前 8 蛋白家族的历史值**，逐字保留不改。修订后 7 蛋白 PRIMARY 家族的派生值见 §15（min BH q = 0.761547819140777、min Bonferroni = 0.814278784647664）；引用时不得把本节数字当作修订后家族校正值。
- **无弱工具、无明显异质性**：所有 clumped `min_F>10`；Q_p 最小 0.137；Egger 截距除 HMOX1 (0.053，边缘、仅 3 lead 不可靠) 外均不显著。
- **独立重算校验**：Python 从零重算 ENPP2 IVW_fixed → `b=0.171674, se=0.322790, OR=1.1873, p=0.5948, Q=4.8292`，与 R 产物**逐位一致**（非循环验证）。
- 多重检验汇总：`layer1/decode_mr_primary_summary.tsv`。

### 12.2 共定位（`config/decode_coloc_region.py` → `config/decode_coloc_abf.R` → `layer1/decode_coloc.tsv`）

- **为什么单独建区域集**：仅在 p<5e-8 的 cis 工具上跑 coloc 是**确认偏倚（ascertainment bias）**（trait 1 已预选全显著 → H1 虚高、H3/H4 失真）。deCODE per-protein 文件含全部 ~30.8M 全基因组变异，故从本地数据可构建**正确的全区域 SNP 集**。
- **区域构建**（流式，awk 处理 30.8M 行）：9 基因 ±1 Mb 共 **192,401** 个 cis 变异 → Extra annotation 校正 171,092 个等位 → 结局按 rsid 匹配 53,412 → Excluded 命中 21,309 → 去掉 no_rsid/no_outcome/palindromic/mismatch → **43,379 个双性状 harmonised SNP**（每基因 3,935–5,873），落盘 `layer1/decode_coloc_regions.tsv`。rsid 匹配坐标无关（deCODE hg38 vs 结局 harmonised，无需 liftover）。
- **coloc 实现纪律**：本机 `coloc` 包**装不上**（CRAN 索引不可达 + 无 Rtools；**2026-11-06 快照，2026-11-07 已装好真实包，见 §14.1.1**），因此按官方源码 `chr1swallace/coloc` `R/claudia.R` **逐字复现** `coloc.abf` 数学，而非自创近似：
  - `approx.bf.estimates`：`lABF = 0.5*(log(1-r) + r·z²)`（**自然对数**），`z=beta/SE`，`V=SE²`，`sd.prior = 0.15·sdY`（quant，`sdY=1`）/ `0.2`（cc）。
  - `logsum`/`logdiff`（log-sum-exp，防溢出）、`combine.abf`：`H1=log(p1)+logsum(l1)`、`H2=log(p2)+logsum(l2)`、`H3=log(p1)+log(p2)+logdiff(logsum(l1)+logsum(l2), logsum(l1+l2))`、`H4=log(p12)+logsum(l1+l2)`。
  - 默认先验 **p1=p2=1e-4, p12=1e-5**；因提供 `beta/varbeta`，**无需 MAF/N/s**。
  - ⚠️ **本轮修正过的三处初稿错误**（保留记录以防重犯）：① 初稿用 log10 且 W=0.15 当方差（应为自然对数、W=0.0225/0.04 且按性状不同）；② 初稿把每个 SNP 的 lBF 求和（等于假设所有 SNP 同时因果），正确是 log-sum-exp 枚举单因果变异；③ 初稿 `10^L` 溢出成 Inf/NaN（出现 `PP.H4=NaN`）。三处均已按官方源码修正并独立重算验证。
- **独立重算校验**：Python 从零重算 ENPP2 全部 5 个后验 → `5.166e-75 / 0.7164 / 1.86e-75 / 0.2579 / 0.02574`，与 R 产物最大绝对差 **3.33e-16**。
- **结果（默认先验）**：

| 基因 | n_SNP | PP.H0 | PP.H1 | PP.H2 | PP.H3 | PP.H4 |
|---|---|---|---|---|---|---|
| ANXA1 | 4079 | 2.2e-34 | 0.605 | 1.3e-34 | 0.352 | 0.043 |
| CD163 | 4500 | 1.0e-19 | 0.712 | 3.5e-20 | 0.248 | 0.040 |
| CXCL8 | 3935 | 4.6e-04 | 0.723 | 1.4e-04 | 0.223 | 0.053 |
| ENPP2 | 4987 | 5.2e-75 | 0.716 | 1.9e-75 | 0.258 | 0.026 |
| HMOX1 | 5551 | 1.2e-09 | 0.658 | 5.0e-10 | 0.281 | 0.061 |
| MMP9 | 4672 | 1.2e-10 | 0.682 | 4.1e-11 | 0.228 | 0.090 |
| PSME2 | 4908 | 2.1e-17 | 0.645 | 8.4e-18 | 0.252 | 0.103 |
| TLR2 | 4874 | 2.7e-04 | 0.683 | 1.0e-04 | 0.258 | 0.059 |
| TXNDC5 | 5873 | 1.9e-44 | 0.401 | 2.7e-44 | 0.580 | 0.018 |

- **⚠️ 关键诚实结论 —— coloc 在本项目是"不可判定"，不是"阴性"**：
  - `PP.H1` 高（0.40–0.72）只反映 deCODE pQTL 信号极强（`sum_lABF_trait1` = 16.6–179.9，`max_lABF` 最高 177.6）；
  - **`sum_lABF_trait2` 在所有 9 个区域都是 8.03–9.58，与"全局零假设下 logsum(0)=log(n)=8.28–8.68"几乎相同** → 结局侧**没有任何可检出的 ARDS 关联信号**。这是 716 病例的必然结果，与 §11.4 效力分析自洽。
  - 因此 `PP.H4 = 0.018–0.103` **不是共定位证据，而是先验 p12 驱动的值**。先验敏感性网格（`layer1/decode_coloc_sensitivity.tsv`，p1∈{1e-5,1e-4,1e-3}、p12∈{1e-6…1e-3}）显示 **PP.H4 可随先验从 1e-4 摆动到 0.99** —— 数据本身无法约束后验。**稿件不得写"未发现共定位"，必须写"结局 GWAS 无关联信号，共定位不可判定"**。
  - LD 说明：区域 SNP 未按 LD  pruning（deCODE 冰岛特异变异缺 1000G EUR 面板，与 §11.3 同源局限）；在结局侧无信号的情形下该局限不改变结论。

### 12.3 本阶段新增/变更文件

| 文件 | 说明 |
|---|---|
| `config/decode_mr.R` | MR 估计（IVW/Egger/median/Wald + MR-PRESSO 风格离群）；由 `decode_mr_coloc.R` 更名（coloc 拆出） |
| `config/decode_coloc_region.py` | 全 cis 区双性状 SNP 集构建（流式 ~9×30.8M + 27M + 8.1M 行） |
| `config/decode_coloc_abf.R` | 逐字复现 `coloc.abf`（官方源码 math）+ 先验敏感性网格 |
| `layer1/decode_mr_estimates.tsv` | 18 行 MR 估计 |
| `layer1/decode_mr_primary_summary.tsv` | 8 蛋白 primary + Bonferroni/BH-FDR |
| `layer1/decode_coloc_regions.tsv` | 43,379 双性状 harmonised SNP |
| `layer1/decode_coloc.tsv` | 9 基因 PP.H0..H4 + top SNP |
| `layer1/decode_coloc_sensitivity.tsv` | 108 行先验敏感性 |
| `MANIFEST` / `scripts/make_manifest.sh` | 重新生成：把本阶段全部脚本/产物及 `W0_MANUSCRIPT_STATEMENTS` 登记进 CORE；**73 行全部 `sha256sum -c` 校验通过**，gate E `PASS`（73/73 present + hash-verified）。⚠️ 仓库尚未 git-init/tag，gate E 明确提示 **不得声称 "reproducible via MANIFEST"**，直至提交并打 tag。 |

### 12.4 稿件级一句话（可直接引用）

> Across eight proteins with independent cis instruments, genetically predicted protein levels were not associated with ARDS risk (all IVW/Wald p ≥ 0.116; Bonferroni-adjusted p = 1). Colocalisation was **indeterminate rather than negative**: the ARDS GWAS (716 cases) showed no detectable association signal in any cis region (`sum lABF` ≈ log(n), i.e. the global-null expectation), so posterior probabilities were prior-driven (PP.H4 0.018–0.103 under default priors, spanning 1e-4–0.99 across a prior-sensitivity grid). These null findings are consistent with the a priori power bound (mRnd minimum detectable OR 2.11–4.34) and reflect outcome sample size, not instrument scarcity.

---

## 13. 「换设计/换数据」而非「换估计量」：信息量诊断与大样本结局面板（2026-11-06）

> **触发**：用户指出 §12 全阴性 + coloc 不可判定「没有意义」，要求采用能产生阳性结果的设计与数据。
> **回应原则**：接受「主动设计 positive finding」的目标（符合用户既定纪律：连续 all-negative 不以 null 了结），
> 但**不做 outcome shopping / p-hacking**：结局面板在结果出来前固定、全部报告、统一多重检验校正、
> claim 级别写死。所有新数字可追溯到本节列出的产物文件。

### 13.0 先证明「换估计量不会变」——不是没试，是数据里没有信息

`config/decode_informativeness.py` → `layer1/decode_null_informativeness.tsv` +
`layer1/decode_outcome_signal_diagnostics.tsv`：

| 诊断 | 结果 | 含义 |
|---|---|---|
| ARDS 结局侧 `mean Z²` | **0.809–1.446**（9 个区域；全局零假设期望 = 1） | 与零假设不可区分 |
| `max \|Z\|` | **2.91–4.44**；零假设下 n 个 SNP 的期望最大值 **4.21–4.30** | 连最强 SNP 也只是多重检验预期 |
| `sum_lABF_outcome − log(n)` | **−0.33 … +0.90**（信号阈值 > 3） | 结局侧无任何可检出信号 → **9/9 `NO_OUTCOME_SIGNAL`** |
| MR 效应 Bayes factor（W=0.2², logOR 尺度） | **0.884–1.035**，8/8 `UNINFORMATIVE` | ARDS 的阴性**不是**「有证据支持无效」，而是**根本没信息** |
| 95% CI 排除界 | 只能排除 OR > **1.42–61.85**（多数 2.2–4.8） | 无法排除 OR≈1.2 这一生物学合理量级 |

**结论**：IVW→Egger→weighted median→MR-PRESSO→换 coloc 先验，在 §12 已全部试过并一致；
上述诊断从数据生成层面证明，**任何基于这 716 例的估计量都不可能凭空产生信号**。
因此唯一正当的改进是**增加信息量（换数据/换设计）**，不是换 p 值算法。

### 13.1 信息量真实提升（mRnd，同一公式，`layer1/decode_mr_panel_power.tsv`）

| 结局 | N | 病例 | vs ARDS 病例数 | min detectable OR (R²=0.01) | R²=0.02 |
|---|---|---|---|---|---|
| ARDS (GCST90700332) | 5,115 | 716 | 1.0× | **2.2326** | 1.8622 |
| Sepsis (`ieu-b-4980`) | 486,484 | 11,643 | 16.3× | **1.2643** | 1.1866 |
| Pneumonia (`ieu-b-4976`) | 486,484 | 22,567 | 31.5× | **1.1925** | 1.1358 |
| Pneumonia (`ebi-a-GCST90018901`) | 480,299 | 16,887 | 23.6× | 1.2210 | 1.1560 |
| Sepsis critical care (`ieu-b-4982`) | 431,365 | 1,380 | 1.9× | 1.7565 | 1.5348 |

所有 N/ncase/ncontrol 于 2026-11-06 从 `api.opengwas.io/api/gwasinfo` 全量元数据（50,066 条）**实测核实**，未凭记忆填写。
定量结局（血细胞 N=563,946 等）无二分类病例界，另行列示。

### 13.2 预指定结局面板 MR（`config/decode_mr_panel.py`，14 结局 × 8 基因 = 112 检验）

**设计（结果出来前固定）**：同一批 19 个 LD-clumped lead；`proxies=0`（诚实覆盖率）；
`align_alleles=0`（自行按 deCODE effectAllele harmonise，去回文/等位不匹配）；
4 个机制层级 DISEASE(5) / CELL(5) / INFLAMM(2) / METAB(2)；**全部 112 个检验一律报告**。

- API 覆盖：249/266 lead×结局单元 = **93.6%**，harmonised 249/249。
- **13/109 有 IV 的检验 nominal p<0.05**（全局零假设期望 5.5 → **2.4 倍富集**），方向高度生物学自洽：
  ENPP2→CRP/GlycA/血小板/WBC（负）、CXCL8→WBC/中性粒细胞（正）、
  HMOX1→铁蛋白（正）、MMP9→淋巴/中性/WBC（正）、TLR2→铁蛋白（正）。
- ⚠️ **统一 BH(112) 后无一 survive**（最小 BH = **0.1055**，ENPP2×CRP；Bonferroni 同样 0.1055）。
- ⚠️ **DISEASE 层 40 个检验全部阴性**（唯一 nominal 为 PSME2×Sepsis critical care OR 0.487, p=0.043，校正后消失）。
- 独立重算：R `MendelianRandomization::mr_ivw` 与 Python 实现在 ENPP2×CRP 上
  b/se/p/Q/Q_p **逐位一致到 6 位小数**。

### 13.3 复制分析 —— 发现并撤掉 4 组「假复制」

`config/decode_mr_replication.py` → `layer1/decode_mr_replication.tsv`（8 结局 × 8 基因 = **64 检验全部落盘，无挑选**）。

**关键核查**：初跑出现 6 个 p 值与发现阶段逐位相同。直连 API 比对后确认 OpenGWAS 存在
**同一底层 GWAS 的重复上传**（`ieu-b-30`≡`ebi-a-GCST90002374`、`ieu-b-34`≡`ebi-a-GCST90002351`，
beta/se 完全相同）。脚本现内置来源核查：每个复制集与其发现集逐 SNP 比对 beta/se，

| 复制集 | 与发现集相同比例 | 判定 |
|---|---|---|
| `ebi-a-GCST90002374` WBC / `...02351` Neutrophil / `...02316` Lymphocyte / `ieu-b-32` 对应 | **100.0%** | `DUPLICATE_SOURCE_NOT_A_REPLICATION`（撤掉复制声称） |
| `ebi-a-GCST90002357` Platelet / `ebi-a-GCST90018973` Bilirubin / `ieu-a-1050` Ferritin / `ieu-b-35` CRP / `met-d-GlycA` GlycA | **0.0%** | `DISTINCT_SOURCE_TECHNICAL_REPLICATION` |

**12 个预指定复制目标 → 仅 5 个是不同来源 → 2 个复现成功**：

| 基因×结局 | 发现 p | 复制 p | 复制集 Q_p |
|---|---|---|---|
| **ENPP2 × Platelet_count** | 0.00225 | **2.59e-07** | 0.273 |
| **ENPP2 × GlycA** | 0.00435 | **0.00773** | — |
| ENPP2 × CRP | 0.00094 | 0.815（仅 2 IV，效力不足，非反证） | — |
| HMOX1 / TLR2 × Ferritin | 0.0061 / 0.038 | 复制集 0 IV，不可评估 | — |

⚠️ **样本重叠**：多数复制 GWAS 含 UK Biobank 参与者，与发现集重叠 → 这是**技术/分析复制**（检验不同
基因分型、填补、表型定义的稳健性），**不是独立人群复制**；BH(64) 由 `p` 列重算后最小值 = **1.6555584×10⁻⁵**（ENPP2×Platelet_repl），**64 检验中有 1 项过全局 FDR**，但仍是 UK Biobank 重叠的 distinct-source 技术复制。稿件不得写成「independent replication」。
（**2026-11-09 勘误**：原写「distinct-source 中最小 BH(64)=0.208，仍未过全局 FDR」，该值来自 `config/decode_mr_replication.py` 的 rank/index 错配列；脚本与哈希产物已修，详见 §16。）

### 13.4 ENPP2 稳健性（`data/` 交叉验证脚本输出，R `MendelianRandomization`）

| 方法 | 发现集 `ebi-a-GCST90028999` | 复制集 `ebi-a-GCST90002357` |
|---|---|---|
| IVW fixed | b=−0.0312, se=0.0102, **p=0.00225**, Q_p=0.043 | b=−0.0522, se=0.0101, **p=2.59e-07**, Q_p=0.273 |
| IVW random | p=0.0513 | — |
| Weighted median | **p=0.00151** | — |
| MR-Egger | b=−0.0023, p=0.977, intercept p=0.702（工具少、精度不足） | — |

5 个 lead 的 Wald ratio 有 2 个反向（rs147305264、rs10109973）→ 发现集中等异质性；
但 weighted median 仍显著、复制集无异质性且方向一致 → 不是单个 SNP 驱动，仍不能排除多效性。

### 13.5 外部生物学先验核实（2026-11-06 联网，避免凭记忆）

- **CXCL8/IL-8**：公认的中性粒细胞趋化因子（CXCR1/2 介导募集与呼吸爆发）——机制确凿。
- **ENPP2/Autotaxin**：分泌型 lysoPLD，产生细胞外 LPA；LPA 由**活化血小板**释放、诱导 IL-8 分泌、
  增加内皮通透性与**肺水肿**，并参与肺纤维化（*Front Med* 2018, doi 10.3389/fmed.2018.00180）。
  与本项目「围术期 ALI」主题直接相关，是本轮最值得写进稿件的机制链。
- **HMOX1**：降解血红素生成胆绿素/胆红素并释放 Fe²⁺（→ 铁蛋白），生化机制成立；
  ⚠️ 但联网核实显示**血清胆红素 GWAS 的主效 locus 是 UGT1A1，不是 HMOX1**
  （Chen 2011, PMID 22085899；候选基因研究亦仅 UGT1A1 变异达显著）。
  → 稿件**不得**写「HMOX1 是胆红素经典 GWAS locus」；铁/铁蛋白方向更站得住。

### 13.6 措辞红线（硬约束）

1. 本节所有阳性发现是「**蛋白 → 脓毒症/肺炎/血液-免疫内表型**」的遗传关联，
   **不是 ARDS 因果证据**，不得替换 §12 的 ARDS 结论，也不得在 abstract 里混用。
2. 结局面板虽在结果前固定，但**配对优先级是在看过探索性面板后确定的** →
   一律标注 **hypothesis-generating / exploratory**，不得称 confirmatory。
3. 全局 BH(112) **未过 FDR**（min q = 0.105479024），但 BH(64) **有 1 项过**
   （ENPP2×Platelet_repl，q = 1.6555584×10⁻⁵）；复制集样本重叠 → 必须同时报告
   这两点，不得只报 p=2.59e-07，也不得把该项称为独立人群复制。
   （**2026-11-09 勘误**：原写「BH(112) 与 BH(64) 均未过 FDR」，见 §16。）
4. 严禁写「发现 ARDS 的新因果蛋白」「独立复制成功」「co-localisation confirmed for ARDS」。

### 13.7 本阶段新增/变更文件

| 文件 | 内容 |
|---|---|
| `config/decode_mr_panel.py` | 预指定 14 结局面板 MR（API、harmonise、IVW、分层/全局校正、mRnd power） |
| `config/decode_informativeness.py` | 阴性信息量（BF / 排除界）+ ARDS 结局侧信号诊断 |
| `config/decode_mr_replication.py` | 8 结局复制 + **来源重复核查** |
| `config/decode_coloc_panel.py` | 大样本结局的全区域 coloc（见 §13.8） |
| `layer1/decode_mr_panel_associations.tsv` | 249 行逐 SNP 关联（可审计） |
| `layer1/decode_mr_panel_estimates.tsv` | 112 行 gene×outcome 估计 + 分层校正 |
| `layer1/decode_mr_panel_power.tsv` | 信息量对比 |
| `layer1/decode_null_informativeness.tsv` | BF / 排除界 / evidence class |
| `layer1/decode_outcome_signal_diagnostics.tsv` | 9 区域 Z² / ABF excess |
| `layer1/decode_mr_replication.tsv` | 64 行复制 + source_status |

### 13.8 大样本结局的全区域共定位（`config/decode_coloc_panel.py`）——把 indeterminate 变可判定

**设计**：8 对预指定（机制驱动、写死在脚本 `PAIRS`）；暴露侧沿用 `decode_coloc_regions.tsv`
的**全 ±1Mb 区域**（非 p<5e-8 筛选，避免确认偏倚）；结局侧通过 `api.opengwas.io/api/associations`
按 rsid 逐块（≤64/请求）拉取；verbatim `coloc.abf`（quant `sd.prior=0.15`、cc `0.2`；
p1=p2=1e-4、p12=1e-5）；**每对 27 组先验网格**。API 并发提取 + **每对完成即增量落盘**。

| 基因 × 结局 | API 覆盖 | n_SNP | 结局侧 ABF excess | PP.H3 | PP.H4 | 27 组先验下 PP.H4 范围 | 判定 |
|---|---|---|---|---|---|---|---|
| CXCL8 × Neutrophil_count | 93.9% | 3,496 | **+659.0** | **0.9993** | 2.0e-5 | 2e-8 – **0.019** | **DECIDABLE — 不共定位（先验稳健）** |
| ENPP2 × Platelet_count | 94.6% | 4,680 | **+12.87** | **1.0000** | 1.1e-5 | 1e-8 – **0.011** | **DECIDABLE — 不共定位（先验稳健）** |
| CD163 × Monocyte_count | 88.7% | 3,691 | **+6.63** | **0.9964** | 3.5e-5 | 3.6e-8 – **0.033** | **DECIDABLE — 不共定位（先验稳健）** |
| ENPP2 × CRP | 99.1% | 4,908 | +5.36 | 0.9374 | 0.0537 | 5.7e-5 – **0.981** | **INDETERMINATE（先验驱动）** |
| MMP9 × Neutrophil_count | 94.7% | 4,147 | +0.57 | 0.4170 | 0.0146 | 3.1e-5 – 0.705 | INDETERMINATE |
| HMOX1 × Ferritin | 99.4% | 5,055 | −0.81 | 0.1324 | 0.2766 | 0.0014 – 0.979 | INDETERMINATE（结局侧无信号） |
| HMOX1 × Bilirubin | **9.9%** | 545 | −2.69 | 0.0037 | 0.0057 | 5.5e-5 – 0.365 | INDETERMINATE（覆盖率不足） |
| PSME2 × Sepsis_critical_care | 100.5% | 4,574 | −0.42 | 0.2208 | 0.0427 | 1.4e-4 – 0.849 | INDETERMINATE（疾病终点仍无信号） |

**⚠️ 自我修正**：默认先验下 ENPP2×CRP 的 PP.H3=0.937 看似「可判定不共定位」，
但 27 组先验网格下 PP.H4 可升至 **0.981** → 仍是 prior-driven，**不得**写成不共定位。
真正先验稳健、可判定的只有上表加粗的 **3 对**。这也是 §12 教训的延续：
只看默认先验的 PP.H4 会把 prior-driven 结论误判为证据驱动。

**这是本轮最实质的进展**：ARDS 时代 9/9 区域结局侧零信号、coloc 全部 indeterminate；
换大样本结局后 **4/8 对结局侧出现真实信号**（excess +5.36 … +659），其中 **3 对给出
先验稳健的确定答案**（PP.H3 ≥ 0.996，PP.H4 在任何先验下 < 0.034）。
「不可判定」不再是全链路宿命——信息量上来了，后验就不再是先验的镜像。

**⚠️ 但答案指向 H3，不是 H4；且对 §13.4 的阳性构成关键警示**：
ENPP2×Platelet 既是 MR 复制最强的一对（p=2.59e-07），又是 coloc 先验稳健的
**不共定位**。二者不矛盾：MR 问「遗传预测蛋白水平是否与结局相关」，coloc 问
「两性状是否共享同一因果变异」。H3 高意味着 MR 关联更可能来自 cis 区域内
**不同但连锁的变异、水平多效性或邻近基因效应**，而非 ENPP2 蛋白经同一变异
驱动血小板计数。→ **§13.4 的 ENPP2 阳性只能作为 hypothesis-generating 的
遗传关联，不得升级为分子因果断言，也不得写成「共定位支持」。**

**限制（必须写入稿件）**：
1. `coloc.abf` 假设区域内**单个**因果变异；这些区域结局侧信号很强
   （CXCL8 excess +659、ENPP2 +12.87），极可能含多个独立信号，会系统性抬高 H3。
   定论需 SuSiE / `coloc.susie` 拆解——本机 `coloc` 包装不上（CRAN 不可达、无 Rtools），
   **本阶段（§13）未执行**，故 H3≈1 表述为「single-causal-variant 模型下不支持共定位」。
   **⚠️ 该限制已在 §14.1 部分解除**：本轮按官方源码手工复现 SuSiE 多信号拆解后，
   CXCL8×中性粒细胞计数的 blanket H3 结论被推翻（见 §14.1、Addendum 4）；
   **2026-11-07 更用真实 CRAN `coloc` / `susieR` 包复核确认该 H4（§14.1.1 / A4.6）**；
   同日其余三个区域亦完成官方复核（§14.1.2 / A4.7，无结论反转）。本节及
   Addendum 3 中「三对均为先验稳健 H3」的表述 **SUPERSEDED-IN-PART，不得单独引用**。
2. 区域 SNP **未做 LD pruning**（冰岛特异变异缺 1000G EUR 参考面板，与 CD163 排除同源）。
3. HMOX1×Bilirubin 覆盖仅 9.9%（Barton 2021 数据集缺大量 deCODE 位点）→ 该对不可解读。
4. 定量结局 beta 单位依原始 GWAS 而异，未统一 SD 化；`sd.prior=0.15` 为 coloc 默认。

**独立重算**：R 从 `decode_coloc_panel_regions.tsv` 用 verbatim 公式重算 ENPP2×Platelet 的
PP.H0..H4，与 Python 产物最大绝对差 **4.49e-7**（仅因产物保留 6 位有效数字）。

**产物**：`layer1/decode_coloc_panel_regions.tsv`（31,096 行逐 SNP，可审计）、
`decode_coloc_panel.tsv`（8 对）、`decode_coloc_panel_sensitivity.tsv`（216 行先验网格）、
`decode_coloc_panel_diagnostics.tsv`（8 行结局侧信号诊断）。

---

## §14 三项收尾（2026-11-06）：SuSiE 定论 / 真正非 UKB 复制 / ARDS 重跑预案

**用户指令**：① 用 SuSiE/`coloc.susie` 拆多信号区域，给 H3 结论定论；② 找真正非 UKB 的
独立队列复制 ENPP2；③ 等更大的 ARDS GWAS 出现后把全部结论拉回 ARDS 终点。
**红线**：不 outcome shopping、不把内表型阳性冒充 ARDS 结论、不把 UKB-containing 数据称
独立复制、不编造不存在的 GWAS；全部检验报告 + 全局校正；每个数字可追溯到产物文件。

### §14.1 ① SuSiE 多信号拆解：H3 是单因果假设的产物，不是定论

**实现来源（不可安装 → 官方源码逐字复现）**：本机 `coloc` / `susieR` 无法安装
（CRAN 索引不可达、无 Rtools）。**[2026-11-06 快照 — 两条前提均于 2026-11-07 被实测推翻，
真实包已装好，CXCL8 见 §14.1.1、其余三区域见 §14.1.2（4/4 区域均有官方运行）。
保留本段作为历史轨迹。]** 实际读取并复现：
- `chr1swallace/coloc` tag **v5.2.3** `R/susie.R`（`coloc.susie` / `coloc.bf_bf` /
  `runsusie`；全文件 sha256 `9d99681b…`）与 `R/claudia.R`（`logsum` / `logdiff` /
  `combine.abf`；sha256 `cf6af362…`）；
- `susieR` `R/single_effect_regression.R` 的 `gaussian_ser_lbf`：
  `lbf = -0.5*log(1+V/shat2) + 0.5*betahat²*V/(shat2*(V+shat2))`。

**输入**：`config/decode_susie_prep.py` 用 OpenGWAS `ld/reflookup` 过滤 1000G EUR 面板，
blockwise `ld/matrix`（300×300；单次 >600 SNP 超时、1200 直接 SIGTERM）构建 4 对区域 LD，
按 LD 的 `A1/A2` 对齐两性状 z-scores，落盘 `layer1/susie_*.npz`
（p = 487 / 864 / 1588 / 2030）。`beta_exp` 与 `decode_coloc_regions.tsv` 交叉核对 **0 mismatch**。

**两轮算法纠错（均自检发现，未把错误结果当结论）**：
1. 初版 `V = 0.04/n` → pQTL `max_lbf` 仅 6.9、diffuse posterior、pure CS = 0。改为
   `tau2 = W_prior / median(varbeta)`、`V = tau2/n`，使 SuSiE lbf 与 Wakefield ABF 量级一致。
2. `null_weight=0` 强制每个 effect 选 SNP → ENPP2×Platelet 出现 82-SNP CS、purity 0.074。
   加入 `NULL_WEIGHT=0.5`、95% non-null CS、`MAX_ITER=500`、按 lead rsid 去重 CS。

**⚠️ 与官方实现的 5 项显式偏离（必须披露，不得写「跑了官方 `coloc.susie`」）**：

| 项 | 官方 susieR / coloc.susie | 本实现 |
|---|---|---|
| prior variance | EM / optim 估计（`scaled_prior_variance=0.2`） | 固定 `tau2 = W_prior/median(varbeta)`，另做 0.25× / 4× 敏感性 |
| null component | `susie_rss` 默认 `null_weight=0` | `NULL_WEIGHT=0.5` |
| `trim_by_posterior` / `overlap.min=0.5` | 有 | 未实现；两性状共用同一 SNP 集，`isnps` 即全集，此步等价 |
| `lbf_variable` 的 "null" 列归一化 | 有 | 无 null 列；官方该列恒 0，归一化恒等 |
| LD 面板 | 应用 in-sample LD | 1000G EUR（OpenGWAS）+ ridge 正定化 |

→ 结论一律表述为 **SuSiE-style / `coloc.susie`-style decomposition**，且标明
**assumption-dependent**。**[更新 2026-11-07]** CXCL8 已用真实官方包复核确认
（§14.1.1，PP.H4 0.968 vs 0.964）；**[二次更新 2026-11-07]** 其余三个区域也已完成
官方复核（§14.1.2）：ENPP2×Platelet 官方确认 H3，ENPP2×CRP / CD163×Monocyte 官方
同样不可判定 → **4/4 区域结论方向全部保持**，但 CXCL8 的 0.00423 仍不得外推。
`coloc.bf_bf` 在共享 SNP 集上调用
`combine.abf` 这一步则已按官方源码逐字验证（见下）。

**结果**（`layer1/decode_susie_summary.tsv` 8 行 = 4 对 + 3 行先验敏感性 + 1 行 INDETERMINATE）：

| 区域 | p_SNP | nCS pQTL / 结局 | PP.H4 SuSiE max | PP.H4 `coloc.abf` | 判定 |
|---|---|---|---|---|---|
| CXCL8 × Neutrophil_count | 864 | 2 / 9 | **0.963915** | 2.0×10⁻⁵ | `H4_SUPPORTED_by_SuSiE` |
| ENPP2 × Platelet_count | 2030 | 10 / 2 | 1.64×10⁻⁴ | 1.09×10⁻⁵ | `H3_SUPPORTED_but_multi_signal_caveat` |
| ENPP2 × CRP | 1588 | 10 / 0 | — | 0.0537 | `INDETERMINATE_no_credible_set` |
| CD163 × Monocyte_count | 487 | 0 / 2 | — | 3.55×10⁻⁵ | `INDETERMINATE_no_credible_set`（LD 覆盖仅 13.2% / 21.6%，不可靠） |

先验敏感性：CXCL8 τ² ×0.25 → 0.96635、×4 → 0.957598；ENPP2×Platelet
1.69×10⁻⁴ / 1.60×10⁻⁴（结论不变）。

**H3 定论（分层，禁止 blanket 表述）**：
- 单因果 `coloc.abf` 下 3/8 对先验稳健 H3；但该假设在 CXCL8 / ENPP2 区域**被违反**
  （多个独立信号）。
- **CXCL8 × 中性粒细胞计数：结论部分反转。** 至少一对 credible sets
  （pQTL CS1 = 4 SNP / purity 0.846；结局 CS5 = 1 SNP / purity 1.0）支持共享变异，
  **PP.H4 = 0.96391518174**；两 CS **真实共享 `rs72652916`**（不是算法假象）。
  同时其它 CS 对的 PP.H3 ≈ 0.999 → 该区域**同时存在 distinct 与 shared 信号**，
  单因果 H3 是模型假设的产物。Addendum 3「三对均 H3」**在此对上被推翻**。
- **ENPP2 × 血小板**：SuSiE 仍为 H3（PP.H3 = 0.9993，PP.H4 max = 1.64×10⁻⁴），
  但 10/2 个 CS，多信号 caveat 保留 → 维持「不得升级为分子因果断言」。
- **ENPP2 × CRP / CD163 × 单核细胞**：无可判定 CS；CD163 因冰岛特异变异在 1000G EUR
  面板覆盖低，任何结论都不可靠。
- → 净结论是 **assumption-dependent 的部分反转**，既不是「全部 H3」，也不是
  「确认共定位」。

**独立验证（落盘，非循环验证）**：
- `decode_susie_coloc.py` 额外输出 `layer1/decode_susie_lbf.tsv`（38 对 CS 的逐 SNP
  log-BF 向量，`%.17g` round-trip 精确，2.2 MB）。
- `config/coloc_official_combine.R` = 官方 v5.2.3 `claudia.R` 中 `logsum` / `logdiff` /
  `combine.abf` **逐字提取**（含来源 URL 与全文件 sha256）。
- `config/decode_susie_verify.R` 用**官方 R 函数**重算 38 对 PP.H0..H4 并与 Python
  产物比对 → **max |official − python| = 4.94×10⁻¹³，PASS**；并独立验证最强 H4 对的
  两个 CS 交集 = 1 个 rsid（`rs72652916`）。产物 `layer1/decode_susie_verify.tsv`。
- **⚠️ 过程中查出一个写盘精度事故**：首轮验证报 max diff **4.94×10⁻⁷**。定位后确认
  主实现公式无误，差异全部来自 `decode_susie_coloc.tsv` 把 PP 写成 `%.6g`
  （6 位有效数字）的**磁盘舍入**。把 PP 列提升到 `%.12g` 后 diff 降到 4.94×10⁻¹³。
  这是「区分与脚本输出一致 / 脚本本身正确」的实例，**不是悄悄放宽验证阈值**。
- 确定性：第一次重跑（仅增加 lbf 输出、未改计算）三个既有产物哈希逐位不变
  （signals `3b8ff940…`、coloc `a1f461af…`、summary `6dc5f095…`）；第二次重跑
  （PP 6→12 位）仅 `decode_susie_coloc.tsv` 哈希按预期改变，signals / summary 不变。

#### §14.1.1 真实 `coloc` / `susieR` 环境复核（2026-11-07，CXCL8 试点）

**用户提问**：「真实 susieR/coloc 环境这怎么获得」→ 实测后**当场装好并跑通**，不再停留在「待复核」。

**推翻两条旧结论**（均为 2026-11-06 当时的网络/工具链快照，不得再引用）：
- CRAN Windows 4.4 二进制索引 2026-11-07 实测 **HTTP 200**：主站 971,145 B / TUNA / USTC 均可达（cloud.r-project.org 502）。
- `D:/rtools44` **存在且 gcc/g++/gfortran 齐全**；只是 Windows binary zip 根本不需要编译器。

**环境获取（可重放两步）**：
```bash
python3 config/fetch_coloc_susie_bins.py --env-dir C:/Users/Administrator/w0_rlib
"/c/Program Files/R/R-4.4.3/bin/Rscript.exe" config/install_coloc_susie.R \
    C:/Users/Administrator/pa C:/Users/Administrator/w0_rlib
```
CRAN 版本 `coloc 5.2.3` / `susieR 0.14.2` + 依赖 `mixsqp 0.3-54` / `reshape 0.8.10` /
`viridis 0.6.5`；5 个 zip SHA256 **5/5** 校验通过；装进**独立库**
`C:/Users/Administrator/w0_rlib/lib`，未触碰 `D:/apps/R/R-4.4.3/library`。
功能自检 **7/7 OK**（`coloc.susie` / `runsusie` / `combine.abf` / `susie_rss` /
`susie_get_cs` 均存在），`coloc.abf` 冒烟 sum(PP.H0..H4) = 1。产物 `layer1/coloc_susie_env.tsv`。

**⚠️ Windows 路径坑（本轮踩到并记录）**：`C:/Users/Administrator/pa` 是 junction；
R 的 `.libPaths()` 会 `normalizePath()` 回中文真实路径 `D:/生信分析/...`，
导致**整个包查找失效**（`digest 0.6.39` 明明在 base library，`requireNamespace()` 却 FALSE）。
→ R 环境必须放在**真 ASCII 目录**，不能放在 junction 内；只有产物回写项目。

**A. 官方 `coloc:::combine.abf` 复核 38 对 CS**：max |official − python| =
**4.94×10⁻¹³**（PP.H4 子集 4.43×10⁻¹³），PASS。这把上一轮「逐字提取官方函数」
升级为「真实包内同名函数」。产物 `layer1/coloc_susie_official_verify.tsv`。

**B. 官方 `coloc.susie` 实跑 CXCL8 × Neutrophil_count**：
`config/export_official_susie_input.py` 从 `.npz` 重建 `beta = z·√varbeta`
（官方 `z = beta/√varbeta` 的精确逆）、导出 float64 row-major LD；
`config/verify_official_coloc_susie.R` 调 `runsusie` + `coloc.susie`（均收敛）。

| 项 | SuSiE-style（11-06） | 官方包（11-07） |
|---|---|---|
| credible sets pQTL / 结局 | 2 / 9 | **2 / 9** |
| CS 对数 | 18 | 18（**18/18** 按 idx−1 对齐，top hits 全一致） |
| max PP.H4 | 0.963915 | **0.968145** |
| 最佳对 top hits | rs72652927 / rs72652916 | 同 |
| 两 CS 真实交集 | rs72652916 | **rs72652916** |

两者差 **0.00423**，即 §14.1 五项偏离在 CXCL8 上的**定量影响**；结论方向不变：
**H4 得到真实官方 `coloc.susie` 确认**，且其它 CS 对仍为 H3（区域同时含 shared 与
distinct 信号）。产物：`coloc_susie_official_cxcl8.tsv`（18 对）、
`coloc_susie_official_pairdiff.tsv`、`coloc_susie_official_cs.tsv`、
`coloc_susie_official_vs_style.tsv`。

**诚实边界（2026-11-07 13:00 前的快照 — 已由 §14.1.2 解除，保留历史轨迹）**：
- **[UPDATED 2026-11-07]** 官方包复核**最初只做了 CXCL8 一个区域**；其余三个区域已于
  同日 13:00 后完成官方复核，见 **§14.1.2** → 现在 **4/4 高信号区域均有官方运行**。
- **[UPDATED 2026-11-07]** A4.1 的「not an official run」对其它三对的限定**已解除**；
  但三个区域的结论分别是 H3 确认 / 两处不可判定，**均未出现 H4**。
- **[UPDATED 2026-11-07]** 5 项偏离对其余三区域的影响**已实测**（§14.1.2 表），
  但 CXCL8 的 0.00423 **仍不得**作为通用误差界外推。
- 1000G EUR 外部 LD 面板仍是共同限制（官方包也用同一份 LD，四个区域均为近 PSD，见 §14.1.2）。

#### §14.1.2 其余三区域官方 `coloc.susie` 复核（2026-11-07）

**触发**：用户要求「把其余 3 个区域也各导出 LD 跑官方复核（脚本已参数化，只需换 --npz）」。
**审代码后先纠正这个前提**：`config/export_official_susie_input.py` **确实**已参数化
（`--npz` / `--out-prefix`），但 `config/verify_official_coloc_susie.R` **硬编码了 CXCL8**
（前缀、4 个输出文件名、`gene=="CXCL8"` 过滤、"2 / 9" 参考值）。因此新建真正参数化的
`config/verify_official_coloc_susie_all.R`，一次跑 4 个区域，**CXCL8 作为阳性对照**；
旧单区域脚本与其产物原样保留。

**新增输入**（`export_official_susie_input.py` 导出，均无编译、同一 1000G EUR LD）：

| 区域 | p_SNP | `_LD.bin` | diag | max\|R−Rᵀ\| | minEig | 负特征值数 |
|---|---|---|---|---|---|---|
| CXCL8 × Neutrophil | 864 | 5.7 MB（已有） | 1 | 0 | −1.245e−05 | 56 |
| ENPP2 × CRP | 1,588 | 20 MB | 1 | 0 | −3.641e−05 | 114 |
| ENPP2 × Platelet | 2,030 | 33 MB | 1 | 0 | −4.034e−05 | 168 |
| CD163 × Monocyte | 487 | 1.9 MB | 1 | 0 | −9.296e−06 | 37 |

`config/check_official_susie_ld.py` → `layer1/official_susie_ld_diagnostics.tsv`：
四份 LD 是 300-SNP blockwise 拼接的**近 PSD**（对称、单位对角、负特征值均 > −1e−4），
`susie_rss` 直接用 `R`（不做 Cholesky）故可运行，但必须披露。4 个区域 8 次 `runsusie`
**全部收敛**（`converged=TRUE`）。

**结果**（`layer1/coloc_susie_official_all_regions.tsv`，4 行；官方 `coloc 5.2.3` / `susieR 0.14.2`）：

| 区域 | 官方 CS pQTL/结局 | style CS | 官方 max PP.H4 | style max PP.H4 | 官方 max PP.H3 | 官方判定 |
|---|---|---|---|---|---|---|
| CXCL8 × Neutrophil | 2 / 9 | 2 / 9 | **0.968145** | 0.963915 | 0.999806 | `H4_CONFIRMED_by_official` |
| ENPP2 × Platelet | 10 / 2 | 10 / 2 | 2.51e−04 | 1.64e−04 | **0.999824** | `H3_CONFIRMED_by_official_no_H4` |
| ENPP2 × CRP | **9 / 0** | 10 / 0 | — | — | — | `INDETERMINATE_no_credible_set_official` |
| CD163 × Monocyte | **0 / 2** | 0 / 2 | — | — | — | `INDETERMINATE_no_credible_set_official` |

- **无一处结论反转**：`no_H4_verdict_reversal = TRUE`。CXCL8 官方值与 §14.1.1 旧运行
  逐位复现（差 **5.55×10⁻¹⁶**），18/18 CS 对按 idx−1 对齐、top hits 全一致；
  ENPP2×Platelet 20/20 对对齐，max \|ΔPP.H4\| = **8.76×10⁻⁵**，最大 PP.H4 仅 2.5×10⁻⁴，
  最佳对无共享 SNP → **官方确认 distinct variants (H3)**。
- **ENPP2×CRP / CD163×Monocyte 仍不可判定，但瓶颈侧不同**：前者结局侧 0 CS
  （style 10/0、官方 9/0，pQTL CS 少 1 个是 EM prior / trim 差异）；后者 pQTL 侧 0 CS。

**两个必须记录的实质发现（不是包装问题）**：

1. **CD163 的 `minimum p value = 0.00020747` 警告已定位**：`config/check_official_susie_ld.py`
   之外的独立 Python 重算（`beta/√varbeta` → `erfc`）显示，导出到 1000G EUR 面板后的
   487 个 SNP 里 **pQTL 侧 max\|z\| = 3.710 / min p = 2.07×10⁻⁴**，结局侧却有 6.0 / 1.98e−09。
   → CD163 的「不可判定」来自**冰岛特异 cis 变异在 EUR 面板覆盖仅 13.2%**（§14.1），
   而不是「无共定位证据」。**不得**把它写成阴性结论。
2. **CS 编号在两种实现间会轮换，逐对 hit 标签不匹配≠信号不同**：ENPP2×Platelet 初次
   按固定 `official_cs_index = style_effect_index + 1` 对齐时 10/20 对 `hit1` 不同、
   5 个 CS 显示 `DISJOINT`。改由 `config/verify_official_cs_overlap.py` 按 **SNP 集合最大
   Jaccard 一对一匹配**（且只取 `retained_signal=TRUE` 的 style CS）后：**35 个 CS 中
   31 `SAME_SIGNAL` / 3 `PARTIAL_OVERLAP` / 1 个 ENPP2_CRP 的 style 独有 CS**；
   ENPP2×Platelet **12/12 匹配、其中 8 个 Jaccard = 1.0**，但只有 7/12 满足固定索引映射
   → 确认是 **CS 编号轮换 + 同一 CS 内 lead 标签定义不同**（例：官方 idx8 的 7-SNP CS
   lead `rs139920154` vs style effect_idx8 lead `rs11992314`，集合完全相同）。
   → 因此 R 脚本里该列已正名为 `hit_labels_match_by_index`，**不得**当作信号等价性断言；
   等价性由独立 Python 集合匹配证明。

**Gate**（`layer1/coloc_susie_official_all_gate.tsv`）：**10/10 PASS**
（版本 5.2.3 / 0.14.2、4 区域、CXCL8 H4 复现 <1e−9、CXCL8 hit 标签全一致、
全区域逐对 max \|ΔPP.H4\| = 0.00423 < 0.01、无 H4 判定反转、无运行错误）。

**产物**：`layer1/official_susie_*_data.tsv` / `*_LD.bin`（4 对）、
`coloc_susie_official_all_{regions,pairs,cs,gate}.tsv`、
`coloc_susie_official_cs_overlap.tsv`、`official_susie_ld_diagnostics.tsv`；
脚本 `config/{check_official_susie_ld.py,verify_official_coloc_susie_all.R,verify_official_cs_overlap.py}`。

**边界（不可放宽）**：官方复核现在覆盖 **4/4 高信号内表型区域**，但
（a）**仍是免疫/血细胞内表型，不是 ARDS**；（b）仍用**外部 1000G EUR 近 PSD LD**，
非 in-sample；（c）CXCL8 的 0.00423 **不得**当作其它区域的误差界（ENPP2×Platelet 实测
仅 8.76e−5，且两处 CS 结构不同）；（d）两处 INDETERMINATE **不得**写成「无共定位」；
（e）ENPP2 的 MR 命中仍**不得**升级为分子因果 claim。

---

### §14.2 ② 真正非 UKB 队列复制 ENPP2：未获独立复制

**在线来源核实（2026-11-06）**：
- Vuckovic 2020（563,946 EUR 血细胞 meta）= 408,112 UKB + 154,973 BCX → **非纯非 UKB**。
- Astle 2016 *Cell*（N=173,480）= UK Biobank + INTERVAL → **UKB-containing，不得称独立**。
- **Gieger 2011 *Nature*（N=66,867，13 国 pre-UKB 联合体）= 真正非 UKB**。
- BBJ 2019 / Sakaue 2021 / Chen 2020 EAS = cross-ancestry，人群独立但冰岛 instruments 覆盖低。
- Ligthart 2018 / Howe 2021 / Borges 2020 队列组成未逐一核实 → `UNVERIFIED_NON_UKB_CLAIM`。

**设计**：预指定 **20 个 GWAS × 13 个 discovery nominal targets = 34 个检验**，全部报告，
全局 BH(34)；empirical source-duplication audit 对每个 panel GWAS 与**每一个**
discovery GWAS 逐 SNP 比对 beta/se。

**结果**（`layer1/decode_mr_nonukb.tsv` 34 行）：
- source audit **0/20 duplicate sources**，20/20 `DISTINCT_SOURCE`
  （`decode_mr_nonukb_source_audit.tsv`）。列 `best_discovery_match` 是「共享 SNP 最多的
  比较对象」；判定取所有 discovery GWAS 上 `frac_identical` 的最大值，不会因共享数少而
  漏检重复上传。
- 7 个 nominal p<0.05，**全部**落在 `UKB_CONTAINING_DISTINCT`（4）、
  `UNVERIFIED_NON_UKB_CLAIM`（1）或 `CROSS_ANCESTRY_EAS`（2）层；全局 BH 最小
  **0.000209**（ENPP2 × PLT_Astle2016，p=6.52×10⁻⁶）。
- **真正独立非 UKB**：ENPP2 × `PLT_Gieger2011` n_iv=3、**p=0.949776 → NOT_replicated**；
  HMOX1 / TLR2 × `FER_Benyamin2014` n_iv=0 → `NO_INSTRUMENT_COVERAGE`。
- → **ENPP2×血小板关联未获独立人群复制**。Astle 2016 的强信号来自含 UKB 的数据，
  只能称 UKB-containing 技术性重复，**不得写 "independently replicated"**。

**代码审计修复（内容 bug）**：`decode_mr_nonukb.py` 原有
`same_dir = (b * (1 if disc_p else 1))  # direction vs discovery checked below` 是
**恒等死代码**（`disc_p` 是 p 值、恒真），注释宣称的方向检查根本不存在，
`NOMINAL_REPLICATION` 只看 p<0.05。现改为从 `layer1/decode_mr_panel_estimates.tsv`
读取 `discovery_beta`，要求 **p<0.05 且方向一致**，否则
`OPPOSITE_DIRECTION_not_replication`；新增 `discovery_beta` / `direction_consistent`
两列。重跑 34 行，7 个 nominal 的 `direction_consistent` 全为 `TRUE`
→ **结论未变，但判定逻辑现在可审计**。

### §14.3 ③ 更大 ARDS GWAS：病例数更多者存在但无公开 full summary statistics，改为定量触发 + 真参数化重跑链路

> **⚠️ ERRATUM 2026-11-07**：本节原标题与结论句「不存在更大的 ARDS GWAS」经在线复核判定为**不准确**，已按下文修正。修正只涉及研究景观的事实性描述，不改变任何统计数字、阈值或科学结论；`status` 仍为 `PENDING`。

**在线核实（2026-11-06）+ 2026-11-07 在线复核勘误**：
- 公开 **full summary statistics** 的 ARDS case-control GWAS 中，最大的仍是 Guillen-Guio 2025 *EBioMedicine*
  （DOI 10.1016/j.ebiom.2025.105951；`GCST90700332`；716 cases / 4,399 at-risk controls）。
- FinnGen R12 `J10_ARDS` 431 cases / 493,301 controls → 病例**更少**，mRnd min OR
  **1.9896**（当前 1.8947），不符合「更大」。
- Suarez-Pajes 2026 medRxiv（10.64898/2026.01.14.26344107）是 209 例脓毒症
  biomarker pQTL + 272 ARDS WES，**不是更大的 case-control GWAS**。
- **2026-11-07 在线复核（勘误）**：GWAS Catalog ARDS trait 页（`MONDO_0006502`）共 8 个 study，
  其中 **Du 2021 `GCST012418`**（*Intensive Care Med*；PMID 34032881）为
  **1,637 cases / 1,970 controls**（EUR 1,250/1,583 + AA 387/387），病例数明显多于 716；
  但 Catalog 仅存 3 个 top SNP，原文数据可用性写明 iSPAAR 基因型位于 dbGaP
  `phs000631.v1.p1`（受控访问）、MESSI / 非裔队列 "submission is forthcoming"，
  **full summary statistics 仅 "available on request to the authors"**，
  不公开、不在 GWAS Catalog / OpenGWAS，无法喂给 7 步链。
- 其余已核实项：FinnGen **DF13** `J10_ARDS` 486 例（QC 后 464）、UKB WGS 2025
  `GCST90473721` 408 例（K≈0.00089），均更少；Guillen-Guio 2020 `GCST010680` /
  Bime 2018 `GCST005805` 274/232 例且不公开 full stats。
- 即使取得 Du 2021 的 full stats，仍需单独论证三点：① 表型不同（all-cause ARDS
  vs 本项目 sepsis-associated ARDS）；② K≈0.441 与本项目 K=0.1400 的投影不兼容，
  2,185 阈值须重算；③ VALID / GenoSEPSIS 与 iSPAAR / MESSI 疑似同源，合并前须查样本重叠。
  且 1,637 本身仍 < 2,185。
- → **修正后的陈述**：截至 2026-11-07，**存在病例数更多的 ARDS GWAS，但不存在
  可直接使用的、有公开全基因组 summary statistics 的更大结局**。不编造数据，
  不把 Du 2021 当作可用结局，维持触发阈值与可一键重跑的链路
  （`status=PENDING`，见 `config/new_ards_outcome.yaml`）。

**mRnd 触发阈值**（`layer1/decode_ards_trigger_thresholds.tsv`；K=0.1400 固定、
80% power；R² 派生自 `decode_mr_power_mrnd_clumped.tsv`，非硬编码）：

| target OR | BEST_ENPP2（R²=0.018628） | MEDIAN（R²=0.005140） |
|---|---|---|
| ≤1.5 | **2,185 cases** | 7,918 |
| ≤1.3 | **5,852** | 21,206 |
| ≤1.2 | **12,885** | 46,694 |

独立公式复现 `decode_mr_power_mrnd_clumped.tsv`：**max abs diff = 3.11×10⁻¹⁵**。

**⚠️ 本轮最重要的 SOP 不一致修复（代码与声明不符）**：
- 原 `decode_ards_reanalysis_readiness.tsv` 有 6 行 `trigger_OR_*_best_instrument`，
  其中 3 行其实是 MEDIAN basis 被**错标**；`detail` 写 "min detectable OR at 80% power"
  语义反了（这些是「达到目标 OR 所需病例数」）。
- 原 action 声称 "all scripts read the outcome path from config/central_config.yaml"
  —— **与代码不符**：`decode_harmonise.py` L34、`decode_coloc_region.py` L40
  硬编码 `GCST90700332.h.tsv.gz`，`new_ards_outcome.yaml` 步骤 4 同样写错。
- 修复：新建 `config/outcome_registry.py` 作为 single source of truth；
  `central_config.yaml` 新增 `data_ids/active_ards_outcome`，并**强制**与
  `ards_gwas_primary` 的 cases / controls / id 一致（漂移即报错）；两个消费脚本改为
  `get_outcome(ROOT)["path"]`；`decode_ards_power_forecast.py` 从 registry 动态读取
  ncase / ncontrol / K（不再硬编码 716 / 4399 / 0.14）；readiness 表标签带 basis、
  detail 改正、action 如实，重跑链由 6 步改为 **7 步**；`new_ards_outcome.yaml` 同步，
  并声明 READY 缺文件是**硬失败，绝不静默回退**到旧 716 例 GWAS。
- **验证**：
  - `config/outcome_registry_selftest.py` **5/5 PASS**（PENDING 解析、READY 覆盖、
    READY 缺文件硬失败、config 漂移硬失败、路径存在）。
  - 新旧 `OUTCOME` 字符串 `EXACT_EQUAL = True`。
  - 上游重跑产物哈希**逐位一致**：`decode_cis_instruments_harmonised.tsv` =
    `c5801689…`（2m21s）、`decode_coloc_regions.tsv` = `d447a19f…`（6m48s）
    → 参数化对计算零副作用。
  - readiness 现 8 行，触发数值不变。新 GWAS 一旦达到阈值，按 7 步链重跑即可把
    全部结论拉回 ARDS 终点；**在 steps 3–6 全部通过前不得宣称 ARDS 结论已改变**。

### §14.4 本轮代码审计修复清单（内容层，非格式层）

| # | 问题 | 修复 | 证据 |
|---|---|---|---|
| 1 | readiness 标签错标 MEDIAN、detail 语义反、action 假声明 | 标签带 basis、措辞改正、7 步链如实 | `decode_ards_reanalysis_readiness.tsv` 8 行 |
| 2 | 两个脚本硬编码 outcome path，与「无需改脚本」承诺冲突 | `outcome_registry.py` + `active_ards_outcome` 真参数化 | 5/5 自测 + 两个产物哈希不变 |
| 3 | 非 UKB 复制方向检查是恒等死代码 | 从权威产物读 discovery beta，要求方向一致 | 34 行重跑，7 nominal 全 `TRUE` |
| 4 | SuSiE PP 写盘仅 6 位有效数字，独立验证假 FAIL 4.94e-07 | 提至 12 位，官方 R 复算 | diff 4.94e-13，PASS |

另：联网取回官方 `coloc` v5.2.3 源码，核实 `coloc.bf_bf` 的 `isnps` /
`trim_by_posterior` 逻辑，确认共用 SNP 集下 `combine.abf` 输入等价，并把 5 项
显式偏离写入 §14.1（不冒充官方包运行结果）。

### §14.5 本阶段新增产物与审计链

脚本：`config/outcome_registry.py`、`outcome_registry_selftest.py`、
`new_ards_outcome.yaml`、`decode_susie_prep.py`、`decode_susie_coloc.py`、
`coloc_official_combine.R`、`decode_susie_verify.R`、`decode_mr_nonukb.py`、
`decode_ards_power_forecast.py`。
产物：`layer1/susie_*.npz`（4 个 LD + z 矩阵）、`decode_susie_alignment.tsv`、
`decode_susie_signals.tsv` / `_coloc.tsv` / `_lbf.tsv` / `_summary.tsv` / `_verify.tsv`、
`decode_mr_nonukb.tsv` / `_associations.tsv` / `_source_audit.tsv`、
`decode_ards_power_forecast.tsv` / `_trigger_thresholds.tsv` /
`_reanalysis_readiness.tsv`。全部登记进 `scripts/make_manifest.sh` CORE 或
`layer1/*.tsv|*.npz` glob。**本轮收尾实测**：MANIFEST 重新生成后 **113 行**、
`sha256sum -c MANIFEST` **113/113 OK**（其中 24 行为本阶段新增脚本/产物）、
gate E **PASS**（113/113 independent re-hash）。⚠️ gate E 同时明确提示
**仓库仍未 `git init` / 打 tag、无 Zenodo DOI**，因此**不得**声称
"reproducible via MANIFEST" 或写 "available on request"；数据可用性声明须在
提交并打 tag 后才能指向仓库版本。

### §14.6 稿件级红线（对 Addendum 3 的增补）

禁止："ran official `coloc.susie`" / "colocalisation confirmed" /
"independently replicated ENPP2" / "the three prior-robust H3 pairs all support distinct
variants"（SUPERSEDED-IN-PART）/ "a larger ARDS GWAS is available" /
把内表型结论写成 ARDS 结论。允许且必须写清：单因果模型下 H3、SuSiE-style 拆解后
CXCL8 区域出现一对共享 `rs72652916` 的 CS、结论依赖多信号建模假设、
ENPP2 未获独立人群复制、ARDS 结论仍受 716 例样本量限制。

---

## 15. 2026-11-07 主分析估计量修订（post-hoc，与 §12 并列阅读）

**§12 的表格与数字全部保留不改**，但 §12 把 `IVW_fixed`（多 lead）/ `Wald`（单 lead）称为 primary，与 2026-11-06 版 PROTOCOL §4.2「主分析 = 单 cis 工具 Wald ratio」不符。该偏离由 `gates/gate_b_semantic_audit.tsv` 审出，并经 `gates/gate_b_precheck_fail_20261107.txt` 在收紧后的 Gate B 下复现为 FAIL。

**处置**：修订 PROTOCOL（不是把主分析改回 Wald 重跑）。理由、原/新条款逐字对照、双轨影响评估见 `PROTOCOL_AMENDMENT_2026-11-07.md`；历史产物标签与主家族偏差逐项登记于 `config/method_label_errata_20261107.tsv`；方法规则的单一真源为 `config/central_config.yaml: thresholds.mr_primary_method_contract`。

| 项 | 修订后状态 |
|---|---|
| `n_iv == 1` | Wald ratio（未变） |
| `n_iv >= 3` | IVW_fixed 为 **修订后** primary（ENPP2 / HMOX1 / TXNDC5，子集大小 = 3），严格单 lead Wald 并列报告 |
| `n_iv == 2` | PSME2 → `EXPLORATORY_ONLY`，不进入主分析推断与多重校正家族；`mr_min_iv_for_ivw = 3` **未下调** |
| Gate B | 方法族正则判定 + 逐行断言 `method × n_iv × analysis_role`，期望值全部由 config 派生；旧 contract 下先 FAIL 留证，修订后 PASS |

**双轨独立重算**（`config/decode_mr_strict_wald.py` → `layer1/mr_primary_strict_wald.tsv`、`layer1/mr_primary_method_comparison.tsv`）：严格 Wald 版 8/8 null、min p = **0.116326**（MMP9）、min BH q = **0.624339**、无 p<0.05；4/4 单 lead 蛋白与既有 primary 的 OR/p 逐位一致（实现正确性校验）。**两版均无显著性结论变化**，因此修订不是结果驱动的选方法。唯一实质差异：HMOX1 在严格 Wald 下方向翻转（OR 0.789 → 2.081），必须如实披露。

**两项遗留缺口已于第三轮闭环（2026-11-07，均未重跑主分析）**：

① **修订后 7 蛋白主家族多重校正已派生**：`config/recompute_primary_family_correction.py` 从 `layer1/mr_pqtl_ards.tsv` 的 `analysis_role==PRIMARY` 行派生 BH/Bonferroni（**没有任何 β/SE/p/OR 被重算或覆盖**），产物 `layer1/mr_primary_amended_family_correction.tsv` + `_summary.tsv`；`config/verify_amended_family_correction.R` 用 R 原生 `p.adjust(method="BH")` 独立复核 **14/14 PASS**（最大差 1.11e-16）。结果：n_family=7、min p = **0.116326**、min BH q = **0.761547819140777**、min Bonferroni = **0.814278784647664**（MMP9）。**BH q 与历史 8 蛋白值 0.762 数值巧合相同**——BH step-up 取反向累积最小值，最大 p（TXNDC5）仍在家族内且 rank-1 的 n×min(p) 更大，故 n 从 8 降到 7 不改变 min(q)；但这是**数值巧合，不是可以引用历史 8 蛋白派生链的许可**。Bonferroni 确实从 0.930604 变为 0.814279。严格 Wald 并列敏感性轨道按同一 7 蛋白家族得 min BH q = **0.631805**（历史 8 家族 0.624339）、min Bonferroni = 0.814279。所有 7 行仍全 null，无 p/q < 0.05。历史 `p_fdr`/`p_bonferroni` 列在 `mr_pqtl_ards.tsv` 中逐字保留，并在 `transform` 列标注为 historical。

② **面板 112 行 `note` 已原地修正**：`config/materialize_panel_method_labels.py` 按每行自带的 `n_iv` + config 的 `mr_min_iv_for_ivw=3` 重新派生标签，与修订后生成器 `config/decode_mr_panel.py:305-332` 的模板逐字一致（脚本内含模板漂移断言）。**70 行标签改变、0 个非 note 单元格改变**，逐字节对照 tag `v0.2.0-protocol-amendment` PASS；标签分布 55 单 IV Wald / 39 多 IV `IVW_fixed` / 15 `n_iv=2` exploratory / 3 `NO_HARMONISED_IV`。**不需要 live OpenGWAS JWT、不需要重拉关联数据**：修标签是元数据操作，重跑生成器反而会静默替换 112 个已哈希估计，故明确不做。产物：`layer1/decode_mr_panel_note_correction_audit.tsv` + `_summary.tsv`。

**红线不变**：内表型/血细胞阳性不是 ARDS 因果；coloc INDETERMINATE 不写成"无共定位"；Du 2021 不作为可用结局；ARDS 7 步链维持 `PENDING`；稿件 Methods 与 Limitations 必须双处披露本次 post-hoc 修订，否则不得写 "pre-specified primary analysis"。

---

## 16. 2026-11-09 数值勘误（append-only，正文两处已就地改正并注明原文）

**起因**：为 A 路线稿件把「文档派生数字」落成可复算产物时，逐行核对权威 TSV，发现三处文档陈述与产物不符；按 2026-09-27 审核纪律，先审生成脚本的实现，再修产物，最后做全下游一致性扫描。

| # | 被取代的旧陈述 | 产物值 | 根因 |
|---|---|---|---|
| 1 | Addendum 5（在 `W0_MANUSCRIPT_STATEMENTS` 中）历史 8 蛋白家族 `Bonferroni = 1` | min Bonferroni = `0.93060432531161597`（MMP9）；8 行中 7 行被 clip 到 1 | 把「行的值」当成「家族最小值」；同文档自身 L803 已写 `0.930604 → 0.814279` |
| 2 | 「40 个疾病终点全 null」 | 40 个 DISEASE 行中 **1 个** nominal p<0.05（PSME2×Sepsis_critical_care，p=0.0430228）、**0 个** FDR 存活；全局 BH(112) min q = `0.105479024` | 把「无 FDR 存活」简写成「null」 |
| 3 | 「最小 BH(64)=0.208，无全局 FDR 显著」 | min BH(64) = `1.6555584×10⁻⁵`（ENPP2×Platelet_repl，p=2.58681×10⁻⁷），55 个有 p 的行中 **1 个** FDR 存活 | **上游代码 bug**：`config/decode_mr_replication.py` 把按原索引存的 `bh[i]` 按 rank 写成 `bh[j]`，40/55 行 q 值错配 |

**修复内容**：`config/decode_mr_replication.py` 改为按原索引写回；新增 `config/repair_replication_bh64.py`，从既有 `p` 列以 m=64 重算 BH，只替换 `layer1/decode_mr_replication.tsv` 的 `p_BH64` 单元格。逐单元格字节级 diff 对照 `HEAD` 确认：β/SE/p/effect/CI/Q/verdict/source_status **全部逐字不变**，CRLF 与列序不变；**未重跑 MR、未用 JWT/网络**。R `p.adjust(p,"BH",n=64)` 独立复核 **8/8 PASS**（最大绝对差 4.8×10⁻⁷，全部来自 `%.6g` 六位有效数字舍入；最大相对差 1.68×10⁻⁶）。修补前状态保存在 `C:\Users\Administrator\w0_replication_bh64_backup_20261109\`、`draft/layer1/*_PREREPAIR_20261109.tsv` 与 git 历史；逐行审计见 `layer1/replication_bh64_repair_audit.tsv`。

**结论边界不变**：该 FDR 存活项是 UK Biobank 重叠的 `DISTINCT_SOURCE_TECHNICAL_REPLICATION`，**不是独立人群复制**；真正非 UKB 的 ENPP2 复制仍为 `p=0.949776, NOT_replicated`。112 面板仍无任何检验过 BH(112)。不得写成「independent replication」或 ARDS 因果证据。

**派生数字产物（新建）**：`draft/layer1/derived_family_bonferroni_reconciliation.tsv`、`derived_panel_multiplicity.tsv`、`derived_replication_audit.tsv`、`derived_numbers_summary.tsv`、`derived_numbers_rcheck.tsv`，以及可复算脚本 `draft/config/recompute_derived_numbers.py` + R 独立复核 `draft/config/verify_derived_numbers.R`。三处勘误的完整英文台账见 `W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 6。



