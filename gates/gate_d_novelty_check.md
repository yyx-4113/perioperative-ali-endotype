# Gate D — 去重 / 新颖性检查清单（手动 gate，非脚本）

> 触发点：投稿前。PROTOCOL §9 引用本文件；期望产出为 iThenticate 报告 + 本清单签字版。
> 复核日期基线：2026-11-06；**第二轮 live 联网复核：2026-11-09**（见 §1.1、§4）；**第三轮 2026-11-09：第 21 条参考文献与伴随来源的元数据核实**（Crossref + 机构 DSpace REST API，见 §2 第 9 项）。
> 竞品状态须在投稿前再次重新联网核实（注册状态、见刊状态会变化）。
> **边界声明**：本轮为定向检索，不是系统综述。不得据此写"无人做过 / first / novel"一类绝对结论。

## 1. 已知最近的先验 / 竞品（逐一比对）

| 竞品 | 类型 | 与本项目重叠点 | 本项目差异化要点 | 核实状态 |
|---|---|---|---|---|
| PMC11167213 = Cao et al., *Intensive Care Med* 2024, PMID 37922010, doi:10.1007/s00134-023-07248-9, "Identification of genetic profile and biomarkers involved in acute respiratory distress syndrome" | generic ARDS MR-pheWAS + 转录组 + 小鼠 + 列线图（AUC 0.791） | MR、转录组、hub 基因 | 本项目为**公共数据再分析**、围术期 CPB vs OLV 双术式对比、共定位模型依赖与资源审计；不做全体表型扫描、不建 nomogram、不声称外部验证 | **2026-11-09 live 复核**：题名/PMID/DOI/期刊确认 |
| ChiCTR `proj=315873` **＝** `ChiCTR2600133336`（同一注册：前者为项目 ID，后者为注册号） | "Perioperative Acute Lung Injury: Oxidative Stress and Immune Response — A Study of Molecular Mechanisms Based on Mendelian Randomization and Single-Cell Transcriptome Analysis"；赣南医科大学第一附属医院麻醉手术中心；前瞻性、目标 30 例肺叶切除、伦理批件 LLSC-2025555、状态"尚未开始"、最近更新 2026-09-24 | 围术期 ALI、MR、OLV/肺切除、单细胞 | **公共数据再分析**（无前瞻采集）+ 双术式对比 + endotype 分层；不建预警模型、无单细胞实验 | **2026-11-09 live 复核**：官网 `showprojEN.html?proj=315873` 确认。⚠️ 旧版清单把这两个编号并列为两项独立竞品，属**重复计数**，已合并 |
| ~~ChiCTR2500115627~~ | **实为** "Development and Validation of a Risk Prediction Model for Hypoxemia in the Post-Anesthesia Care Unit after Cervical Spine Surgery"（颈椎手术患者全麻复苏期低氧血症风险预测模型），赣南医科大学第一附属医院，观察性研究，注册 2025-12-29 | 旧版清单误记为"赣南医大围术期 ALI 系列" | **非竞品**：主题为 PACU 低氧血症预测，与围术期 ALI 机制/遗传学无直接重叠 | **2026-11-09 live 复核：纠错，从竞品表移除** |
| CAPS（*Int J Surg* 2023, PMID 37528797, doi:10.1097/JS9.0000000000000434, NCT04696172, TXNDC5/CTSL/NPC2 + 临床因素列线图；内部 10 折 AUC 0.839、外部验证 AUC 0.820） | 三队列前瞻嵌套病例对照 + 血浆蛋白质组 + 大鼠 LIRI | CPB-ARDS 风险因子、蛋白标志物 | **不重复预测模型、不引用其数值、不声称外部验证**（本项目无蛋白矩阵、MIMIC 无蛋白测量）；仅作文献 anchor 与方向性一致性检验 | **2026-11-09 live 复核**：PubMed / 期刊全文确认 |
| Liu W, Liu Y, Zeng Z. *Cureus* 2026;18:e112627（2026-07-13 发表，PMID 42597971）"The Identification and Experimental Validation of Monocyte/Macrophage-Related Inflammatory Hub Genes in Ventilator-Induced Lung Injury" | 7 个小鼠 VILI GEO 数据集整合 + WGCNA/LASSO/SVM-RFE/RF + 动物验证；Ccr1/Mmp9/Il36g（AUC 0.987/0.891/0.883） | 复用部分 GEO、hub 基因、GO 富集 | 自建入排标准、跨平台 meta 范式、跨物种对比框架；hub 数值**独立复算**，不引用其数值 | **2026-11-09 live 复核**：全文与摘要确认 |
| Liu et al., Research Square preprint, doi:10.21203/rs.3.rs-8751380/v1（2026）"Identification of biomarkers associated with acute lung injury after cardiopulmonary bypass by integrative transcriptomic analysis and clinical validation" | 小儿 CPB 多组学整合，CD163/IL10/PPARG 三基因签名 | 复用同样三个 GEO、CPB 场景 | 签名**独立复算**、不引用其数值、纳入双术式对比 | **2026-11-09 live 复核**：确认为**未同行评议** preprint，引用时须明示 |
| **【新增 2026-11-09】** ATS 2026 会议摘要 A103-03, *Am J Respir Crit Care Med* 2026;212(Suppl 1):A103-03（Chernet D, Kidane B 等；`aamag162.4663`）+ University of Manitoba 硕士论文（Chernet D, 2026-08, handle 1993/39952） | 人类 OLV 肺切除术后呼吸衰竭的**BALF / 血浆 DIA 蛋白质组**：556 例前瞻队列中 14 例病例、27 例匹配对照；post- vs pre-OLV 通气侧 BALF 中 **ENPP2 与 PSME2 显著上调**，另有 ILF3；血浆 PEPB1 上调；NETosis 通路富集 | **与本项目两个核心基因（ENPP2、PSME2）及 OLV 场景直接重合**；且为人类手术特异的一手蛋白数据 | 本项目为**遗传 cis-pQTL + 共定位模型依赖 + 伪复制审计 + 双术式 GO-BP 重叠**，不涉及蛋白测量、不复现其蛋白结果；该工作可作为**方向性外部一致性**的背景，但**不是本项目的验证**（不同测量层、不同结局定义、无个体级数据） | **2026-11-09 live 发现；同日作者确认引用**：已补 `[R21]`（Crossref DOI `10.1093/ajrccm/aamag162.4663`；Europe PMC 实测 0 命中）与伴随来源 C1（University of Manitoba MSpace DSpace REST API 核实，handle `1993/39952`），并在 Introduction / Discussion 显式写出「方向一致但非验证」。⚠️ 硬约束仍有效：**不得声称"首次将 ENPP2/PSME2 与 OLV 关联"或任何优先权**（→ §2 第 9 项已闭合） |
| **【方法学邻近，新增 2026-11-09】** PMC12256341（metabolome-wide MR 中对 H3>0.8 区域加用 coloc SuSiE plugin）、PMC8504726（"A more accurate method for colocalisation analysis allowing for multiple causal variants"） | 多因果变异下的共定位方法 | 支持"单因果模型 H3 结论可被多信号模型改写"这一前提 | 本项目贡献是**在围术期 pQTL 语境下的 4/4 区域官方 `coloc.susie` 实证复核 + 资源审计**，**不是共定位方法学首创** | **2026-11-09 live 复核**：题名/主题确认；引用时不得写成方法首创 |

