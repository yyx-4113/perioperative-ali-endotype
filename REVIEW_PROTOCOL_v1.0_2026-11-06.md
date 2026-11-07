# PROTOCOL v1.0 彻底复核报告

> 复核日期：**2026-11-06** · 复核对象：`PROTOCOL.md` v1.0-draft 及其全部下游文件（ROADMAP / README / CITATION.cff / config / data_manifest / 4 个 layer 脚本 / 2 个 gate / release.yml / MANIFEST / SOP / author statement / credentialing dossier）
> 复核性质：**内容与方法学审核**，非格式/gate 检查
> 纪律依据：审核三步 (a) 逐行读脚本核对实现与描述一致；(b) 核对声明与仓库/git tag/Zenodo 实际状态相符；(c) 独立联网重核关键数据源。**gate 全绿 ≠ 审核完成**。
> **重要**：本次**未修改任何现有文件的方法学正文**。所有修订建议待用户确认后执行。

> **状态更新（2026-11-06 11:20，后补）**：本文件是**上午的复核快照**，其中"待核实 / 未闭环"按当时证据给出。随后用户确认修订（见 `REVIEW_FIXES_2026-11-06.md`），并于 11:04 提供重签 JWT 完成宿主实测：**M1/M2（OpenGWAS ID 与 JWT）、G6（`ieu-b-4982` trait / Olink）、G7（FinnGen 版本）已闭环或修正**。当前状态一律以 `W0_OPS_MANUAL_2026-11-06.md` §0a、`config/gwas_id_registry.tsv`、`config/opengwas_api_contract.json` 为准。特别注意：报告 §确认正确部分里"FinnGen ARDS 431 病例（R12）"的数字本身正确，但 **OpenGWAS 可调用的 `finn-b-J10_ARDS` 是早期 release 的 165 病例**，R12 不在 OpenGWAS 全库，两者不可混写。

---

## 0. 结论先行

**当前方案不建议直接开工，更不建议据此锁定"三层闭环、阳性主干、外部验证"等 claim。** 发现 **6 项致命（F）**、**11 项重大（M）**、**9 项一般/建议（G/S）**。

最核心的三条：

1. **Layer 2 的两臂根本不可比**（人类新生儿血细胞 vs 成年小鼠全肺组织），"通路互不重叠"完全可能由物种/组织/平台差异产生 → 主要假设 H1/H3 的核心证据目前无效。
2. **Gate C 的"阳性主干"建立在错误前提上**：`prot-a`/`eqtl-a` 是 ID 前缀而非可抽取数据集；Sun 2018 平均每个蛋白 <1 个 pQTL，与"IV≥3 才用 IVW"自相矛盾；且 ARDS GWAS 病例数被写成 ~395（真实 716）。
3. **Layer 3 的 CAPS "外部验证"在科学上不成立**：MIMIC 无 TXNDC5/CTSL/NPC2 蛋白测量，用临床变量代理后重新拟合的模型不是外部验证，也不能"复现 AUC 0.820"。

另有一类系统性问题：**方案/仓库多处声明与实际状态不符**（README 复现命令引用两个不存在的 gate 脚本、CITATION 指向尚未创建的 GitHub 仓库、author statement 称 DUA 已签署、Gate E 从不校验 hash 却声称可复现）——正是 2026-09-27 教训的模式。

---

## 1. 复核覆盖范围与方法

| 纪律步骤 | 实际执行 | 状态 |
|---|---|---|
| (a) 逐行读脚本 | 完整读 `layer1/01_mr_pqtl_ards.R`、`layer2/01_cpb_deg.R`、`layer3/01_mimic_extract.sql`、`layer3/02_endotype_cluster.R`、`gates/gate_a_accession_check.R`、`gates/gate_e_repro.R` | ✅ |
| (b) 声明 ↔ 仓库状态 | 比对 PROTOCOL §9/§12、README、CITATION.cff、SOP、author statement、release.yml、MANIFEST 与磁盘实际文件 | ✅ |
| (c) 独立联网重核 | GWAS Catalog 官方 study 页、OpenGWAS 数据集页、MIMIC-IV 官方 schema 文档与 Sci Data 2023 原文、pQTL 文献表格、FinnGen 文献、Berlin 定义可行性 | ✅ |
| 证据级别 / claim type | 审视 H1–H4 是否可证伪、Gate A–E 是否真能防错、阳性主干是否有 power 依据 | ✅ |

