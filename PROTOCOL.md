# 围术期急性肺损伤对比 Endotype 项目 · 统计分析方案（PROTOCOL）

> 版本：**v1.1** · 起草 **2026-11-06** · **同日复核后硬修订** · 作者：Yongxin Yang（单作者，ORCID 0009-0004-9698-6552）
> 关联文档：`ROADMAP.md`（路线图/创新性定位/数据矩阵）、`MIMIC-IV_CREDENTIALING.md`（MIMIC 准入档案）
> 定位：基于公共数据库（因果遗传 + 转录组 + 临床 EHR）的**整合再分析**，非前瞻性临床采集。
> 纪律基线：本项目继承既往审核纪律——**gate 期望值必须派生自权威产物文件、禁止硬编码**；**动工前每个 accession 须在其宿主复核**（Gate A）；**每数字须可追溯至产物文件**（Gate E）。

---

## 0. 文档状态与变更

| 版本 | 日期 | 变更 |
|---|---|---|
| v1.0-draft | 2026-11-06 | 由 ROADMAP v0.1 升级为正式统计分析方案；并入 Layer 3 MIMIC 细化；数据矩阵引用已核实结果（见 ROADMAP §1.2–1.4 的 2026-11-06 收口） |
| **v1.1** | **2026-11-06** | 按 `REVIEW_PROTOCOL_v1.0_2026-11-06.md` 执行全量硬修订（6 致命 / 11 重大 / 9 一般·建议，覆盖矩阵见 `REVIEW_FIXES_2026-11-06.md`）：config 与 ID 清单/JWT、MIMIC-IV v3.1 SQL、Gate A–E 与声明一致性、人类 OLV 检索（**Go/No-Go = No-Go**）、真实病例数 **716/4,399** 与 power 探针、Layer 1 重定位、**Gate C 中立性**、删除 CAPS 外部验证/AUC 复现 claim；**H1 降为假设生成级**，全文禁用"三层闭环互证/验证两种 endotype" |
| **v1.2** | **2026-11-08** | **post-hoc amendment #2**（`PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md`，用户指令确认后执行）：主要科学问题由「验证两种 endotype 可分」重登记为「共定位结论的模型依赖性 + 内表型证据分级」；§1.1 原文以引用块保留，新增 §1.3a 证据分层与 §1.5 强制双处披露。**不改任何数值、阈值、估计量、区域、gate 判定逻辑或 `central_config.yaml`；未重跑任何分析**；`mr_min_iv_for_ivw=3`、`coloc_pp_h4=0.70`、ARDS 7 步链 `PENDING`、Layer 3 `LOCKED` 均不变。修订前全文存于 tag `v0.2.1-family-correction-panel-labels`，本次封版见 `ROADMAP.md` §7.8 |

> 本方案为**预注册式 protocol**——在动工（Layer 1 可行性探针之前）落成，避免分析途中临时变更假设导致选择性报告。
>
> ⚠️ **v1.2 的 §1 修订是 post-hoc（全部结果已知后）**，不是预注册变更。稿件必须在 Methods 与 Limitations 双处披露本次修订与 2026-11-07 的估计量修订，否则不得使用 "pre-specified primary analysis"；详见 §1.5 与 `W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 5。

---

## 1. 研究问题与假设

> **§1 已于 2026-11-08 按 post-hoc amendment #2 修订（v1.2）。** 修订发生在全部分析完成并查阅结果之后，**仅改变「哪个问题被指定为主要」**，不改变任何数值、阈值、估计量、结局区域或 gate 判定逻辑，也未重跑任何分析。原始登记条文以引用块保留；执行记录见 `ROADMAP.md` §7.8 与 annotated tag `v0.3.0-a-route-re-registration`。本次修订使稿件只能是 **hypothesis-generating / methodological**；禁用 "pre-specified primary analysis" / "confirmatory" / "validated"（§1.5）。

### 1.1 研究问题（Research Question）

> **【v1.1 原始登记（保留，已不再作为主要问题）】** 围术期急性肺损伤（perioperative ALI / post-CPB ARDS 与 OLV 肺损伤）是否为**两种机制可分的 endotype**，而非单一疾病实体？
>
> 该问题在 2026-11-06 已被判为**在登记 claim 级别不可检验**：人类 OLV 配对转录组 Go/No-Go = No-Go、两臂六维不可比、Layer 1 对两臂零鉴别力、ARDS 结局仅 716 例（最小可检出 OR 1.894674）。继续以它为主要问题只能得到 null，并将已完成分析中四类可报告的定量发现变成事后挑选。

**【v1.2 现行主要问题（post-hoc 重登记，2026-11-08）】**

> **Primary question (methodological / genetic-architecture, NOT a clinical or ARDS-causal question):** In perioperative-ALI-relevant inflammatory loci, do colocalisation conclusions depend on the single-causal-variant assumption, and what is the evidentiary grade of the resulting endophenotype signals once public-database duplication and cross-arm transcriptomic confounding are accounted for? The CXCL8–neutrophil-count region is used as the worked example.

**次要问题**：(i) 公共 GWAS 资源中表观「复制」有多少来自 byte-identical 重复上传；(ii) 两臂通路重叠在预注册置换零分布下有多大、对分析选择有多敏感；(iii) 当前 ARDS GWAS 能检出与不能检出的效应量边界。

**重登记不改变**：112 面板检验及全局 BH(112)、64 复制检验及 BH(64)、8 蛋白主 MR 与 7 蛋白 PRIMARY 家族校正、严格 Wald 并列轨道、9 行 ARDS coloc、5 项 Layer 2 敏感性——**全部照报，含所有 null**；不新增任何结局、估计量、区域或检验；不做事后结局挑选。

### 1.2 主要假设（H1，**假设生成级 / 非验证级**；F1/S2 修订）
> **claim type 降级（2026-11-06）**：Layer 2 两臂在**物种、组织、细胞组成、平台、年龄、时点设计**六个维度同时不可比（§5.5），且人类 OLV 公开转录组检索结果为 **No-Go**（§3.3）。因此本方案**不得声称"验证两种 endotype 可分"**。H1 降级为：**提出并初步刻画两种候选 perioperative ALI endotype 的分子特征，生成可供后续同物种/同组织研究检验的假设**。全文结论措辞同步，禁止使用"证实 / 验证 / 三层闭环互证"。

**工作假设（待生成，非验证）**：CPB-ARDS 与 OLV 肺损伤可能由不同的主导病理轴驱动：
- **CPB 候选 endotype**：缺血/再灌注 + 内皮损伤 + 全身炎症 + 输血相关，锚定信号 **TXNDC5 / CTSL / NPC2、CD163 / IL10 / PPARG、CCL2 / IL6 / IL8 / EGR1**。
- **OLV 候选 endotype**：机械牵张 + 局部 I/R + 中性粒/NET 主导，锚定信号 **TLR2 / HMOX1 / MMP9 / IL6 / IL1B、CCR1 / IL36G、ENPP2 / PSME2 / ANXA1**。

**可证伪条件**：见 §5.5（预注册 overlap 置换检验 + 物种/组织匹配敏感性分析）；若未通过，须明确报告"未观察到可分性"，不得事后修改假设（§0.16）。

### 1.3 次要假设（H2–H4，可证伪化修订）
- **H2（因果，定位更正）**：炎症蛋白（pQTL 工具）对 generic ARDS 的效应可被估计并报告效应量/95% CI/power；**该层为共享因果背景，不检验两臂差异**（F4，见 §2/§4）。
- **H3（转录，M7 修订）**：两臂富集通路的**重叠程度低于预注册的置换零分布**（统计量 = 通路集 Jaccard 指数；10,000 次随机基因集置换构造 null；阈值见 §5.5 / config）。不再使用不可证伪的"互不重叠"；未通过则报告"未观察到低于随机预期的分化"。
- **H4（临床，M7 + F6 修订）**：MIMIC-IV 两个手术亚群中，无监督聚类可得到**稳定且与临床结局相关**的 ≥2 个亚表型（预设 PAC / silhouette 阈值、bootstrap 稳定性、与已知 ARDS 亚表型对齐度、组间结局差异，见 §5.5）。因 MIMIC 无蛋白测量，**仅做 CAPS 报告风险因子的方向性一致性检验**，不声称外部验证、不声称 AUC 复现。

### 1.3a 证据分层与 claim 等级（v1.2 新增）

> 原 §1.2 H1 与 §1.3 H2–H4 **仍作为预指定假设保留、全部报告**，但稿件的主问题框架改为本节的分层；分层只改变「哪个结果被称作 primary」，不改变任何数值、检验或校正家族。

| 层级 | 内容 | 允许的 claim 等级 | 产物 |
|---|---|---|---|
| **PRIMARY（重登记，post-hoc）** | 4 个高信号区域官方 `coloc.susie` 判定；CXCL8 × Neutrophil_count 共享可信集对 | 模型依赖的遗传架构发现；**假设生成级**，非 ARDS 因果 | `layer1/coloc_susie_official_all_regions.tsv`、`_all_pairs.tsv`、`_all_cs.tsv` |
| 次要 1 | OpenGWAS byte-identical 重复上传审计、伪复制撤回 | 资源质量 / 方法学发现 | `layer1/decode_mr_replication.tsv`、`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` A3 |
| 次要 2 | 两臂 GO-BP Jaccard + 10,000 置换 + 3 项已执行 / 2 项不可执行敏感性 | 假设生成级，须显式说明依赖分析选择 | `layer2/overlap_permutation.tsv` |
| 次要 3（效力边界） | 8 蛋白 ARDS MR（7 PRIMARY + 1 `EXPLORATORY_ONLY`）、修订后家族校正、严格 Wald 并列轨道、ARDS coloc INDETERMINATE、mRnd 触发阈值 | **underpowered null**，不得写成「无效应」 | `layer1/mr_pqtl_ards.tsv`、`mr_primary_amended_family_summary.tsv`、`coloc_eqtl_ards.tsv`、`decode_ards_trigger_thresholds.tsv` |
| 探索性（全报告） | 112 检验面板、64 检验复制面板、ENPP2 非 UKB 复制失败、FinnGen 敏感性 | 仅 nominal 信号，无 FDR 存活 | `layer1/decode_mr_panel_estimates.tsv`、`decode_mr_nonukb.tsv`、`decode_mr_replication.tsv` |

**硬规则**：分层不授权删除或淡化任何 null 结果；三组 MR 校正数字（历史 8 蛋白 / 修订后 7 蛋白 PRIMARY / 严格 Wald 7 蛋白）不得混用；面板全局 BH(112) min q = 0.1055 未过 FDR，须明示；CXCL8 共享信号须附「同区域亦含 H3 信号、终点为中性粒细胞计数而非 ARDS」限定语。

### 1.4 不做的事（明确边界，防切片/重复）
- 不重做 generic ARDS 的全体表型 MR-pheWAS（已有 PMC11167213）。
- 不重复姚尚龙组 CAPS 的预测模型；其 marker 列表仅作**文献 anchor** 与风险因子方向性一致性检验（**无原始蛋白矩阵、MIMIC 无蛋白测量 → 不做外部验证**）。
- 不声称前瞻性临床采集（本项目为公共数据再分析）。
- **（v1.2 追加）** 不把主要科学问题写成「验证两种 endotype」或「蛋白→ARDS 因果」。
- **（v1.2 追加）** 不因重新登记而追加任何新的结局、估计量、区域或检验；不做事后结局挑选。
- **（v1.2 追加）** 不把 CXCL8 共定位称为 "confirmed shared causal variant" 而不附「同区域亦含 H3 信号、终点是中性粒细胞计数而非 ARDS」的限定语。

### 1.5 Post-hoc 修订与强制披露（v1.2 新增）

本项目有**两次** post-hoc 修订，稿件必须同时披露：

| 修订 | 日期 | 内容 | 强制文本出处 |
|---|---|---|---|
| #1 主估计量 | 2026-11-07 | `n_iv==1` Wald ratio / `n_iv>=3` 固定效应 IVW / `n_iv==2` `EXPLORATORY_ONLY`；Gate B 先在旧 contract 下 FAIL 留证再修订 | `PROTOCOL_AMENDMENT_2026-11-07.md` §7；`W0_MANUSCRIPT_STATEMENTS_2026-11-06.md` Addendum 5 |
| #2 主要科学问题 | 2026-11-08 | §1.1 重登记为「共定位模型依赖性 + 内表型证据分级」 | `PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md` §3.1（英文原文，可直接引用） |

**规则**：Methods 与 Limitations **双处**写入两段英文披露原文；缺任一处，全文禁用 "pre-specified primary analysis"、不得称 "confirmatory" / "validated"。确认性 claim 只能来自独立数据上的前瞻注册。本次**未改** `config/central_config.yaml`，`mr_min_iv_for_ivw=3`、`coloc_pp_h4=0.70`、全局校正家族、Gate B/C/E 判定逻辑一律不变。

---

## 2. 研究设计总览

```
                候选 Endotype 对比框架（CPB vs OLV，**假设生成级**）
   ┌─────────────────────────────────────────────────────┐
   │ Layer 1  共享因果背景 / 靶点筛选（公开）              │
   │   pQTL / eQTL  →  generic ARDS GWAS (MR + coloc)     │
   │   └─ 两臂共用，对 H1【零鉴别力】，不进入 H1 验证链    │
   ├─────────────────────────────────────────────────────┤
   │ Layer 2  对比层（公开）                               │
   │   CPB 人类 3 GEO  vs  VILI/OLV 小鼠 7 GSE            │
   │   ⚠ 六维混杂 → Jaccard + 置换检验 + 四项匹配敏感性   │
   │   claim = 假设生成，不是验证                         │
   ├─────────────────────────────────────────────────────┤
   │ Layer 3  临床层（MIMIC 待授权，Go/No-Go G2）          │
   │   心脏手术 vs 胸科肺切除亚群                         │
   │   → P/F 低氧血症表型 + 聚类稳定性 + 方向性一致性检验 │
   └─────────────────────────────────────────────────────┘
   合成产物：两种**候选** endotype 的初步分子刻画（假设生成）
