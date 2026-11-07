# PROTOCOL v1.1 修订执行报告（复核问题覆盖矩阵）

> 执行日期：**2026-11-06** · 依据：`REVIEW_PROTOCOL_v1.0_2026-11-06.md`（6 致命 / 11 重大 / 9 一般·建议）
> 用户确认的执行顺序：**先修可执行性硬伤（config → ID 清单/JWT → SQL → gate/声明一致性），再修科学设计（人类 OLV 检索 → 阳性主干/power → Layer 1 重定位 → Gate C 中立性 → CAPS 措辞）**
> 状态口径：**已解决** = 文档与代码层面完成；**受控/部分** = 需外部授权、联网核实或后续真实数据才能闭环；**未解决** = 明确列出，不掩饰。

> **状态更新（2026-11-06 11:20，后补）**：本矩阵记录的是**上午修订执行时**的状态。11:04 用户提供重签 JWT 后，M1/M2 的"请求体形状 / 具体 ID"、G6（`ieu-b-4982` trait）、G7（FinnGen 版本）已由 `POST /gwasinfo` 与 50,066 全库枚举**实测闭环**：形状两种都可用、`ieu-b-4982` = Sepsis (critical care) 1,380/429,985、`finn-b-J10_ARDS` = **165/216,363 的早期 release**（R12 的 431 病例不在 OpenGWAS）。当前状态见 `W0_OPS_MANUAL_2026-11-06.md` §0a 与 `config/gwas_id_registry.tsv`；**本文件 §6 的"仍待核实"清单中第 3 项已部分失效**，以 W0 手册 §6 为准。

---

## 1. 任务执行状态（10/10 完成）

| # | 任务 | 状态 |
|---|---|---|
| A1 | `config/central_config.yaml` 同步（7 GSE、716/4399、ID 前缀、JWT host、状态词表、power/聚类阈值） | ✅ |
| A2 | OpenGWAS ID 注册表 + v4 JWT 门控 + `layer1/01_mr_pqtl_ards.R` 重写 + §4.1/4.2 + README | ✅ |
| A3 | MIMIC-IV v3.1 SQL 重写（`stay_id` / schema 限定 / ICD 无小数点 / icd_version 分支 / P/F 表型） | ✅ |
| A4 | Gate A/E 重写、补建 Gate B/C/D、MANIFEST 统一生成脚本、release.yml、CITATION / author statement / credentialing 声明对齐 | ✅ |
| B1 | 人类 OLV 公开转录组联网检索（**No-Go**）+ 两臂可比性约束 + M6/M7/S1/S2/S3 | ✅ |
| B2 | 真实病例数 716/4,399 + 推翻"IV 多效力高" + `layer1/02_power_probe.R` + 单一多重校正规则 | ✅ |
| B3 | Layer 1 重定位为共享因果背景、删除"三层闭环互证" | ✅ |
| B4 | Gate C 改为分析完整性/中立性门 | ✅ |
| B5 | 全仓删除 CAPS 外部验证 / AUC 复现 claim | ✅ |
| 收尾 | 全仓指纹扫描 + 统一 MANIFEST 重算 + 校验 + 日志 + 本覆盖矩阵 | ✅ |

---

## 2. 致命项 F1–F6