---

## 2. 致命项（F）—— 推翻主要结论或使方案无法执行

### F1 · Layer 2 两臂跨物种/跨组织/跨平台，H1/H3 的核心证据无效
- **证据**：PROTOCOL §3.2（CPB 臂 = 人类新生儿/小儿，循环白细胞、PBMC snRNA+snATAC、中性粒，RNA-seq）；§3.3（OLV 臂 = 成年小鼠全肺组织，Affymetrix 3′ 阵列 GPL1261/6246/16570）；§5.4 "对两臂 DEG 集分别富集，检验通路是否互不重叠"。
- **影响**：两臂在**物种、组织、细胞组成、平台、年龄、时点设计**六个维度同时不同。任何"通路不重叠"都可能由这些混杂产生，无法归因于 CPB vs OLV 的病理轴。这是整个"对比 endotype"框架最根本的设计缺陷。
- **改进**：(i) 优先检索**人类 OLV/胸科**公开转录组（BAL/肺组织），把它设为 Layer 2 动工前的 Go/No-Go 决策点（见 S1）；(ii) 若无法获得，改用"同一参考框架下的相对效应方向"比较，并做物种/组织匹配的敏感性分析；(iii) 明确写入局限并**把 H1 从"验证"降级为"假设生成"**（见 S2）。

### F2 · Gate C "阳性主干"基于错误前提，pQTL 工具变量严重不足
- **证据**：PROTOCOL §8 "pQTL（3,282 蛋白，**IV 多、效力高**）+ MIMIC + 转录组为可产阳性的主干"；§4.2 "IV 数 ≥3 方可用 IVW；Cochran's Q / MR-Egger / MR-PRESSO 必做"；README Caveats 同款表述。
  - 联网实证：Sun 2018 prot-a 在文献表格中为 **2,995 蛋白 / 1,927 个 pQTL / N=3,301**（平均 <1 个工具/蛋白）。
  - OpenGWAS 元数据表显示 `prot-a-*` 是**每蛋白一个 ID**，不存在单一 `prot-a` 数据集。
- **影响**：绝大多数蛋白只有 1 个 cis-pQTL → 与"IV≥3"冲突而被排除；单 SNP 无法做异质性/多效性检验，§4.2 要求的三项敏感性分析对多数蛋白不可执行。结局仅 716 病例时功效亦低。**"阳性主干保证"是空头支票**。
- **改进**：(i) 改用工具更丰富的现代 pQTL 汇总（deCODE/Ferkingstad 2021、UKB-PPP、Pietzner 2021）；或 (ii) 明确主分析为"单 cis 工具 Wald ratio + 共定位"框架，诚实声明无法做多 IV 敏感性；(iii) **动工前做正式 power 计算**（mRnd 等），把"能否产阳性"改为"预期可检测效应量下限"的量化陈述（G2）。

### F3 · ARDS GWAS 病例数写错，且"高危对照"设计未披露
- **证据**：PROTOCOL §3.1/§8、README Caveats、data_manifest 均写"~395 病例"。
  - GWAS Catalog 官方 study 页 `GCST90700332`：discovery = **395 欧洲病例 + 1,150 欧洲对照 + 321 多祖先病例 + 3,249 多祖先对照 = 716 病例 / 4,399 对照**；replication 另 385+45 病例；PMID **41033104**；EBioMedicine 2025-09-30；**Full Summary Statistics 有 FTP 下载，CC0**。文献（生物通报道原论文）交叉确认"716 例病例和 4399 例高危对照"。