### 1.1 本轮 novelty 结论（有边界）

定向检索**未发现**与本项目「OpenGWAS byte-identical 重复上传导致的伪复制审计 + 4/4 高信号区域官方 `coloc.susie` 复核 + CPB/OLV 双臂 GO-BP 重叠及敏感性」这一组合完全相同的已发表工作。但：

- 检索非系统综述，故**不得写"无人做过 / first / first-ever / novel method"**；
- ENPP2/PSME2 与 OLV 的蛋白层面关联**已有 2026 年人类一手数据**（上表新增行，已显式引用为 `[R21]` / C1），本项目只能声称**遗传工具层面的模型依赖性证据与资源审计**，不得写成优先权或相互验证；
- 共定位多信号方法本身**已有成熟文献**，本项目不得声称方法学首创。

## 2. 强制检查项

- [ ] iThenticate 相似度报告（含方法学段落、数据可得性声明、局限段）。
- [ ] 每篇稿件须包含 **surgery-specific primary data**（CPB 或胸科肺切除特异的一手分析），不得仅用 generic ARDS 数据切片。
- [ ] 正文明确写出：Layer 1 为**共享因果背景**，对两术式无鉴别力（避免"三层闭环互相验证"的过度声称）。
- [ ] 正文明确写出：Layer 2 两臂存在物种/组织/平台/年龄/时点六维混杂，H1 为**假设生成**而非验证（除非 Go/No-Go 找到人类 OLV 数据并完成匹配敏感性分析）。
- [ ] 正文不得出现"CAPS 外部验证""AUC 复现 0.820""Berlin ARDS"等已否决表述。
- [ ] 数据可用性声明：实名仓库 URL **仅在仓库真实创建后**写入 + 版本 tag + MANIFEST 校验和；禁止 "available on request"。
- [ ] 所有数字（病例数、样本量、AUC、PP.H4、OR）可追溯到产物文件，且与 MANIFEST 中的产物版本一致。
- [ ] 投稿前重新联网核实竞品注册/见刊状态与本项目引用的期刊指标（IF/JCR 分区一律现查，不凭记忆）。**2026-11-09 已完成竞品状态 live 复核（§1）；期刊指标仍一律未查（目标期刊 TBD）**。
- [x] **【2026-11-09 已闭合，作者确认】** 显式引用 ATS/AJRCCM 2026 A103-03 `[R21]` 与 Manitoba 硕士论文（伴随来源 C1，`http://hdl.handle.net/1993/39952`）中人类 OLV BALF 蛋白质组的 ENPP2/PSME2 结果，说明其与本项目遗传层面结果**方向一致但非验证关系**，未写任何优先权暗示。`[R21]` 经 Crossref 核实（Europe PMC 0 命中），C1 经机构 DSpace REST API 核实（无 DOI/PMID，不编号）；`draft/config/verify_references.py` 已重跑，21/21 `VERIFIED`，§10、`references.md`、`references_verified.tsv`、正文计数与 Gate D 报告全部同步；稿件 §9 ledger 增 #8。