```

> **定位更正（F4）**：Layer 1 的结局是 **generic ARDS**，CPB 与 OLV 两臂共用同一套工具与结局 → 它对"两种 endotype 是否可分"**没有任何鉴别力**。因此 Layer 1 只提供共享因果背景与可药靶点候选，**不纳入 H1 验证链**。三层之间是**分层证据拼图**，不是"闭环互证"；真正承载"对比"的只有 Layer 2（受六维混杂约束）与 Layer 3（待解锁）。全文禁止使用"三层闭环交叉验证/互为验证"等措辞。

**Layer 3 状态**：凭据申请已提交（2026-11-06，审核中，预计 ~2026-11-20 出），当前为**"已就绪待解锁"**。SQL/人群定义/聚类计划已预先写好（见 §6），授权后执行；**Layer 1 / 2 不依赖 MIMIC，但启动前有 W0 硬前置**（OpenGWAS v4 JWT + 逐 ID `/gwasinfo` 核实 + IV 数/效力探针），完成后方可并行启动（G3）。数据可得性核查（Gate A）已于 2026-11-06 完成并写入 `data_manifest.tsv`；**ID 核实尚未完成，不得跳过**。

---

## 3. 数据来源清单（引用 ROADMAP §1，已核实）

### 3.1 因果遗传层（**共享因果背景 / 靶点筛选**；2026-11-06 复核 + 有效 JWT 宿主实测后修订，F3/M1/M2/G6/G7）
| 数据 | ID / 来源 | 用途 | 核实状态（2026-11-06） |
|---|---|---|---|
| ARDS GWAS（主结局） | `GCST90700332`，GWAS Catalog（Guillen-Guio, *EBioMedicine* 2025, **PMID 41033104**） | MR 结局 | ✅ 官方 study 页 + **FTP full summary statistics（CC0）**。discovery = **716 病例 / 4,399 对照**（395 欧洲病例 + 321 多祖先病例；1,150 + 3,249 对照）；replication = **430 / 1,398**。⚠️ 对照为**未发生 ARDS 的危重症高危患者**，非一般人群；多祖先须分层；与含 UK Biobank 的暴露源的样本重叠须量化。本地文件**必须显式列映射**（见 §4.1） |
| ARDS GWAS（敏感性） | OpenGWAS `finn-b-J10_ARDS`（**FinnGen 早期 release，year 2021**） | 敏感性结局 | ✅ **宿主实测**：`GET /gwasinfo` 全量枚举（50,066 数据集）+ `POST /gwasinfo` 200 返回该 ID；trait "Adult respiratory distress syndrome"，**165 病例 / 216,363 对照 / 16,380,461 SNP**，欧洲人群、HG19/GRCh37。`config/gwas_metadata_20261106.csv` ⚠️ **版本错配已查明**：旧稿的 **431 病例 / 493,301 对照是 FinnGen R12** 官方 `J10_ARDS`；全库扫描确认 **OpenGWAS 无任何 R12 ARDS 数据集**。若必须用 R12，须从 FinnGen 官方另行下载（**未做**）；二者严禁混写 |
| 蛋白 QTL | Sun 2018 `prot-a-*`；现代源见 `config/pqtl_source_registry.tsv` | 暴露候选 | ✅ **3,282 个 `prot-a-*` 具体 ID 已全量枚举并宿主核实存在性**（`config/opengwas_ids_prot_a.tsv`；抽检 `prot-a-1` 返回 200，N=3,301、10,534,735 SNP）。⚠️ `prot-a` 本身是前缀、`NOT_CALLABLE`；实证 **2,995 蛋白 / 1,927 pQTL / N=3,301**（平均 <1 工具/蛋白），**不是"IV 多、效力高"的阳性主干**（F2）；**每蛋白工具数仍未测（W0 探针）**。现代候选 **deCODE Ferkingstad 2021**（4,907 aptamers / 18,084 关联，冰岛队列、与 UKBB 重叠风险低、下载为 SPA/表单、**许可未明示**）与 **UKB-PPP Sun 2023**（2,923 蛋白 / 14,287 primary 关联，**CC BY**，但含 UKBB → 与本结局 GWAS **样本重叠**）：宿主/许可/规模已于 2026-11-06 联网核实。`Pietzner 2021` 已剔除（复用 Sun 2018，非独立源）；`GCST90085490` 为二手文献误引（实为 RA exome burden） |
| 表达 QTL | Vosa 2018 `eqtl-a-ENSG*` | 共定位 | ✅ **19,935 个基因级具体 ID 已枚举**（`config/opengwas_ids_eqtl_a_ENSG.tsv`；抽检 `eqtl-a-ENSG00000000003` 返回 200，N=9,188）；`eqtl-a` 本身 `NOT_CALLABLE`。coloc 只针对预设 H1 锚点基因座，不做全血 cis/trans 全集 |
| 暴露：脓毒症 / 肥胖 / 吸烟 | IEU `ieu-b-4982` + FinnGen | 因果修饰（非主结论） | ✅ `ieu-b-4982` **trait 已确认 = "Sepsis (critical care)"**（Hamilton F 2021, UK Biobank），**1,380 病例 / 429,985 对照 / 12,243,372 SNP**；HES 二级诊疗编码、regenie v2.2.4（校正年龄/性别/chip/10 PC）。⚠️ 同为 UKBB 来源 → 与含 UKBB 的结局 GWAS **样本重叠须量化** |
| 暴露：炎症蛋白 | "Olink pQTL（IEU 新版）" | — | ❌ 无具体 ID、50,066 全库亦无此记录，不得写成可用数据 |

> 所有 OpenGWAS 调用均需 **v4 JWT**（`OPENGWAS_JWT`）。**2026-11-06 已用有效 token 实测完成**：`/gwasinfo` 的 JSON body `{"id":[...]}` 与 query multi `?id=A&id=B` **均可用**（默认 ieugwasr），裸数组 body 返回 500；无参数 POST 返回 **50,066 条 keyed-dict 全量目录**；**未知 ID 返回 200 + `[]`，故 2xx 不等于存在**，必须核对返回 ID 集合。产物：`config/opengwas_api_contract.json`、`config/opengwas_all_datasets_20261106.tsv`、`config/opengwas_catalog_subset_20261106.csv`、`config/gwas_metadata_20261106.csv`；台账 `config/gwas_id_registry.tsv`。**旧稿"~395 病例""3,282 蛋白公开 ✅""431 病例对应 `finn-b-J10_ARDS`"均为错误或未核实，已作废。**

### 3.2 CPB 特异组学（人类，已核实 GEO 公开 ✅ 2026-11-06）
| 数据 | 来源 | 类型 | 样本量 | 备注 |
|---|---|---|---|---|
| GSE143780 | UCSD Tu/Benner，JCI Insight 2021 (PMID 33232305) | 新生儿 CPB 循环白细胞 bulk RNA-seq | 35（5 患者×7 时点） | IL8/TNFα/necroptosis 轴 |
| GSE262146 | Seattle Children's Li，Cell Rep 2026 (PMID 41579376) | 新生儿 CPB PBMC snRNA + snATAC（10X Multiome） | 48（4 时点） | 经典单核细胞激活（SPTAN1/RAF1/STIM1/ORAI1） |
| GSE297377 | Boston Children's Yuki | 小儿心脏手术中性粒 bulk RNA-seq | 10 | 中性粒特异，量小 |
| 整合签名参考 | Liu et al. rs-8751380（preprint 2026） | 多组学整合（复用上述 GEO） | — | **CD163/IL10/PPARG** 三基因签名；**须独立复算**，勿直接引用其数值 |

### 3.3 OLV / VILI 组学（多为小鼠，七数据集已于 2026-11-06 核实 ✅）
**Cureus 2026 七数据集全貌锁定**（Liu W, Liu Y, Zeng Z, *Cureus* 18(7):e112627, DOI 10.7759/cureus.112627, 2026-07-13；方法正文 + 表 1 列出 7 个 GEO accession）。Gate A（VILI/小鼠臂）前置条件已满足；GSE18341、GSE85269 为本轮新增核实。

| # | GEO | 平台 | GEO 总样本 | Cureus 入组 (对照/VILI) | VILI 模型 | PMID | 关键注意 |
|---|---|---|---|---|---|---|---|
| 1 | GSE9314 | GPL1261 | 14 | 4/4 | VT 30 mL/kg 4h（rhPBEF 臂未入组） | 18658108 | 与 #2 同源 PBEF 研究 |
| 2 | GSE9368 | GPL1261 | 12 | 3/3 | 同上（age 8–12 wk） | 18658108 | 与 #1 同源 |
| 3 | GSE11434 | GPL1261 | 10 | 5/5 | driving pressure 20 cmH₂O 3h | 19447895 | 全量可用 |
| 4 | GSE11662 | GPL1261 | 12 | 3/3 | VT 30 mL/kg 4h（GADD45a-KO 臂未入组） | 19124556 | — |
| 5 | GSE18341 | GPL1261 | 30 | 4/4 | VT 15 mL/kg 2h（**含 LPS**） | 19901347 | 非纯机械 VILI |
| 6 | GSE85269 | GPL16570 (MoGene-2_0-st) | 12 | 3/3 | PIP 15 cmH₂O 2.5h（Zmpste24-KO 臂未入组） | 30158154 | Cureus 误标 GPL16750 |
| 7 | GSE86229 | GPL6246 (MoGene-1_0-st) | 35 | 5/10 | VT 35 mL/kg 3h（低牵张+高碳酸血臂未入组） | 28159772 | 高牵张 VILI 主干 |

**纪律**：GEO 总样本 ≠ Cureus 入组 N（修饰臂被剔）；跨平台须统一 gene 注释 + 校正；GSE9314/9368 同源防重复加权；GSE18341 含 LPS 须单独处理；Ccr1/Mmp9/Il36g 须独立复算。详见 ROADMAP §1.3。

### 3.3b 人类 OLV / 胸科公开转录组检索（**2026-11-06，Go/No-Go 决策点 → No-Go**）

**检索方法**：NCBI E-utilities `esearch`（`db=gds` 与 `db=sra`）+ `esummary` 逐条核验 + Europe PMC/PMC 全文数据可得性声明 + WebSearch 交叉检索。

| 检索式 | count | 判定 |
|---|---|---|
| `"one lung ventilation"` (gds) | **0** | 无 GEO 记录 |
| `"one-lung ventilation" AND "Homo sapiens"[Organism]` (gds) | **0** | 无人类 GEO 记录 |
| `"one lung ventilation" OR "one-lung ventilation"` (sra) | **0** | 无 SRA 记录 |
| `"atelectasis" AND "Homo sapiens"[Organism]` (gds) | **0** | 无人类 GEO 记录 |
| `"lung resection" AND "Homo sapiens"[Organism]` (gds) | 347 | 抽查 `GSE300685` = 可切除非小细胞肺癌 NK 细胞 scRNA，属**肿瘤研究**，非 OLV 暴露配对设计 |
| `"cardiopulmonary bypass" AND lung AND "Homo sapiens"[Organism]` (gds) | 222 | 宽泛命中，非 OLV 特异 |
| `"mechanical ventilation" AND lung AND "Homo sapiens"[Organism]` (gds) | 177 | 宽泛命中，非 OLV 特异 |
| `"lung resection" AND (ischemia OR reperfusion OR ventilation) AND "Homo sapiens"[Organism]` (gds) | **1** | `GSE75100` = 机械牵张肺泡上皮 AEII 细胞的 miRNA 芯片（人/小鼠/大鼠混合，6 样本，非编码 RNA），**非患者肺组织转录组** |
| `"postoperative lung injury" OR "postoperative acute lung injury"` (gds) | 3 | `GSE347446`（小鼠 LPS-ALI）、`GSE235367`（小鼠肝 I/R 远端肺损伤）、GPL1261 平台记录 —— 均非人类 OLV |

**唯一找到的人类 OLV 配对研究**（仅文献 anchor）：Zhang R et al., *One lung ventilation during thoracoscopic lobectomy alters lung microbiome diversity and composition*, **Sci Rep 2025;15:4937**, DOI 10.1038/s41598-025-89233-4, PMID 39929955, PMC11811219（南昌大学一附院；ChiCTR2500095243）。**49 例患者 / 98 份配对 BALF**（术侧肺 OLV 前 vs 后），16S rRNA 微生物组 + ELISA（IL-1β / TNF-α）；**未生成宿主转录组**；Data availability 逐字为 "All data generated or analysed during this study are included in this published article"，**无任何 SRA / ENA / GEO / CNGBdb / BioProject accession**，原始序列不可下载。可引用的结论：OLV 后 BALF 中 IL-1β、TNF-α 显著升高，且与 *Ralstonia* 丰度正相关。

- **人 OLV 蛋白组**（ENPP2/PSME2/ANXA1/PEBP1，Manitoba 硕士论文 2026）：非公开 ✗（仅学位论文，无公开 bulk）。

> **结论 = No-Go**：不存在可下载的人类 OLV / 胸科肺损伤配对转录组，F1 的六维混杂**无法用同物种同组织数据消除**。触发 §5.5 降级路径：**H1 降为假设生成级**，两臂只做"相对效应方向"比较 + 匹配敏感性分析，全文不得写"验证两种 endotype 可分"。若后续出现新的人类数据集，须重新执行本检索并更新 Go/No-Go 判定（记录检索日期与检索式）。

### 3.4 临床队列（授权门控）
| 数据 | 版本 | 状态 |
|---|---|---|
| MIMIC-IV | v3.1（2024-10，PhysioNet） | CREDENTIALED ACCESS（申请审核中） |
| eICU-CRD | PhysioNet | CREDENTIALED ACCESS（备选） |
| CAPS marker | Wang/Yao, Int J Surg 2023 (PMID 37528797) | marker 列表公开 ✅；原始蛋白沉积【未找到】→ **仅文献 anchor 与风险因子方向性一致性检验，不可做外部验证** |

---

## 4. Layer 1 方法学：共享因果背景 / 靶点筛选（MR / pQTL / eQTL 共定位；**不承担 H1 验证**）

### 4.1 软件、API 与认证（2026-11-06 复核 + 宿主实测，M1/M2）
- **R-4.4.3**（本机已装），包：`TwoSampleMR`、`MRPRESSO`、`coloc`、`ieugwasr`、`data.table`、`yaml`。
- **OpenGWAS v4 每个读端点需 JWT**：从环境变量 `OPENGWAS_JWT` 读取（脚本门控，缺失即 stop）；**token 绝不入仓库、绝不写日志**；`options(ieugwasr.api_root = "https://api.opengwas.io/api")`。2026-11-06 使用的重签 token 有效至 **2026-11-20**。
- **ID 核实流程（2026-11-06 已全流程实跑）**：`config/opengwas_verify.py --list-all` 枚举全量 50,066 数据集 → `--probe-contract --probe-id ieu-b-4982` 实测形状 → `--from-registry --ids ieu-a-2 prot-a-1 eqtl-a-ENSG00000000003` 逐 ID 核实（**5/5 返回**）。产物：`config/gwas_metadata_20261106.csv`、`config/opengwas_catalog_subset_20261106.csv`、`config/opengwas_api_contract.json`。**形状裁决**：JSON body `{"id":[...]}`（ieugwasr）与 query multi `?id=A&id=B`（Swagger）**都返回 200 且正确过滤多 ID**，默认取 ieugwasr；裸数组 body `["A"]` 返回 **500**；无参数 POST/GET 返回 **以 ID 为键的字典**（解析器已按此修正，原数组假设会静默产 0 行）；**未知 ID 返回 200 + `[]`，非 2xx 或返回体不含所求 ID 一律视为核实失败**。Gate A 只允许 `VERIFIED` 的**具体 ID** 进入提取。
- **旧 EBI GWAS Catalog REST 已下线**（2026-11-06 实测提示 v2 migration）；主结局改用官方 study 页 + **FTP full summary statistics（CC0）**本地文件，且**必须显式指定列名映射**（β/OR、se、p、effect_allele、other_allele、eaf、chr、pos），不得依赖 TwoSampleMR 默认列名。`GCST90700332` 是 GWAS Catalog 编号，**不是** OpenGWAS ID，不能 `extract_outcome('GCST90700332')`（全库亦无此记录）。
- **`prot-a` / `eqtl-a` 是 ID 前缀，不是可抽取数据集**：真实形态为 `prot-a-XXXX`（每蛋白一 ID，**3,282 个**）与 `eqtl-a-ENSG...`（每基因一 ID，**19,935 个**），清单见 `config/opengwas_ids_*.tsv`。`extract_exposures('prot-a')` 必然失败；coloc 亦不能对全血 cis/trans 全集做，须限定到候选基因座。台账见 `config/gwas_id_registry.tsv`（`NOT_CALLABLE` / `ENUMERATED` / `VERIFIED` 标记）。**枚举只证实 ID 存在，不等于工具变量可用**。
- **敏感性结局 FinnGen release 二选一（2026-11-06 新发现）**：OpenGWAS 全库**唯一**可调用的 ARDS 数据集是 `finn-b-J10_ARDS`，属**早期 release（165 病例 / 216,363 对照，year 2021）**；方案旧写的 **R12（431 病例 / 493,301 对照）不在 OpenGWAS 全库**，须从 FinnGen 官方另行下载（**未做**）。本项目敏感性分析若走 OpenGWAS 即用前者并如实写 165；**严禁把 431 与 `finn-b-J10_ARDS` 并列**。

### 4.2 分析主干（共享因果背景 / 靶点筛选，非 H1 验证链；F2/F4 修订）
> **定位更正**：本层结局为 generic ARDS，CPB 与 OLV 两臂共用，对"两种 endotype 可分"**零鉴别力**；故不纳入 H1 验证链，仅提供共享因果背景与可药靶点候选（见 §2）。
0. **W0 硬前置（可行性探针，2026-11-06 进度）**：按 `W0_OPS_MANUAL_2026-11-06.md` 执行——① ✅ **JWT 已重签并实测有效**（`GET /user` 200，有效至 2026-11-20）；② ✅ **`/gwasinfo` 形状与具体 ID 已宿主实测核实**（50,066 全量枚举、3,282 `prot-a-*` + 19,935 `eqtl-a-ENSG*` 具体 ID、`finn-b-J10_ARDS` 与 `ieu-b-4982` 完整元数据；`config/opengwas_api_contract.json` 标 `VERIFIED`，两种形状均可用）；③ ⏳ **仍待做**：用 `config/pqtl_probe.py` 从**真实下载文件**统计每蛋白 cis 工具数并生成 `layer1/iv_count_probe.tsv`；④ ⏳ 跑 `layer1/02_power_probe.R`。现代源宿主/许可/规模已核实（deCODE / UKB-PPP，见 `config/pqtl_source_registry.tsv`），**但工具数未测、不得预先写成可用**；UKB-PPP 与含 UKBB 的结局 GWAS 存在样本重叠。**Sun 2018 `prot-a` 实证 = 2,995 蛋白 / 1,927 个 pQTL / N=3,301（平均 <1 工具/蛋白）**——原方案"IV 多、效力高"的断言已被推翻。**也存在不依赖 JWT 的路径**：GWAS Catalog CC0 结局 + 直接下载的 pQTL 汇统 + 本地 `read_exposure_data()`，JWT 仅用于 eQTL 共定位与 FinnGen 敏感性。
> **2026-11-07 POST-HOC AMENDMENT（见 `PROTOCOL_AMENDMENT_2026-11-07.md`，必须随稿件披露）**：W0 探针实测 deCODE 得到 **19 个 LD-clumped 独立 cis leads / 8 个蛋白**，推翻了本节写作时所依据的 Sun 2018「平均 <1 工具/蛋白」前提。下方第 1、2 条已修订；**原条文以引用形式保留供追溯**，pre-amendment 全文存于 git tag `v0.1.0-w0`。改主方法不改变任何显著性结论（两版均 8/8 null、min p=0.116326、无 p<0.05），稿件 **Methods 与 Limitations 必须双处**声明此为 post-hoc 修订。本文件其他章节（§9 Gate B 旧描述、§10 风险表、W1–2 路线图）中「主分析 = 单 cis Wald ratio」均为 2026-11-06 版历史陈述，自 2026-11-07 起以本修订条款为准，历史文本不改写以保持可追溯。
1. **主分析（AMENDED）= 按实测独立 lead 数分层，单一真源为 `config/central_config.yaml: thresholds.mr_primary_method_contract`**：`n_iv == 1` → **单工具 Wald ratio**；`n_iv >= mr_min_iv_for_ivw (3)` → **固定效应 IVW**（独立 leads 的 Wald ratio 逆方差加权）；`2 <= n_iv < 3` → **仅探索性报告（`EXPLORATORY_ONLY`）**，不进入主分析推断与其多重校正家族。无论分层，**不因 IV<3 丢弃任何蛋白**，8 个蛋白全部报告 n_iv、β/SE、95% CI、power、多重校正结果，**无论方向**。严格单 lead Wald ratio 作为并列敏感性产物保留报告（`layer1/mr_primary_strict_wald.tsv`），两套估计均不得静默互相替换。
2. **多 IV 敏感性（AMENDED）**：`n_iv >= 3` 时 IVW 为 primary estimator 的组成部分，并同时报告 Cochran's Q / MR-Egger intercept / weighted median / MR-PRESSO / LOO；**明确报告该子集大小**（本轮 = 3 个蛋白：ENPP2 / HMOX1 / TXNDC5）。`n_iv < 3` 时**禁止**执行或声称这些检验。`mr_min_iv_for_ivw: 3` **不得下调**以迁就 `n_iv = 2` 的 PSME2。
   > **SUPERSEDED — 原 §4.2.1–2（2026-11-06 版，保留供追溯）**：
   > 1. 主分析 = 单 cis 工具 Wald ratio + 共定位：对每个经核实的蛋白 ID 提取 cis 工具 → harmonise → Wald ratio；报告 n_iv、β/SE、95% CI、power、多重校正结果，无论方向。单 SNP 蛋白不因「IV<3」被整体丢弃。
   > 2. 多 IV 子集敏感性：仅当 n_iv ≥ 3 时做 IVW / Cochran's Q / MR-Egger intercept / weighted median / MR-PRESSO / LOO；明确报告该子集大小；禁止对单 SNP 执行或声称这些检验。
3. **共定位**：仅对预先指定的 H1 锚点基因座（`eqtl-a-ENSG*`）与 ARDS GWAS 做 `coloc`，报告 PP.H0–H4 与所用先验；`PP.H4 > 0.70` 方称共享信号，且须注明该阈值来自 config 而非硬编码。
4. **敏感性与偏倚**：替换结局为 OpenGWAS `finn-b-J10_ARDS`（**165 病例 / 216,363 对照，早期 FinnGen release，已宿主核实**；若改用 R12 的 431 病例须另行从 FinnGen 官方下载，二者不可混写）；按祖先分层（该 GWAS 为多祖先，discovery 含 395 欧洲 + 321 多祖先病例）；**量化与暴露源的样本重叠**（该 GWAS 含 UK Biobank 参与者；UKB-PPP 与 `ieu-b-4982` 均为 UKBB 来源）；高危对照语义见 §3.1。
5. **多重校正（单一预注册规则）**：主分析 = 预先限定的 primary 蛋白集上 **BH-FDR**；全蛋白扫描明确标为**探索性 BH-FDR**；Bonferroni 仅作敏感性报告。**显著性不是任何 gate 的通过条件**（见 §9 Gate C）。

### 4.3 outputs（产物）
- `config/gwas_id_registry.tsv`、`config/gwas_metadata_YYYYMMDD.csv`（ID 核实审计产物）
- `layer1/mr_pqtl_ards.tsv`（每个蛋白：β/SE/p、95% CI、n_iv、方法、是否进入多 IV 子集、Q/egger/PRESSO 结果）
- `layer1/mr_power.tsv`（真实病例数 + 实际工具数下的**可检测效应量下限**）
- `layer1/coloc_eqtl_ards.tsv`（PP.H0–H4 + 先验）、`layer1/fig_mr_forest.*`、`fig_coloc.*`

---

## 5. Layer 2 方法学：转录组（公开，CPB vs OLV）

### 5.1 软件
- `GEOquery`、`limma`/`edgeR`（bulk DEG）、`clusterProfiler`（GO/KEGG/Reactome 富集）、`Seurat`/`Signac`（GSE262146 单细胞+ATAC）、`GSVA`（通路评分）。

### 5.2 CPB 臂（人类，已核实）— **以患者为分析单位**（M6 修订）
- **bulk**：GSE143780 = **5 患者 × 7 时点 = 35 样本**、GSE297377（10）。**有效 n = 患者数，不是样本数**；pre vs post-CPB 用 limma `duplicateCorrelation` + `block = patient` 或患者内配对模型，**禁止把 35 个时点当独立样本**（pseudoreplication，会严重夸大自由度）。所有表格须同时报告患者数与样本数。
- **单细胞 + ATAC**：GSE262146（少数患者 × 4 时点 = 48 样本）先按患者做 **pseudobulk 聚合**再求 cell-type-specific DEG 与染色质可及性变化；**聚类/注释与 DEG 使用独立划分**（防 double-dipping）；按患者数报告 n。
- 与 Liu preprint 的 CD163/IL10/PPARG 签名交叉验证须**独立复算**，不引用其数值。

### 5.3 OLV 臂（小鼠为主，七数据集已核实 2026-11-06 ✅；G9 修订）
- **主路线（唯一预注册主分析）**：**每个数据集内部**先做 DEG → 取效应量做跨数据集 meta（`metaMA` / z-score 整合）。**ComBat / removeBatchEffect 合并原始矩阵仅作敏感性分析**——二者是互斥范式，且批次与组别混淆时 ComBat 会抹掉生物效应。
- 七数据集：GSE9314/9368/11434/11662/**GSE18341**/**GSE85269**/86229。
- **入排标准自建**：每个 GEO 系列自行定义 control（自发呼吸/未通气/低牵张）vs VILI（损伤性高牵张）；剔除修饰臂（rhPBEF / GADD45a-KO / 高碳酸血 / Zmpste24-KO），GSE18341 的 LPS 臂按需单独处理；GSE9314/9368 同源防重复加权。
- **跨平台与跨物种注释**：#1–5（GPL1261）、#6（GPL16570）、#7（GPL6246）统一到 gene symbol；两臂比较须用 **ortholog 映射**到共同基因集（人↔鼠），禁止直接合并探针或直接用人类基因名匹配小鼠探针。
- Ccr1/Mmp9/Il36g 作机械牵张候选锚，**独立复算**其 DEG 与判别性能，不可直接引用 Cureus 数值。

### 5.4 两臂比较（核心，但受**六维混杂**约束；F1/M7 修订）
- **禁止**把"通路不重叠"直接归因于 CPB vs OLV：CPB 臂 = 人类新生儿/循环白细胞、RNA-seq/snRNA；OLV 臂 = 成年小鼠全肺、Affymetrix 3′ 阵列；两臂在**物种、组织、细胞组成、平台、年龄、时点设计**六维同时不同。任何差异都可能由这些混杂产生。
- **预注册可证伪统计量**：ortholog 映射到共同基因集 → 两臂各自富集 → 计算富集通路集的 **Jaccard 指数**（并报告超几何重叠 p）→ **10,000 次**随机抽取等大小基因集构造置换零分布 → 报告观测分位数、置换 p 与 95% CI。产物 `layer2/overlap_permutation.tsv`。
- **必做的匹配敏感性分析**（任一改变结论方向即如实报告"结论依赖分析选择"）：
  1. **组织/细胞匹配**：用公开人类全血 / 肺组织参考做细胞组成解卷积或签名投影，检验两臂信号在可比细胞类型下是否仍分化；
  2. **物种匹配**：把人类 CPB 签名映射到小鼠同源基因，在同为小鼠全肺的参考框架下比较；若无可用的小鼠 CPB/I-R 公开数据，明确写"该敏感性分析不可执行"，不得省略；
  3. **时点匹配**：仅取暴露后早期时点重算；
  4. **平台匹配**：主路线为各数据集内效应量 meta，不合并原始探针。
- **预期通路（假设生成，不是结论）**：CPB → 内皮/凝血/全身炎症（VEGF、TNF、IL-6/JAK/STAT、补体）；OLV → 机械应力/中性粒/NET（TLR、MMP、ROS、NET）。
- 输出 `layer2/endotype_signature_cpb.tsv`、`endotype_signature_olv.tsv`、`layer2/overlap_permutation.tsv`、`fig_pathway_compare.*`。

### 5.5 Go/No-Go 决策表（S3）与聚类可证伪标准（M7）

| 决策点 | 触发时点 | 达标条件 | **不达标时的降级路径** |
|---|---|---|---|
| **G0 人类 OLV 数据** | Layer 2 动工前 | 找到可下载的人类 OLV / 胸科肺损伤配对转录组（同组织、带对照） | **已判 No-Go（2026-11-06，见 §3.3b）**：H1 降为假设生成级；只做相对效应方向比较 + 四项匹配敏感性分析；OLV 臂保留小鼠数据并显式声明跨物种局限 |
| **G1 Layer 1 可行性** | W0 探针 | 经 `/gwasinfo` 核实的具体 pQTL ID 数 + 实际可用工具数足以算出有意义的可检测效应量下限 | 不硬推 MR：Layer 1 降为"靶点筛选 / 描述性"，如实报告 power 不足；**不得预设阳性结果** |
| **G2 MIMIC 授权** | 预计 ~2026-11-20 | DUA 签署 + BigQuery 可用 + 两亚群 P/F 覆盖人数足以聚类 | 降级为公开 CPB/OLV 组学机制对比 + 文献 marker 方向性检验；不声称临床 endotype 验证 |
| **G3 聚类稳定性** | Layer 3 | 满足下列全部预设阈值 | 降为探索性描述，不使用"复现 endotype"措辞 |

**H4 预设判定标准**（阈值写入 `config/central_config.yaml`，gate 动态读取；均为**预注册设计阈值，非实测数字**）：
- k=2–4 中 PAC 最小者，且 `mean silhouette >= cluster_min_silhouette`；
- `cluster_bootstrap_n` 次 bootstrap 的簇分配一致性（ARI）`>= cluster_min_ari`；
- 与已知 ARDS 高炎/低炎亚表型的对齐度（ARI + 调整后 p）须报告；
- 组间临床结局（P/F 分级、住院死亡、ICU LOS）差异检验 + 多重校正，报告效应量与 95% CI；
- **ConsensusClusterPlus 在给定 k 时必然产出 k 个簇**，"得到 ≥2 个簇"本身不构成任何证据。

---

## 6. Layer 3 方法学：MIMIC-IV 临床对比（**待授权后执行**）

> 合规前提：MIMIC 数据**零留存**——只在受控环境（BigQuery / 本地 PostgreSQL）用 SQL/脚本分析；**绝不**喂入任何云端 LLM（含 WorkBuddy/CodeBuddy）；论文不发个体级数据；衍生集命名加 "Ext"（如 `MIMIC-IV-Ext-PeriopALI`）。

### 6.1 访问方式
- **首选 BigQuery**（写 SQL 最省事）；备选本地 PostgreSQL（按 PhysioNet 官方脚本建库）。
- 签署 MIMIC-IV DUA 后开通；仅 MIMIC-IV（Note/ED 须另签）。

### 6.2 目标人群定义（MIMIC-IV v3.1；**待授权后 dry-run 校准**，M3/M4 修订）
- **schema 硬修正（BigQuery 校准 2026-11-06）**：MIMIC-IV 用 `stay_id`（`icustay_id` 是 MIMIC-III 字段）；BigQuery 共享项目为 **`physionet-data`**（含连字符），故表引用必须**反引号全限定**（`` `physionet-data.mimiciv_icu.icustays` `` / `` `physionet-data.mimiciv_hosp.procedures_icd` `` 等），派生表写入**自己的 billing project** 的 `Ext` 数据集；裸 `mimiciv_hosp.procedures_icd` 形式 dry-run 会失败。**ICD 码不带小数点**，故 `LIKE '36.1%'`、`'32.4%'` 匹配不到任何行；ICD-9 与 ICD-10-PCS 共用 `icd_code`，必须按 `icd_version` 分支。模板与渲染/dry-run 校准链路见 `layer3/01_mimic_extract.sql`、`layer3/render_sql.py`、`layer3/bq_dry_run.py` 及 `W0_OPS_MANUAL_2026-11-06.md` §4。
- **CPB / 心脏手术亚群**：ICD-9 CABG `3610–3619`、瓣膜 `35x`、体外循环辅助 `3961`；ICD-10-PCS 以 `0210/02Q/02R/5A1` 为**候选前缀**。所有代码清单都是候选，授权后须用 `d_icd_procedures.long_title` 逐条核对、把最终清单与人数写成产物。
- **胸科肺切除亚群（原"OLV 亚群"，已更名）**：肺切除 ≠ 单肺通气。**OLV 是麻醉技术、无 ICD 操作码，MIMIC-IV 无法验证**；本亚群仅为**手术类型替代**，存在暴露错分，全文不得称 "OLV-endotype 队列"。ICD-9 `32x`、ICD-10-PCS `0BT*` 同为候选前缀，须字典校准。
- **互斥性不再先验假设**：用 `INTERSECT DISTINCT` 实测两亚群 `hadm_id` 重叠并报告；重叠者按预先规则（心脏手术优先）归入单一亚群。
- **CPB 时长不可用作特征**：MIMIC-IV 无该常规字段（属 MPOG 麻醉概念）；`procedureevents` 非必填，**"缺失 = 未做"不成立**（非随机缺失）。改用"是否记录到体外循环相关结构化事件"的**缺失指示** + 可获得的替代（输血量、乳酸、通气参数）。
- 排除：年龄 <18（`anchor_age`）、基线 ARDS、孕期；所有排除条件须在 dry-run 后报告剔除人数。

### 6.3 结局定义：**基于 P/F 的低氧血症表型**（非 Berlin ARDS；M5 修订）
- **不能声称 Berlin ARDS**：Berlin 需 P/F + PEEP≥5 + **胸片双侧浸润** + 排除心源性水肿；影像证据在 note/radiology 自由文本，而 §10.2 禁止使用临床自由文本（Note 模块还须另签 DUA）。故本层只报告"基于 P/F 的低氧血症表型"，ICD 仅作敏感性分析。
- **itemid 不得凭记忆填写**：授权后先用 `mimiciv_hosp.d_labitems` / `mimiciv_icu.d_items` 按 label 解析 PO2、FiO2、PEEP、潮气量的真实 itemid，写入 `config/mimic_itemid_map.tsv` 并提交为产物；任何字典中不存在的概念一律报缺失，不臆造编号。
- **预注册配对规则**：每条动脉 PO2 优先取同一血气记录的 FiO2；否则取 ±60 分钟内最近一次 FiO2；FiO2 以 0–1 存储者换算为百分数；异常值域（PO2 20–700 mmHg、FiO2 >20%）预设；PEEP≥5 单独作 flag。
- **分级**：P/F ≤300 / ≤200 / ≤100 分别为轻/中/重低氧血症（**仅为氧合分级，不是 ARDS 诊断**）。
- **缺失与覆盖率**：报告每个亚群有可用 P/F 的住院数、配对成功率、PEEP flag 可用率；缺失**不填补**。
- **Go/No-Go**：任一层可用样本不足以支撑聚类时，按 §5.5 决策表降级为描述性对比，不得硬做聚类。
- **排除**：基线即 ARDS、年龄 <18、孕期；ICD-9 `51882` / ICD-10 `J80` 仅作敏感性二分类结局（敏感性低）。

### 6.4 endotype 聚类、方向性一致性检验与 ML（**F6 修订：删除外部验证 claim**）
1. **特征矩阵**：围术期结构化变量（乳酸、输血量、通气参数、炎症标志物 lab、合并症 Elixhauser）+ **体外循环记录的缺失指示**。**不含 CPB 时长**（MIMIC-IV 无常规字段；`procedureevents` 非必填，缺失 ≠ 未做，属非随机缺失）。
2. **无监督聚类**：`ConsensusClusterPlus`（k=2–4）或 `NMF`；**稳定性判定按 §5.5 的预设阈值**（PAC、silhouette、bootstrap ARI、与已知 ARDS 亚表型对齐度、组间临床结局差异）。给定 k 时必然产出 k 个簇，**"得到 ≥2 簇"本身不是证据**。
3. **CAPS 报告风险因子的方向性一致性检验（不是外部验证）**：
   - **不可做外部验证的硬事实**：CAPS 原始蛋白矩阵**无公开沉积**（仅 marker 列表公开）；MIMIC-IV **无 TXNDC5 / CTSL / NPC2 蛋白测量**；marker 列表 ≠ 模型系数 → 既无法外部复现 CAPS 模型，也无法复现其报告的 AUC 数值。该数值无产物溯源，**已从本方案完全删除**。
   - **可执行分析 (a) 方向性一致性检验**：取 CAPS 报告中在本队列可获得的风险因子（大量输血、体外循环相关暴露、炎症 lab 等），检验其与 P/F 低氧血症表型的关联**方向**是否与 CAPS 报告一致；报告效应量 / 95% CI / 多重校正，无论方向与显著性一律写入 `layer3/caps_direction_check.tsv`。
   - **可选分析 (b) 围术期临床类比模型**：用本队列结构化变量**独立拟合新模型**，独立报告 AUC 与 95% CI；**不得与 CAPS 的 AUC 做"复现 / 外部验证"式比较**。
   - 三蛋白签名 TXNDC5/CTSL/NPC2 **仅作文献 anchor**，在 MIMIC 中不可测量、不能映射为等价特征。
4. **ML 风险模型**：`glmnet`（`alpha` 调参）构建院内低氧血症表型风险评分，10-fold CV，报告 AUC（含 95% CI）；明确为**本队列内部模型**，非任何外部验证。

### 6.5 Layer 3 outputs
- `layer3/01_mimic_extract.sql`（v3.1 可执行草案，含 dry-run 校准点）、`layer3/cohort_summary.tsv`（亚群人数、P/F 可用率、剔除人数、低氧血症表型发生率）
- `layer3/endotype_clusters.tsv`（含 §5.5 稳定性指标）、`fig_cluster.*`
- `layer3/caps_direction_check.tsv`（方向性一致性检验；**非外部验证**）
- 合规红线：以上产物均为聚合结果，不含个体级记录；衍生集命名加 "Ext"。

---

## 7. 统计检验计划（逐层）

| 层 | 主要检验 | 校正 | 显著性阈值 |
|---|---|---|---|
| L1 MR | IVW / MR-Egger / weighted median | Bonferroni（按蛋白数）或 FDR | p < 0.05（主）；共定位 PP.H4 > 0.7 |
| L1 coloc | `coloc` PP.H4 | — | > 0.7 |
| L2 bulk DEG | `limma` 经验贝叶斯 + **患者 blocking / duplicateCorrelation**（有效 n = 患者数） | FDR（BH） | adj.p < 0.05，\|log2FC\| > 0.5 |
| L2 单细胞 | **按患者 pseudobulk** + Wilcoxon / MAST；与聚类用独立划分 | BH | adj.p < 0.05 |
| L2 富集 | hypergeometric（clusterProfiler） | BH | adj.p < 0.05 |
| L2 两臂重叠 | **Jaccard + 10,000 次置换零分布** | BH | 置换 p < 0.05 且观测分位数 < 5%（阈值见 config） |
| L2 匹配敏感性 | 组织/细胞、物种、时点、平台四项 | BH | 任一改变方向即报告"结论依赖分析选择" |
| L3 聚类 | ConsensusClusterPlus / NMF；PAC / silhouette / bootstrap ARI / 组间结局差异 | BH | 全部满足 config 预设阈值，否则降级为探索性 |
| L3 ML | 10-fold CV AUC | — | 报告 95% CI |

---

## 8. 样本量与效力考量（**2026-11-06 重算**，F2/F3/G2；W0 硬前置）

- **结局真实规模**：`GCST90700332` discovery = **716 病例 / 4,399 高危对照**（replication 430 / 1,398），不是旧稿的 ~395；敏感性结局 **OpenGWAS `finn-b-J10_ARDS` = 165 病例 / 216,363 对照**（早期 FinnGen release，2026-11-06 宿主实测）。**FinnGen R12 = 431 病例 / 493,301 对照，但不在 OpenGWAS 全库、本项目未下载，不可用作敏感性结局**。对照是"未发生 ARDS 的危重症高危患者"，效应解释须用**易感性语义**，且该 GWAS 为多祖先、含 UK Biobank 参与者（UKB-PPP 与 `ieu-b-4982` 两个 UKBB 来源暴露均须量化重叠）。
- **暴露侧实测限制**：Sun 2018 `prot-a` = **2,995 蛋白 / 1,927 个 pQTL**（平均 <1 工具/蛋白）→ 原方案"IV 多、效力高 → 阳性主干保证"**已被推翻**。绝大多数蛋白只能用单 cis 工具 Wald ratio，Cochran's Q / MR-Egger / MR-PRESSO 对它们**不可执行**。
- **主分析方法学后果**：主分析 = 单 cis Wald ratio + 共定位；多 IV 敏感性仅对 `n_iv >= 3` 子集执行并报告子集大小（§4.2）。**不得承诺任何阳性结果**。
- **power 计算（W0 硬前置，`layer1/02_power_probe.R`）**：以真实病例数 + **实测**可用工具数/eaf/β/SE 计算每个蛋白的 R²、F 统计量、`se_wald` 与 **80% power 下的可检测效应量下限（OR）**，产物 `layer1/mr_power.tsv`。公式为一阶近似，**写入稿件前须与 mRnd / TwoSampleMR power 工具交叉核对**；F<10 标记为弱工具。没有 `layer1/iv_count_probe.tsv`（真实工具清单）时脚本**直接 stop**，禁止假设工具数。
- **Layer 2**：GSE143780 有效 n = **5 患者**（35 样本为 7 时点）、GSE262146 有效 n = 少数患者（48 样本）、GSE297377 = 10 → 纵向/单细胞设计只适合**签名级/假设生成**分析，须按 §5.2 处理伪重复；小鼠 VILI 臂每数据集对照 3–5 / VILI 3–10，适合效应量 meta 而非大样本 DEG。
- **Layer 3**：MIMIC-IV v3.1 体量（94,458 ICU stays）不等于可用病例数；**必须先实测两亚群有可用 P/F 的住院数**，再据此做聚类 power 评估；不足则按 §5.5 的 G2 降级为描述性对比。
- **多重校正（单一预注册规则）**：primary 蛋白集 **BH-FDR**；全蛋白扫描标为探索性 BH-FDR；Bonferroni 仅作敏感性（§4.2 / config）。
- **中立性**：所有结果（阳性、零、阴性）无论方向与显著性**一律写入产物**并报告效应量 / 95% CI / power；**Gate C 是完整性门，不是阳性门**（§9）。
- **W0 可执行 SOP**：`W0_OPS_MANUAL_2026-11-06.md` 给出 JWT 更新、`/gwasinfo` 形状与 ID 核实、现代 pQTL 宿主/许可/工具数探针（含 Go/No-Go 判据）、以及授权后 BigQuery dry-run 校准的逐条命令与产物。**2026-11-06 已完成 JWT / 形状 / ID 三项**（产物见 §3.1，含 FinnGen release 错配的查明）；⏳ 仍待 pQTL 工具数实测与 power 探针。本节的数字**不得**在 `layer1/iv_count_probe.tsv` 与 `layer1/mr_power.tsv` 实际生成前写入任何稿件。

---

## 9. 证据级别闸门（Gate A–E）执行细则

| Gate | 触发点 | 检查内容 | 执行脚本 | 断言类型 |
|---|---|---|---|---|
| **A 数据可得性** | 每个 accession 使用前 | 受控状态词表（`verified-public` / `literature-anchor` / `credentialed-pending` / `credentialed-active` / `unverified`）；**MIMIC 独立硬门控**（`credentialed-active` 才解锁）；分析可用行须有核实日期 + 证据来源 | `gates/gate_a_accession_check.R` → `gates/gate_a_report.tsv` | allowed 状态集与词表**由 `config/central_config.yaml` 派生**，逐行比对 `data_manifest.tsv`；不硬编码 |
| **B 因果质量**（§4.2 已于 2026-11-07 修订） | L1 主分析后 | **逐行断言 `method × n_iv × analysis_role` 与 `thresholds.mr_primary_method_contract` 一致**（`n_iv==1` Wald；`n_iv>=3` IVW_fixed；`2<=n_iv<3` `EXPLORATORY_ONLY`）；多 IV 方法族用**正则**判定，禁止精确字符串黑名单；`n_iv>=3` 子集须报告 Q / MR-Egger / PRESSO 与子集大小；coloc 仅候选基因座、记录先验、`PP.H4>0.7` 仅报告不作门槛 | `gates/gate_b_mr_quality.R` → `gates/gate_b_report.tsv` | 读 `layer1/*.tsv`；**方法名、期望方法、min_iv、PP.H4 全部由 config 派生，禁止硬编码**；**不以显著性为门槛**；收紧后的 gate 先在旧 contract 下跑出 FAIL 留证（`gates/gate_b_precheck_fail_20261107.txt`） |
| **C 分析完整性（中立）** | 每次分析结束后 | **分析已完整执行 + 产物齐全 + 所有结果（阳性/零/阴性）均写入 + 效应量/95% CI/power/多重校正齐备 + 数字可追溯** | `gates/gate_c_analysis_completeness.R` → `gates/gate_c_report.tsv` | 期望产物清单来自 `config/artifact_inventory.tsv`；**绝不把"含显著结果/阳性主干非空"作为通过条件**（F5） |
| **D 去重/新颖** | 投稿前 | iThenticate + 与 PMC11167213 / ChiCTR 315873·2600133336·2500115627 / CAPS / Cureus 2026 的差异化；每篇含 surgery-specific primary data；已否决表述不得出现 | `gates/gate_d_novelty_check.md`（人工清单） | 手动判定 + iThenticate 报告，无脚本自动通过 |
| **E 复现/审计** | 每次产物生成后 | **独立重算每个产物的 SHA-256 并与 MANIFEST 比对**；检查 MANIFEST 是否被 git 跟踪；**并逐文件核验 MANIFEST 所列产物本身均被 git 跟踪（2026-11-08 收紧，§7.9）**，凡列出未跟踪文件即 FAIL；被 `.gitignore` 排除的本地产物不得进入 MANIFEST；每数字可追溯；仓库实名 URL + 版本 tag（**仓库创建后才可写**） | `gates/gate_e_repro.R` + `scripts/make_manifest.sh` → `gates/gate_e_report.tsv` | 期望 hash 来自 MANIFEST，观测值独立重算；git 跟踪状态逐文件由 `git ls-files` 派生，禁止把单一布尔广播到全部行；CI 用同一脚本比对 committed 副本 |

> **Gate C 中立性声明（F5，2026-11-06 修订）**：原 Gate C 把"阳性主干产物非空且含显著结果"写成通过条件，是典型的 outcome-driven gate，与 §0.16 预注册中立性及 §8"禁止依赖显著性下结论"直接冲突，会鼓励 p-hacking / HARKing / 选择性报告。现改为**分析完整性门**。用户既有纪律"连续 all-negative 不得以 null 了结"要求的是**在 W0 主动设计并核实有 adequate power 的独立分析**（§5.5 G1 / §8 power 探针），属**设计层**要求，**不等于预设结论**；两者不冲突。
>
> **审核纪律（沿用 2026-09-27 教训）**：任何"可否投稿"判定前，必须 (a) 逐行读关键分析脚本核对实现与描述一致（尤其 fit/predict 的特征矩阵、重采样索引、标签来源）；(b) 核对稿件声明与仓库/git tag/Zenodo 实际状态相符；(c) 独立重算至少一处关键统计量。**gate 全绿 ≠ 审核完成**——gate 只验证自洽，不验证正确性。

---

## 10. 合规与伦理

1. **MIMIC 零留存**：分析只走 SQL/本地脚本；**绝不**将 MIMIC 数据或派生集喂入云端 LLM API（零留存政策）；本地模型可。
2. **禁个体级数据**：论文不发个体患者影像或临床自由文本；只用结构化表（diagnoses/procedures/labs/chartevents）。
3. **不团队内共享**：每人须各自 credentialed；不向他人转发 CSV/ZIP。
4. **衍生集命名**：须加 "Ext"（如 `MIMIC-IV-Ext-PeriopALI`）。
5. **公共数据声明**：本项目的因果遗传与转录组层全部基于公开 GWAS/GEO，数据可用性可被第三方重算（实名仓库 URL + 版本 tag + MANIFEST）。
6. **无本单位 IRB**：本项目仅使用公开 summary GWAS 与去标识化公共数据（MIMIC 亦为去标识化受控库），须在论文透明披露数据来源与合规状态。

---

## 11. 时间线（甘特式，自 2026-11-06 起算）

| 周次 | Layer 1（因果） | Layer 2（转录） | Layer 3（MIMIC） | 配套 |
|---|---|---|---|---|
| W0（现在） | ✅ **JWT 重签 + `/gwasinfo` 形状与 ID 全量核实已完成**（50,066 目录、5/5 逐 ID 返回、FinnGen release 错配查明）；⏳ 仅余 ③ `config/pqtl_probe.py` 实测每蛋白工具数 ④ `layer1/02_power_probe.R` 出可检测效应量下限。SOP 见 `W0_OPS_MANUAL_2026-11-06.md` | ✅ 七数据集 + Cureus + Bristol + 人类 OLV Go/No-Go 检索（2026-11-06 完成） | 申请审核中（~11-20 出）；SQL 模板 + 渲染 + 静态校准已完成，真实 dry-run 待授权 | 仓库骨架 + Gate A（已完成，结果复用） |
| W1–2 | 主分析（单 cis Wald ratio）+ coloc + 敏感性 | CPB 臂患者级 DEG/富集 + GSE262146 pseudobulk | **授权后**签 DUA + BigQuery 开通 | Gate B（因果质量） |
| W3–4 | 结果整合 + power 报告 | OLV 臂效应量 meta + 两臂 Jaccard/置换检验 + 四项匹配敏感性 | SQL dry-run 校准 + P/F 覆盖率实测 | Gate C（完整性） |
| W5–6 | — | 签名交叉验证（独立复算） | 聚类稳定性 + 方向性一致性检验 + ML | Gate E（独立重算 SHA-256） |
| W7+ | 多层证据整合 + 撰写 | 多层证据整合 + 撰写 | 多层证据整合 + 撰写 | Gate D（iThenticate 清单） |

> Layer 1/2 不受 MIMIC 审核等待影响，**但须先完成 W0 的 ID 核实与 power 探针**；Layer 3 解锁后以 2–3 周补齐，且全程受 §5.5 Go/No-Go 决策表约束，失败即按降级路径执行，不硬推。

---

## 12. 产物清单与审计追踪

### 12.1 仓库骨架（Task 5 交付，标准配置）
- `README.md`（英文，文件地图 + 复现命令 + caveats + 软件版本）
- `CITATION.cff`、`LICENSE`（MIT）、`.github/workflows/release.yml`
- `GITHUB_DEPOSIT_SOP.md`（中文）、`author_verification_statement.md`
- 分阶段脚本目录：`layer1/`、`layer2/`、`layer3/`、`gates/`、`config/`
- `MANIFEST`（产物校验和，须被 git 跟踪）
- `data_manifest.tsv`（accession → 宿主 → 样本量 → 状态，Gate A 读取源）

### 12.2 审计原则
- 每数字可追溯到产物文件（审计追踪表习惯）。
- 版本 tag（如 `v0.1.0-analysis`）须包含全部 `_R*` 产物；MANIFEST 须被 git 跟踪方可声称可复现。
- Zenodo 归档在投稿前完成，DOI 写入 Data Availability。

---

## 13. 局限与缓解（对应 ROADMAP R1–R4）

| 风险 | 影响 | 缓解（已在方案中落实） |
|---|---|---|
| R1 MIMIC 未授权 | 临床对比层缺失 | Layer 1/2 独立成立；SQL/定义已就绪，授权即启 |
| R2 ARDS GWAS 效力有限 | MR 主分析可能弱/阴性 | **不预设阳性**：W0 用真实 716 病例与实际可用工具数计算可检测效应量下限；主分析单 cis Wald ratio + 共定位；无论方向均报告效应量/95% CI/power（Gate C 为完整性门，非阳性门） |
| R3 与竞品赛道近 | 被疑重复 | Gate D + §1.4 边界：对比两术式 + 公共数据 + 因果背景 + 候选 endotype，不重做预测模型 |
| R4 无人类 OLV 组学 + 两臂六维混杂 | H1 原"验证"claim 无支撑（**Go/No-Go = No-Go**） | H1 降为假设生成级；预注册 Jaccard + 10,000 次置换检验；四项匹配敏感性分析（组织/细胞、物种、时点、平台）；全文禁用"证实/验证/闭环互证"；见 §3.3b / §5.5 |

---

## 14. 一句话总结

本方案把"对比 endotype"设想落地为**分层证据拼图（非闭环互证）**：Layer 1 提供共享因果背景与靶点候选（对两术式**零鉴别力**、不进入 H1 验证链）；Layer 2 在显式披露六维混杂的前提下做**假设生成级**的两臂比较（预注册 Jaccard + 置换检验 + 四项匹配敏感性）；Layer 3 在 MIMIC 授权后提供临床层面的 P/F 低氧血症表型、聚类稳定性与 CAPS 报告风险因子的方向性一致性检验（**无蛋白数据，不声称外部验证**）。全程 Gate A–E 保障数据可得性、因果质量、**分析完整性**、新颖性与可复现性，**显著性不作为任何 gate 的通过条件**；任一关键假设失败即按 §5.5 Go/No-Go 决策表降级，不硬推。