- **影响**：把欧洲亚组病例当成总病例，低估近一倍；据此作出的"效力有限、MR 大概率阴性"判断未建立在真实数据上。对照是**未发生 ARDS 的危重症高危患者**而非一般人群，影响 MR 效应解释（易感性语义）；多祖先需分层/校正。按"每数字可追溯"纪律属硬错误。
- **改进**：全文更正为 716/4,399（+ replication 430/1,398），补 PMID；明确高危对照定义与祖先构成；说明 full stats 的获取方式与**列映射**（若用本地文件，必须显式指定列名，不可假设 TwoSampleMR 默认）；量化与 pQTL 的样本重叠（该 GWAS 含 UK Biobank 队列）。

### F4 · Layer 1 结局不区分术式，无法支撑"两种 endotype 可分"的因果推断
- **证据**：PROTOCOL §2 自承 "pQTL/eQTL → ARDS GWAS……**同一套，CPB 与 OLV 两臂共用（唯一方法层重叠）**"；§3.1 结局为 generic ARDS。
- **影响**：蛋白→generic ARDS 的因果效应在两臂中完全相同，对 H1 **零鉴别力**。三层里真正做"对比"的只有 Layer 2（有 F1 致命混杂）与 Layer 3（未解锁），"三层闭环"的逻辑链是虚的。
- **改进**：把 Layer 1 明确定位为"共享的因果背景 / 药物靶点筛选层"，**不纳入 H1 验证链**；若存在术式特异 GWAS（post-cardiac-surgery ARDS）则替代，否则诚实说明无因果层鉴别力。

### F5 · Gate C 把"必须有显著阳性结果"写成通过条件，与预注册中立性冲突
- **证据**：PROTOCOL §9 Gate C "断言阳性主干产物非空且**含显著结果**"；§0.16 "本方案为**预注册式 protocol**……避免分析途中临时变更假设导致选择性报告"；§8 又写 "generic ARDS MR 大概率弱/阴性，**禁止依赖其显著性下结论**" —— 自相矛盾。
- **影响**：这是 outcome-driven gate，会鼓励 p-hacking / HARKing / 选择性报告，是审稿人最容易攻击的点。
- **改进**：Gate C 改为"断言分析已完整执行 + 产物齐全 + 无论方向报告效应量/95% CI/power/多重校正 + 数字可追溯"，**绝不把显著性作为通过条件**。注：用户既有纪律"连续 all-negative 不得以 null 了结"要求的是**主动设计可产阳性的独立分析**，不是预设结论，两者不冲突。

### F6 · Layer 3 的 CAPS "外部验证"在科学上不成立
- **证据**：PROTOCOL §6.4 "将 CAPS 三蛋白签名 TXNDC5/CTSL/NPC2 映射为围术期可测代理（CPB 时长、大量输血、炎症 lab）……**AUC 复现 CAPS 外部验证性能（原 AUC 0.820）**"；`layer3/02_endotype_cluster.R` 第 8–10 行注释同款。
  - 已核实（2026-11-06）：CAPS 原始蛋白矩阵**无公开沉积**，仅 marker 列表；MIMIC-IV 无这三个蛋白的测量。
- **影响**：用不同特征重新拟合的模型**不是 CAPS 的外部验证**；marker 列表 ≠ 模型系数，无法外部复现；"复现 AUC 0.820"属概念偷换，且该数字本身无产物溯源（G8）。H4 的"其一与 CAPS 蛋白签名对齐"同样无法检验。
- **改进**：删除"外部验证""AUC 复现"字样；改为 (i) "基于 CAPS 报告风险因子构建的**围术期临床类比模型**"（新模型，独立报告 AUC）；或 (ii) "**方向性一致性检验**"（检验 CAPS 风险因子在本队列与结局的关联方向），并诚实声明无蛋白数据可用。

---

## 3. 重大项（M）—— 导致执行失败或结论被质疑