## 3. 判定

- Gate D 为**人工判定 gate**，无脚本自动通过。
- **2026-11-09 结论：需补材料（NEEDS MATERIALS）**。可自动/可联网部分已执行（见 `draft/gate_d_automated_report.md`）；§2 第 9 项新竞品引用**已于 2026-11-09 经作者确认闭合**。仍未闭合：iThenticate、实名远端 URL + Zenodo DOI、期刊指标、作者签字。
- 结论记录：通过 / 需补材料（列出具体项）/ 不通过。签字人 Yongxin Yang（单作者）。**本轮无人签字。**

## 4. 2026-11-09 复核范围与未覆盖范围（诚实披露）

**已做**：上表全部竞品的题名/标识/状态定向联网核对；两处注册编号纠错（合并 `proj=315873` 与 `ChiCTR2600133336`；移除误标的 `ChiCTR2500115627`）；新发现一条同基因 OLV 蛋白质组竞品；两条方法学邻近文献；`draft/config/gate_d_automated_scan.py` 的自动部分重跑；第 21 条参考文献经 Crossref 核实（Europe PMC 无收录）、伴随学位论文经机构 DSpace REST API 核实，21/21 `VERIFIED`，§10 / `references.md` / `references_verified.tsv` 与正文计数同步，并新增引用完整性自动断言。

**未做（不得表述为已完成）**：系统综述 / PROSPERO 注册检索；Embase、Scopus、Web of Science 全库检索；任何期刊的 IF、JCR/CAS 分区、CiteScore、SCIE 状态、APC 或字数限制核实；iThenticate；竞品的全文数据提取（本轮仅核实 `[R21]` / C1 的书目元数据，未提取其蛋白定量结果）；本项目的**期刊定稿版**投稿包与期刊格式排版（2026-11-09 已完成的是 `draft/manuscript/submission/` 下的**期刊中立内容包**与 `draft/manuscript/supplement/` 补充材料，二者均已封版，但不含期刊格式、实名 URL/DOI、iThenticate 与作者签字）。