| 编号 | 处置 | 状态 | 落盘位置 |
|---|---|---|---|
| **F1** 两臂六维混杂 | 检索人类 OLV 数据 = **No-Go** → H1 降为**假设生成级**；预注册 Jaccard + 10,000 次置换零分布；组织/细胞、物种、时点、平台四项匹配敏感性；全文禁用"验证/证实/闭环互证" | **受控（不可消除，已降级并显式披露）** | `PROTOCOL.md` §1.2 / §3.3b / §5.4 / §5.5 / §13；`ROADMAP.md` §1.3b / §2 / §4 |
| **F2** pQTL 工具不足 | 按 Sun 2018 实证 2,995 蛋白 / 1,927 pQTL 重写：主分析单 cis **Wald ratio + 共定位**；多 IV 敏感性仅限 n_iv≥3 子集并报告子集大小；新增 `layer1/02_power_probe.R` 算可检测效应量下限 | ✅ 已解决 | `PROTOCOL.md` §3.1 / §4.2 / §8；`layer1/01…R`、`layer1/02…R`；config |
| **F3** 病例数写错 | 全文改 **716/4,399**（+replication 430/1,398），补 PMID 41033104、高危对照语义、多祖先分层、UKB 样本重叠、FTP/CC0 与显式列映射 | ✅ 已解决 | `PROTOCOL.md` §3.1 / §8；`ROADMAP.md` §1.1；`README.md`；`data_manifest.tsv`；config |
| **F4** Layer 1 零鉴别力 | 重定位为**共享因果背景 / 靶点筛选层**，明确不纳入 H1 验证链；设计图重画 | ✅ 已解决 | `PROTOCOL.md` §2 / §4 标题 / §14；`ROADMAP.md` §2；`README.md` Overview |
| **F5** Gate C outcome-driven | 改为**分析完整性门**：断言产物齐全、所有方向结果写入、效应量/CI/power/多重校正齐备；**绝不把显著性作为通过条件**；注明"主动设计 powered 分析 ≠ 预设结论" | ✅ 已解决 | `PROTOCOL.md` §9 + 中立性声明；`ROADMAP.md` §3；`gates/gate_c_analysis_completeness.R` |
| **F6** CAPS 外部验证不成立 | 删除"外部验证 / AUC 复现 / 0.820"全部正面表述；改为**方向性一致性检验**（`layer3/caps_direction_check.tsv`）+ 可选独立"围术期临床类比模型"；声明无蛋白矩阵、MIMIC 无蛋白测量 | ✅ 已解决 | `PROTOCOL.md` §1.3/§1.4/§3.4/§6.4/§6.5/§14；`ROADMAP.md` §0/§1.4/§2/§4；`layer3/02…R`；credentialing §13 |

---

## 3. 重大项 M1–M11

| 编号 | 处置 | 状态 |
|---|---|---|
| M1 ID 前缀 | 新建 `config/gwas_id_registry.tsv`（逐 ID 标记 `NOT_CALLABLE` / `UNVERIFIED` / `PENDING_ENUMERATION`）；脚本只抽 `VERIFIED` 具体 ID；coloc 限候选基因座 | ✅ |
| M2 v4 JWT | config 增 `opengwas_api_root` / `OPENGWAS_JWT`；脚本环境变量门控、token 绝不入仓库；`config/opengwas_verify.py` 产出 `gwas_metadata_YYYYMMDD.csv`；标注旧 EBI REST 已下线 | ✅（请求体形状待官方文档校准，见 §6） |
| M3 SQL schema | 全限定表名 + `stay_id` + `icd_version` 分支 + 无小数点 ICD 候选清单 + 互斥性实测 + 覆盖率报告 | ✅（代码清单授权后 dry-run 校准） |
| M4 暴露错分 / CPB 时长 | 更名"胸科肺切除亚群"、声明 OLV 不可验证；删除 CPB 时长特征，改缺失指示 + 可获得代理 | ✅ |
| M5 Berlin 不可执行 | 改称"基于 P/F 的低氧血症表型"；字典驱动 itemid（不凭记忆）、±60 min 配对窗、PEEP flag、缺失不填补、ICD 仅敏感性、Go/No-Go | ✅ |
| M6 伪重复 / double-dipping | 有效 n = 患者数；`duplicateCorrelation` + blocking；单细胞 pseudobulk；聚类与 DEG 独立划分 | ✅ |
| M7 不可证伪 | H3 改 Jaccard + 置换零分布；H4 预设 PAC/silhouette/bootstrap ARI/结局差异阈值（写入 config，gate 动态读取）；明确"固定 k 必产 k 簇"不是证据 | ✅ |
| M8 Gate A 逻辑反转 | 受控状态词表 + allowed 由 config 派生 + 核实日期/证据断言 + MIMIC 独立硬门控 + 审计产物 | ✅ |
| M9 Gate E 不校验 hash | 真正重算 SHA-256；兼容并警告旧 `*` 格式；检查 git 跟踪；`scripts/make_manifest.sh` 本地/CI 共用；release.yml 比对 committed 副本 + `sha256sum -c` | ✅ |
| M10 声明↔实际不符 | 补建 `gate_b_mr_quality.R`、`gate_c_analysis_completeness.R`、`gate_d_novelty_check.md`；CITATION `repository-code` 注释并标 planned；author statement 改条件式（DUA 未签、无分析产物） | ✅ |
| M11 config 不同步 | 7 个 GSE + Cureus 已核实 + Bristol 文献 anchor；并完成全仓下游扫描 | ✅ |

---

## 4. 一般项 G1–G9 与建议 S1–S3