| # | 问题 | 证据 | 影响 | 改进 |
|---|---|---|---|---|
| **M1** | `prot-a` / `eqtl-a` 不是可调用的 OpenGWAS ID | config `pqtl: "prot-a"`、`eqtl: "eqtl-a"`；脚本 `TODO(2): extract_exposures('prot-a')`；PROTOCOL §4.2 "以 prot-a 为暴露（3,282 蛋白）"。OpenGWAS 元数据表显示实际形态为 `prot-a-*` / `eqtl-a-ENSG...`（Vosa 2018 每基因一 ID） | 脚本必然失败；且 coloc 需对**单基因座** eQTL，不能对"全血 cis/trans 全集"做 | 枚举具体 ID 写入 config；为 coloc 指定候选基因集（H1 锚点）及对应 `eqtl-a-ENSG*`；所有 ID 经 v4 `POST /gwasinfo` 核实后入 config（不凭记忆给 ID） |
| **M2** | OpenGWAS v4 需 JWT，方案完全未提；旧 GWAS Catalog REST 已下线 | 实测：`gwas.mrcieu.ac.uk/datasets/*` 返回 SPA "Loading..." shell；`ebi.ac.uk/gwas/rest/api/studies/...` 返回 "legacy REST API no longer available, v2 migration"。PROTOCOL §4.1 仅一句"经 IEU OpenGWAS API"，无认证/host/fallback | README 复现命令不可执行；无法在宿主核实 ID | config 增 `opengwas_api_root: https://api.opengwas.io/api`；脚本用 `Sys.getenv("OPENGWAS_JWT")` 门控 + `options(ieugwasr.api_root=...)`；附 Python `POST /gwasinfo` fallback 与 `mr_gwas_metadata_YYYYMMDD.csv` 审计产物；**JWT 绝不入仓库** |
| **M3** | MIMIC-IV SQL 用 MIMIC-III 表名/字段，直接跑不通 | `layer3/01_mimic_extract.sql` 第 12/14 行 `FROM icustays i`、`i.icustay_id`。MIMIC-IV 官方（Sci Data 2023 Table 2）："**icustay_id 已被 stay_id 取代**"；表须 schema 限定 `icu.icustays` / `hosp.procedures_icd`。另 ICD-9 `icd_code` **不带小数点**（社区教程用 `'3610'–'3619'`），故 `LIKE '36.1%' / '35.%' / '32.4%'` 匹配不到任何行；ICD-9 与 ICD-10 混在同一 WHERE 未按 `icd_version` 分开；`'02%'` 覆盖 02 全章过宽 | 授权后 SQL 立即报错；即使改对表名，人群也会大量漏抓/错分 | 用 `stay_id` + 全限定表名（BigQuery `mimiciv_icu.icustays` 等）；按 `icd_version` 分别列精确代码；授权后先在真实 schema dry-run 校准人数 |
| **M4** | 用"肺切除 ICD"定义 OLV 亚群是暴露错分；CPB 时长不可靠 | PROTOCOL §6.2 "OLV/胸科亚群：肺切除/VATS……天然支撑对比框架"；§6.4 特征矩阵含"CPB 时长"。OLV 是麻醉技术，非 ICD 操作码，肺切除 ≠ 单肺通气。MIMIC 官方 `procedureevents` 文档："**不是必填字段；存在表示做过，缺失不表示没做**"（非随机缺失）；CPB duration 是 MPOG 麻醉信息概念，MIMIC-IV 无常规字段 | "OLV-endotype" 实为"肺切除亚群"，暴露错分；关键聚类特征可能大面积缺失 | 改称"**胸科肺切除亚群**"并声明为手术类型替代、无法验证 OLV；CPB 时长换可获得的替代或缺失指示 |
| **M5** | Berlin ARDS 定义在方案框架下无法完整执行 | PROTOCOL §6.3 仅一句 TODO。Berlin 需 P/F + PEEP≥5 + **胸片双侧浸润** + 排除心源性水肿；而 §10.2 明确"不发临床自由文本、只用结构化表"，影像证据在 note/radiology 自由文本（Note 模块按 §6.1 还须另签 DUA）。未定义 PaO2/FiO2 时间配对窗口、FiO2 itemid 清单、起病 1 周窗口；MIMIC-IV 中 P/F 数据稀疏（2024 新全球定义研究仅 2,333 例可用），再切两亚群后可能不足；ICD J80/518.82 敏感性低 | 不能声称 Berlin ARDS；病例数可能不足以聚类 | 改称"**基于 P/F 的低氧血症表型**"；给出 itemid 清单、配对时间窗（如同小时内最近一次）、PEEP 条件、缺失处理；报告可用样本数；ICD 仅作敏感性 |
| **M6** | CPB 臂纵向重复测量 → pseudoreplication；单细胞 double-dipping 未防 | GSE143780 = **5 患者 × 7 时点 = 35 样本**；PROTOCOL §5.2 只写"limma DEG, pre vs post"；脚本 `TODO(2)` 同。GSE262146 = 少数患者 4 时点 48 样本 | 把时点/细胞当独立样本会严重夸大自由度；同一批细胞既聚类又做 DEG 属 double-dipping；有效样本量是**患者数（5 / 少数）**，不是 35/48/细胞数 | 写明以患者为分析单位：`duplicateCorrelation` + blocking 或患者内配对、单细胞 **pseudobulk** 聚合、按患者数报告 n；聚类与 DEG 使用独立划分 |
| **M7** | H3/H4 不可证伪，缺预注册判定标准 | H3"通路互不重叠"，但 §7 统计计划只有单臂 hypergeometric BH，**无任何两臂 overlap 统计检验**（无零假设/度量/置换检验）；H4"无监督聚类可复现 ≥2 个 endotype"，而 ConsensusClusterPlus 在 k=2–4 时**必然产出 k 个簇** | 主要假设恒真，不能作为验证性结论 | 预先定义 overlap 统计量与置换检验；H4 预设 silhouette/PAC 阈值、与已知 ARDS 亚表型对齐度、bootstrap 稳定性、临床结局差异；否则降级为探索性 |
| **M8** | Gate A 脚本逻辑反转 + 硬编码期望值 + 与已核实状态不同步 | `gates/gate_a_accession_check.R` 第 10 行 `allowed <- c("public","public-verified","CREDENTIALED (pending review)")`：把**未授权 MIMIC**列为允许，与 §6/§10"仅授权后启用"冲突；硬编码 allowed 违反 §9/SOP §5。且 2026-11-06 已把 data_manifest 7 个 VILI 行改为 `verified 2026-11-06`、Bristol 行改为 `verified 2026-11-06: NO public deposition`，这些**都不在 allowed 内** → Gate A 会把已核实条目误报 blocked | Gate A 既放过未授权数据、又拦截已核实数据；"gate 全绿"无意义。这正是"修上游后未做全下游一致性扫描" | 采用受控状态词表（`verified-public` / `literature-anchor` / `credentialed-pending` / `credentialed-active`），allowed 由 config 定义；Gate A 断言"每条有宿主核实日期 + 证据来源"；MIMIC 单独硬门控 |
| **M9** | Gate E 从不校验 SHA-256；MANIFEST 格式致误判；release workflow 与本地不一致 | `gate_e_repro.R` 仅 `file.exists()`，**从不重算 hash**，注释称 "is tracked" 却不检查 git 跟踪；MANIFEST 文件名为 `*ROADMAP.md`（`sha256sum` 二进制标记），`fread` 默认分隔会把 `*` 带入 file 列 → `file.exists("*ROADMAP.md")` 恒 FALSE → 全报 missing；`release.yml` 用 glob（漏 CITATION.cff/LICENSE、含尚不存在的 `*.tsv`）且只 upload artifact **不写回 tag** | "可经 MANIFEST 校验复现"是虚假声称；精确复现 2026-09-27 历史 bug 模式（tag 缺产物、MANIFEST 未跟踪） | gate_e 真正重算并比对 hash；统一 MANIFEST 为 `hash  filename` 无星号格式；workflow 与本地共用同一生成脚本；发布前跑 gate_e 并把 MANIFEST commit 进 tag |
| **M10** | 声明与仓库实际状态不符（多处） | ① README 第 51–52 行复现命令引用 `gates/gate_b_mr_quality.R`、`gate_c_positive_backbone.R` —— **两文件不存在**（PROTOCOL §9 也列了 gate_b/c/d）；② `CITATION.cff` 第 10 行 `repository-code: https://github.com/yyx-4113/perioperative-ali-endotype` —— 仓库**尚未 git init/推送**，URL 当前不存在；③ `author_verification_statement.md` 第 18 行 "MIMIC-IV data are used only under the **executed DUA**" —— DUA 未签（档案 S4 未完成），是具署名效力声明中的**事实性错误**；第 17 条 "All reported numbers are traceable to artifact files" 目前无任何分析产物 | 复现命令报错；数据可用性指向空 URL；签署声明失真 | 补建 gate_b/c 或从复现命令移除并标 planned；仓库创建后再启用 CITATION URL（未创建前标 `status: planned`）；author statement 改为将来时/条件式，DUA 签署后签字生效 |
| **M11** | `config/central_config.yaml` 与已核实事实不同步（上一轮修订的漏改） | 第 28 行 `olv_vili_mouse` 只有 5 个 GSE，**漏 GSE18341、GSE85269**；第 29 行 `olv_vili_mouse_meta: "Cureus2026_7ds"  # ACCESSION UNVERIFIED — Gate A blocks until verified` 与 2026-11-06 已核实结论冲突 | config 是 "single source of truth"，却含陈旧错误状态；Gate A 读它会再次误判 | 同步为 7 个 GSE + 已核实状态 + 文献 anchor 标记；今后任何上游核实后必须 grep 全仓一致性扫描（含 config / README / CITATION / 脚本注释）。**可直接替换文本见 §6** |

---

## 4. 一般项（G）与建议（S）

| # | 级别 | 问题与证据 | 建议 |
|---|---|---|---|
| **G1** | 一般 | §7 "Bonferroni（按蛋白数）**或** FDR" —— 预注册须指定单一方案；3,282 蛋白 Bonferroni 阈值 ≈1.5e-5，需与 Gate C 阳性预期协调 | 先定 primary 蛋白集（H1 锚点），全蛋白明确为探索性 FDR |
| **G2** | 一般 | §8 仅对 Layer 3 写"动工前用 pwr 估算"，**Layer 1/2 无 power 计算**，却声称"阳性主干保证" | 用 mRnd / TwoSampleMR power 工具，按真实 716 病例与可用 IV 数算可检测 OR 下限，写进 protocol |
| **G3** | 一般 | §2 说 Layer1/2 "Gate A 复核后立即可启动"，§11 却把 Gate A 放在 W1–2；且 GWAS ID 核实从未排进时间线 | 统一顺序，把 ID 核实列为 W0 硬前置 |
| **G4** | 一般 | §10.6 "无本单位 IRB"；credentialing S4 只写"在线签 DUA"，未提 PhysioNet 常需**机构签署官**；MIMIC 数据本身由 BIDMC IRB 豁免（Sci Data 2023 原文明确） | 补充机构签署环节预留；伦理声明写"BIDMC IRB 豁免 + 本单位无 IRB"，不写成自身获批 |
| **G5** | 一般 | credentialing 档案 S1"注册 PhysioNet 账号"未打勾但 S2.3 已提交；§7 时间线仍是"第 0 周注册"旧版，与 §13 冲突；第 6 节 "Nature Health. 2026" 与 MIMIC-IV v3.1 DOI **未联网核实** | 打勾 S1、更新 §7；引用与期刊信息按纪律联网核实，未核实标"未核实" |
| **G6** | 一般 | `ieu-b-4982` OpenGWAS 页返回 Loading shell，**trait 是否 sepsis 未核实**；§3.1 "Olink pQTL（IEU 新版）"**无具体 ID** | 两者列入 Gate A 待核清单，核实后入 config |
| **G7** | 一般 | "FinnGen `J10_ARDS`（R11/R12，431 病例）" —— 431 例对应 **R12**（493,732 人，文献确认）；R11/R12 是不同数据集不能并列一个 ID；OpenGWAS 可调用形态通常为 `finn-b-J10_ARDS` | 指定单一版本 + 核实可调用 ID |
| **G8** | 一般 | §6.4 / 脚本注释的 "原 AUC 0.820" 无产物文件、无原文页码溯源，且原始蛋白矩阵未沉积无法复现 | 标注来源页码或删除；按"每数字可追溯"补审计追踪 |
| **G9** | 一般 | §5.3 同时写 "metaMA / z-score 整合" 与 "ComBat / removeBatchEffect 校正合并矩阵"，二者是互斥范式；批次与组别混淆时 ComBat 会抹掉生物效应 | 明确主路线 = 各数据集内 DEG → 效应量 meta；ComBat 仅作敏感性 |
| **S1** | 建议 | R4 的根源是 **OLV 臂无人类数据**（Manitoba 硕士论文非公开） | 设"人类 OLV/胸科公开转录组检索"为 Layer 2 动工前 Go/No-Go 决策点；若找到可实质缓解 F1 |
| **S2** | 建议 | F1 未解前，H1"验证两种 endotype"的 claim type 与证据级别不匹配 | 降为"提出并初步刻画两种候选 endotype"，结论措辞同步 |
| **S3** | 建议 | 方案缺失败时的降级路径 | 增 **Go/No-Go 决策表**：① Layer 1 可行性探针（可用 IV 数/power）② 人类 OLV 数据检索 ③ MIMIC 授权；各自明确"不达标则降级"路径，避免关键假设失败后硬推 |