| 编号 | 处置 | 状态 |
|---|---|---|
| G1 多重校正 | 指定单一主规则 = primary 蛋白集 BH-FDR；全蛋白标探索性；Bonferroni 仅敏感性（config + §4.2 + §8） | ✅ |
| G2 无 power 计算 | `layer1/02_power_probe.R` 用真实病例数 + 实测工具数算 R²/F/se_wald/可检测 OR 下限；无真实探针文件即 stop | ✅ |
| G3 时间线顺序 | W0 加入 JWT + `/gwasinfo` ID 核实 + power 探针为硬前置；§2 状态段同步；时间线全面重排 | ✅ |
| G4 机构签署 / 伦理 | credentialing §7 补机构签署官提示；伦理表述写"BIDMC IRB 审批/豁免 + 本单位无 IRB"，不得写自身获批 | ✅ |
| G5 档案进度 | S1 打勾、§7 改实际进度、§12 标已完成存档、§6 三条引用标**未核实** | ✅ |
| G6 `ieu-b-4982` / Olink | 两者标 `UNVERIFIED` / `NO_ID` 并由 Gate A 拦截；待 JWT 后 `/gwasinfo` 核实 | **受控（待核实）** |
| G7 FinnGen 版本 | 指定单一 **R12**（431 病例），候选可调用 ID 标未核实 | **受控（待核实）** |
| G8 AUC 0.820 无溯源 | 数字**完全删除**（含脚本注释） | ✅ |
| G9 meta 与 ComBat 互斥 | 主路线 = 数据集内 DEG → 效应量 meta；ComBat 合并矩阵仅敏感性 | ✅ |
| S1 人类 OLV 检索 | 已执行：E-utils `gds`/`sra` 多检索式 + `esummary` 逐条核验 + PMC 全文数据可得性 + WebSearch 交叉；**结论 No-Go** | ✅ |
| S2 claim type | H1 降为"提出并初步刻画两种候选 endotype（假设生成）" | ✅ |
| S3 失败降级路径 | 新增 §5.5 Go/No-Go 决策表 G0–G3，各自明确不达标降级路径 | ✅ |

---

## 5. 文件改动清单

**重写 / 新建**：`config/central_config.yaml`、`config/read_config.R`（UTF-8 安全配置读取器）、`config/gwas_id_registry.tsv`、`config/artifact_inventory.tsv`、`config/opengwas_verify.py`、`layer1/01_mr_pqtl_ards.R`、`layer1/02_power_probe.R`、`layer2/01_cpb_deg.R`、`layer3/01_mimic_extract.sql`、`layer3/02_endotype_cluster.R`、`gates/gate_a_accession_check.R`、`gates/gate_b_mr_quality.R`、`gates/gate_c_analysis_completeness.R`、`gates/gate_d_novelty_check.md`、`gates/gate_e_repro.R`、`scripts/make_manifest.sh`、`.github/workflows/release.yml`、`data_manifest.tsv`、`MANIFEST`、本文件。
**修订**：`PROTOCOL.md`（升 v1.1）、`ROADMAP.md`、`README.md`、`CITATION.cff`、`author_verification_statement.md`、`MIMIC-IV_CREDENTIALING.md`、`GITHUB_DEPOSIT_SOP.md`。
**保留原文（历史审计文档）**：`REVIEW_PROTOCOL_v1.0_2026-11-06.md`；credentialing §3 已提交 PhysioNet 的研究目的模板。

---

## 6. 仍待核实 / 未闭环（诚实清单）

1. **MIMIC-IV DUA 未签**（申请 2026-11-06 提交，审核中，预计 ~11-20）；Layer 3 全部脚本/SQL 标注"待授权后执行"。
2. **OpenGWAS v4 `POST /gwasinfo` 请求体形状未联网核实**（2026-11-06 宿主页返回 SPA shell）；`opengwas_verify.py` 提供 list / wrapped 双形态，运行前须按官方 v4 文档校准。
3. **具体可调用 ID 未核实**：`finn-b-J10_ARDS`、`ieu-b-4982` 的 trait、Olink 新版 pQTL ID、现代 pQTL（deCODE / UKB-PPP / Pietzner）的宿主与许可 → 全部列入注册表 `UNVERIFIED` / `PENDING_PROBE`，Gate A 拦截。
4. **Layer 1 / 2 / 3 脚本仍是骨架**：数据依赖部分为 TODO（无真实 GWAS 文件、无 GEO 矩阵、无 MIMIC 访问），尚未产生任何分析产物或统计数字；`mr_power.tsv` 等产物不存在时 gate 只报"未完成"，不假绿。
5. **MIMIC 授权后需 dry-run 校准**：BigQuery 实际 dataset 名、ICD 代码清单（`d_icd_procedures`）、itemid 字典解析、两亚群人数、P/F 可用率与剔除人数、亚群重叠。
6. **仓库尚未 git init / 推送 `yyx-4113`**：`CITATION.cff` 的 `repository-code` 已注释并标 planned；MANIFEST 未被 git 跟踪；**无 Zenodo DOI**；此时不得声称"可经实名仓库 URL + tag 复现"。
7. **credentialing §6 三条参考文献**（期刊名/年份/DOI）未逐条联网核实，已明确标注。
8. **`GSE75100`** 仅经 E-utils esummary 核验元数据、GEO 页面未打开，标 `unverified`，仅作检索命中记录，非数据源。
9. **F1 未消除**：无人类 OLV 组学，六维混杂只能靠降级 + 敏感性分析控制，不能当作已解决；若日后出现人类数据须重跑检索并更新 Go/No-Go。