---

## 5. 复核中确认**正确**的部分（避免只挑刺）

- ✅ `GCST90700332` 真实存在、有 **Full Summary Statistics（CC0, FTP）**，作为 MR 结局可用（仅病例数需更正）。
- ✅ FinnGen ARDS **431 病例**数字经文献交叉确认正确（R12）。
- ✅ 小儿 CPB 三个 GEO（GSE143780 / GSE262146 / GSE297377）与小鼠 VILI **七数据集**（含新增 GSE18341 / GSE85269）的 accession、样本量、平台核实无误；GEO 总样本 ≠ Cureus 入组 N 的辨析正确。
- ✅ Bristol/Durham-Heesom（PMID 32223963）**无公开沉积**结论正确，已正确降级为文献 anchor。
- ✅ 单作者署名无 MD/PhD 头衔、ORCID、单位写法符合用户长期规范。
- ✅ MIMIC 零留存 / Ext 命名 / 禁个体级数据等合规红线完整。
- ✅ `data_manifest.tsv` 已覆盖全部数据源（含本轮新增 Bristol 行），14 个产物文件在磁盘上均存在。

---

## 6. 建议的修订顺序（待用户确认后执行）

1. **先修可执行性硬伤**：M11（config 同步）→ M1/M2（ID 清单 + JWT + v4 host）→ M3（SQL schema/ICD 代码）→ M8/M9/M10（gate 与声明一致性）。
2. **再修科学设计**：F1（人类 OLV 检索 + 两臂可比性）→ F2/F3（阳性主干与真实病例数/power）→ F4（Layer 1 重定位）→ F5（Gate C 中立性）→ F6（CAPS 措辞）→ M4/M5/M6/M7（人群、结局、伪重复、可证伪性）。
3. **最后补 G/S 项**并做一次全仓 grep 一致性扫描 + 重算 MANIFEST。

**M11 可直接替换文本**（`config/central_config.yaml` 第 28–29 行）：
```yaml
  olv_vili_mouse: ["GSE9314", "GSE9368", "GSE11434", "GSE11662", "GSE18341", "GSE85269", "GSE86229"]
  olv_vili_mouse_meta: "Cureus2026_7ds"   # VERIFIED 2026-11-06: Cureus 18(7):e112627, DOI 10.7759/cureus.112627; 7 GSE listed above
  bristol_lfv_multiomic: literature-anchor  # PMID 32223963: NO public deposition; not downloadable
```

---

## 7. 边界声明

- 本报告为**独立审计文档**，不改动 PROTOCOL / ROADMAP / README / CITATION.cff / config / gates / 脚本中任何方法学正文。
- 本报告**未纳入 MANIFEST**（因 MANIFEST 生成逻辑本身待修，见 M9）；待 gate_e 修复后统一纳入并重算。
- 所有联网结论均标注来源与核实日期（2026-11-06）；`ieu-b-4982` 与 "Olink pQTL（IEU 新版）" 因宿主页返回 SPA 未解析，明确标为**未核实**，未作任何推断。