---

## 7. 验证方式（本次收尾执行）

- **全仓指纹扫描**：grep 旧数字与旧措辞（`~395`、`3,282`、`prot-a` 单 ID 调用、`icustay_id` 作查询字段、`36.1%`/`32.4%`、`gate_c_positive_backbone`、`caps_external_validation`、`0.820`、`ACCESSION UNVERIFIED`、`CREDENTIALED (pending review)`、`public-verified`、`executed DUA`、活跃 `repository-code`）；命中项均为**否定/修订说明**或历史审计文档，无正面残留。
- **MANIFEST**：由 `scripts/make_manifest.sh` 统一生成（无星号 `hash  file` 格式），并用 `sha256sum -c MANIFEST` 独立校验；release.yml 在 tag 上比对 committed 副本。
- **Gate 实测（本机 R-4.4.3，2026-11-06）**：
  - **Gate A PASS** — 23 行 manifest；allowed 由 config 派生 = `verified-public`；**MIMIC 硬门控 = LOCKED**（DUA 未签）；eligible 12 / blocked+literature-anchor 11；产出 `gates/gate_a_report.tsv`。
  - **Gate B NOT RUN** — `layer1/mr_pqtl_ards.tsv` 尚不存在，脚本明确声明 "This is NOT a pass"，不假绿。
  - **Gate C NOT YET COMPLETE** — MIMIC unlocked = FALSE，10 个必需产物中 2 个存在（gate A/E 报告），逐项列出缺失；明确这是完整性状态而非假设检验结果。
  - **Gate E PASS** — MANIFEST 28 行，**28/28 独立重算 SHA-256 全部匹配**；明确提示 "MANIFEST is NOT git-tracked，不得声称可复现"；产出 `gates/gate_e_report.tsv`。
  - `sha256sum -c MANIFEST` 亦全部 OK；MANIFEST 无 `*` 星号标记。
- **实测中发现并修复的 3 个真实代码 bug**（正是"gate 全绿 ≠ 审核完成"的实证）：
  1. `yaml::read_yaml()` 在 Windows R-4.4.3 非 UTF-8 locale 下读取含非 ASCII 的 config 时报 "invalid input found on input connection" 并返回不完整配置 → Gate A/B 阈值 derivation 失败。修复：config 全量 ASCII 化 + 新建 `config/read_config.R`（读原始字节并声明 UTF-8 后 `yaml::yaml.load`），所有 gate 与 layer 脚本统一 source 调用。
  2. `yaml.load()` 把 `status_vocabulary` 解析为**命名 list** 而非字符向量 → Gate A 的 `%in%` 词表校验会失效。修复：取 `names(cfg$status_vocabulary)`。
  3. Gate C 中 `required_when == "post-DUA" && mimic_unlocked` 用标量 `&&` 作用于长度 13 的向量 → "length = 13 in coercion to logical(1)"。修复：改为向量化 `&`。
  - 另修 `layer1/01_mr_pqtl_ards.R` 的列映射判断改为 `startsWith(cm, "UNSET")`，避免与 config 文本逐字耦合。
- **"gate 全绿 ≠ 审核完成"**：以上只验证自洽与可执行性，**未验证任何科学数字**（无真实分析产物）；任何"可否投稿"判定仍须按 §9 纪律重做三步。

## 8. 边界

- 本报告与 `REVIEW_PROTOCOL_v1.0_2026-11-06.md` 均为**审计文档**，不构成分析结果。
- 本次未改动任何真实数据、未生成任何统计结论、未创建 GitHub 仓库、未签 DUA。
- **gate 全绿 ≠ 审核完成**：任何"可否投稿"判定仍须按 §9 纪律重做三步（逐行读脚本 / 核对声明与仓库实际状态 / 独立重算关键统计量）。
