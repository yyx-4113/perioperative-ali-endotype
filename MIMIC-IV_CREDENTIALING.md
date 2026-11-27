# MIMIC-IV Credentialing Dossier — 围术期 ALI Endotype 项目

> 用途：把 MIMIC-IV 准入流程、所需材料、合规红线、发表署名一次性收齐，照做即可。
> 要求核实日期：**2026-11-05**（来源：PhysioNet FAQ、mimic.mit.edu 官方 access 指南、MIMIC-IV v3.1 项目页）。
> 最新版本：**MIMIC-IV v3.1**（2024-10-11 发布；patients 364,627 / admissions 546,028 / icustays 94,458，含 2020–2022 数据）。

---

## 0. 进度总览（逐条打勾）

- [x] **S1** 注册 PhysioNet 账号 — https://physionet.org/register/ ← 已完成（S2.3 已提交申请，见 §13；此前漏勾，2026-11-06 补正）
- [x] **S2.1** CITI 注册并选课：affiliation = "Massachusetts Institute of Technology Affiliates"，course = "Data or Specimens Only Research"（**免费**）← 2026-11-05 已完成注册（组织选择框搜 MIT Affiliates 而非自家医院，绕过死路）
- [x] **S2.2** 完成两门课程并下载 **CITI Completion Report**（⚠️ 必须是"完成报告"，不能只交结课证书）← 2026-11-05 双课完成（DoSOR 得分 95 / COI 得分 90），详见第 11 节核验记录
- [x] **S2.2b** PhysioNet 对提交的 CITI training report 的**审核已 APPROVED** ← **2026-11-11 收官方邮件确认**（"your CITI Data or Specimens Only Research training was approved"）；此为 D2 两条独立审核之一的 training 审核；另一条 credentialing 申请仍 Pending（见 §15.9 / §15.3 D2 行）
- [x] **S2.3** 在 PhysioNet 个人页（Settings → Credentialing / Training）提交 training 凭证 + credentialing 申请 ← **2026-11-06 已提交**
- [x] **S2.4** 账号绑定 **ORCID**（0009-0004-9698-6552）+ 加机构邮箱，加速隶属核验 ← **2026-11-06 已完成**
- [ ] **S3** 等待审核（官方口径 **1–2 周**；材料不全会延迟/拒）← ⚠️ **11-17 credentialing 被拒（ORCID 姓名不匹配），须修 ORCID + 重开申请；training 支路 11-11 已批。详见 §15.11**
- [ ] **S4** 审核通过后在线签 **MIMIC-IV 的 DUA**（仅 MIMIC-IV；若还要 MIMIC-IV-Note / -ED 须另签各自 DUA）
- [ ] **S5** 选定访问方式：**BigQuery 推荐**（写 SQL 最省事）/ 本地 PostgreSQL / GCS / AWS

---

## 1. 认证三件套（必做）

| 项 | 说明 | 费用 |
|---|---|---|
| ① PhysioNet 账号 | physionet.org 注册，登录后 Settings 有 Credentialing / Training 面板 | 免费 |
| ② Credentialing | 提交个人信息、研究目的、机构隶属、**必填一位 reference（推荐人）**：学生/博后填导师，其他身份（独立医师）填一位**同事 colleague** | 免费 |
| ② CITI 培训 | 课程名 **"Data or Specimens Only Research"**，affiliation 选 **"Massachusetts Institute of Technology Affiliates"** → 免费 | 免费 |
| ③ 签 DUA | 审核通过后对每个 MIMIC 数据集分别签 DUA | 免费 |

**关键省钱/省时点**：CITI 若不选 MIT Affiliates 可能会收费；选它即免费，且 PhysioNet 能直接与 CITI 核验你的记录。

---

## 2. 永新专属预填信息（粘贴用）

- 姓名：**Yongxin Yang（杨永新）**
- 机构全称：**The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China**
- ORCID：**0009-0004-9698-6552**
- 通讯邮箱：**960856791@qq.com**
- 身份：**独立研究者 / 麻醉科医师（非学生、非博后 → reference 填一位同事 colleague，而非导师）**
- 研究角色：单作者 PI

---

## 3. 申请表单"研究目的 / 合法利益声明"模板（英文，粘贴进 credentialing 表单）

> I am an anesthesiologist investigating perioperative acute lung injury (ALI), specifically two mechanistically distinct endotypes: cardiopulmonary bypass-associated ARDS (CPB-ARDS) and one-lung ventilation-associated lung injury in thoracic surgery. I will use MIMIC-IV (v3.1) to (1) define and extract cardiac-surgery/CPB and thoracic-surgery subcohorts, (2) characterize ALI/ARDS incidence and perioperative risk factors using structured tables (diagnoses_icd, procedures_icd, labevents, chartevents, ventilation-derived variables), and (3) compare the two endotypes to inform precision perioperative medicine. All analysis will be performed on credentialed infrastructure; no protected health information will be redistributed, published as individual records, or uploaded to external cloud services.

（中文对照，便于你自查：我是麻醉科医师，研究围术期 ALI 的两种机制不同 endotype——CPB-ARDS 与胸科单肺通气肺损伤；用 MIMIC-IV v3.1 定义并提取心脏手术/CPB 与胸科手术亚队列，用结构化表刻画 ALI/ARDS 发生率与围术期危险因素，并比较两 endotype。所有分析在受控环境完成，不再分发、不发布个体记录、不上传外部云服务。）

---

## 4. 合规红线（DUA 具法律约束力，务必遵守）

1. **禁止把 MIMIC 数据上传到任何云端 LLM API**（零留存政策）。本地模型可。→ 我方所有 MIMIC 分析走 SQL / 本地脚本，**绝不**喂入 WorkBuddy、CodeBuddy 等云 LLM。
2. **禁止在论文中发布个体患者影像或临床自由文本**（需患者同意）。只用结构化表（diagnoses / procedures / labs / chartevents）。
3. **数据不可团队内共享**，每人须各自 credentialed；不向他人转发 CSV/ZIP。
4. 衍生数据集/模型视为含敏感信息，若共享须在 PhysioNet 同协议下发布。
5. 若用 MIMIC 缩写命名衍生集，须加 "Ext"（如 `MIMIC-IV-Ext-PeriopALI`）。

---

## 4.9 PhysioNet 同名 / 派生数据集辨识（防搜错，2026-11-27 实测）

> 作者两次在 PhysioNet 搜索时命中派生集（先 "MIMIC-IV on FHIR"）。本项目**只需主库 MIMIC-IV**，以下为辨识表。

| 页面标题 | 版本 / 发布 | DOI | 性质 | 本项目 |
|---|---|---|---|---|
| **MIMIC-IV** | **v3.1 / 2024-10-11** | `10.13026/kpb9-mt58` | **原始关系型主库**（hosp + icu） | ✅ **唯一要申请** |
| MIMIC-IV on FHIR | v2.1 / 2024-11-12 | `10.13026/rrj1-ny66` | 由 **MIMIC-IV v2.2** + ED 转成的 FHIR 资源（Condition/Encounter/Observation…），供互操作性研究 | ❌ 旧版派生、形态不符、仍须先有主库凭证 |
| MIMIC-IV Clinical Database Demo on FHIR | v2.1.0 / 2025-08-27 | — | 100 患者 FHIR 子集（Open Access） | ❌ 仅 demo |
| MIMIC-IV-Note | v2.2 | `10.13026/1n74-ne17` | 自由文本病历 | ❌ 违 §6 合规红线（禁自由文本），另签 DUA |
| MIMIC-IV-ED | v2.2 | `10.13026/5ntk-km72` | 急诊模块 | ❌ 与围术期队列无关，另签 DUA |
| MIMIC-CXR | v2.0.0 | — | 胸片影像 | ❌ 不做影像判读 |
| MIMIC-III | — | — | 旧版（`icustay_id`） | ❌ 混用会出错 |

**口诀**：标题含 `on FHIR` / `Demo` / `-Ext` / `-Note` / `-ED` / `-CXR` 的一律是派生集或子集；只要标题**就是 "MIMIC-IV"**、版本 **v3.1** 的那个。

---

## 5. 本项目在 MIMIC-IV 的目标人群定义（2026-11-06 复核后修订，与 PROTOCOL §6.2/6.3 一致）

> ⚠️ 以下为**授权后的 dry-run 校准清单**，不是已验证的队列定义；第 3 节"研究目的声明"为已提交申请的历史文本，保持不变。

- **schema / BigQuery（2026-11-06 官方核实）**：MIMIC-IV v3.1 用 `stay_id`（非 MIMIC-III 的 `icustay_id`）；共享项目为 **`physionet-data`**，表引用必须**反引号全限定**（`` `physionet-data.mimiciv_icu.icustays` `` 等），查询在自己的 billing project 下执行；**ICD 码不带小数点**，必须按 `icd_version` 分开 ICD-9 / ICD-10-PCS。渲染、静态校准与 dry-run 命令见 `W0_OPS_MANUAL_2026-11-06.md` §4。
- **CPB / 心脏手术亚群**：ICD-9 CABG `3610–3619`、瓣膜 `35x`、体外循环辅助 `3961`；ICD-10-PCS 候选前缀 `0210/02Q/02R/5A1`。授权后须用 `d_icd_procedures.long_title` 逐条校准并记录最终清单与人数。
- **胸科肺切除亚群（原"OLV 亚群"）**：**肺切除 ≠ 单肺通气**；OLV 是麻醉技术、无 ICD 操作码，MIMIC-IV 无法验证，仅作手术类型替代并声明暴露错分。ICD-9 `32x` / ICD-10-PCS `0BT*` 为候选前缀。
- **两亚群重叠**：不再先验假设互斥，用 `INTERSECT DISTINCT` 实测并报告。
- **结局**：**基于 P/F 的低氧血症表型**，不是 Berlin ARDS（胸片双侧浸润需自由文本影像，而合规红线禁用自由文本）。itemid 必须经 `d_labitems` / `d_items` 字典解析（不凭记忆），配对窗口 ±60 min，缺失不填补；ICD-9 `51882` / ICD-10 `J80` 仅作敏感性。
- **无 CPB 时长**：改用体外循环记录的缺失指示 + 输血量/乳酸/通气参数等可获得代理。
- 详见 `layer3/01_mimic_extract.sql`（可执行草案，标注全部候选代码与待校准点）。

---

## 6. 发表署名声明（Boilerplate，写入 Methods/Acknowledgements）

- Johnson A, Bulgarelli L, Pollard T, et al. **MIMIC-IV (version 3.1)**. PhysioNet. 2024. doi:10.13026/kpb9-mt58
- Johnson AEMW, Bulgarelli L, Shen L, et al. **MIMIC-IV, a freely accessible electronic health record dataset**. Sci Data 10, 1 (2023). doi:10.1038/s41597-022-01899-x
- Pollard T, Moody BE, Lehman L, et al. **PhysioNet as a global platform for biomedical research**. Nature Health. 2026. doi:10.1038/s44360-026-00096-z

> ⚠️ **未核实标记（2026-11-06）**：以上三条引用（期刊名、年份、DOI）均为档案初稿记录，**本轮未逐条联网核实**。按"引用与期刊信息不凭记忆"纪律，投稿前须逐条在 PhysioNet 项目页 / CrossRef 核验；未核实前**不得**写入稿件参考文献或据此声称期刊信息。

---

## 7. 时间线（2026-11-06 实际进度校准，替代初稿"第 0 周"版本）

| 时间 | 动作 | 实际状态 |
|---|---|---|
| 2026-11-05 | 注册 PhysioNet 账号 + CITI 双课完成 + 下载 Completion Report | ✅ 完成（§11 核验记录） |
| 2026-11-06 | 上传 CITI Report + 提交 credentialing 申请 + 绑定 ORCID / 机构邮箱 | ✅ 完成（§13） |
| 2026-11-06 起 | 等待审核（官方口径 1–2 周，预计 ~2026-11-20 前） | ⏳ **审核中（S3）** |
| 审核通过后 | 签 MIMIC-IV DUA → 开通 BigQuery | ⏳ 未开始（S4/S5） |
| 授权后 | Layer 3 dry-run：校准 ICD 代码清单、字典解析 itemid、实测两亚群人数与 P/F 覆盖率 | ⏳ 未开始 |

> **G4 补充（机构签署 / 伦理表述）**：PhysioNet DUA 常需**机构签署官（institutional signing official）**会签，并非仅本人在线点击；应提前向本院科研管理部门确认签署流程并预留时间。论文伦理声明写"MIMIC-IV 数据由 BIDMC IRB 审批 / 豁免（以 Sci Data 2023 原文表述为准）+ 本单位无 IRB、仅用公开去标识化数据"，**不得**写成"本研究已获本单位 IRB 批准"。

> 注：MIMIC 审批是本项目**唯一硬性门控**，但 Layer 1（因果遗传）与 Layer 2（GEO 转录组）**不需要 MIMIC**，可立即并行推进，不受审核等待影响；不过 Layer 1 仍须先完成 W0 的 OpenGWAS ID 核实与 IV 数可行性探针（见 `config/gwas_id_registry.tsv`）。

## 8. CITI 选课问卷标准答案（Q1–Q7，MIT Affiliates 通道）

| 题 | 问题 | 正确选择 |
|---|---|---|
| Q1 | 新学员基础 IRB 课程分组 | **Basic IRB Data or Specimens Only Research** |
| Q2 | 既往是否完成机构批准的基础 IRB 课 | **I have not previously completed an approved Basic IRB Course.** |
| Q3 | 是否选法语模块 | **No** |
| Q4 | RCR 课程注册 | **No, thanks.** |
| Q5 | 是否选 NIH/PHS 利益冲突课 | **Yes**（必选，对应所需 COI 模块）|
| Q6 | 实验动物研究 | **全不选**（人类 EHR/MIMIC 数据研究，不用实验动物）|
| Q7 | GCP 课程 | **Not at this time.** |

提交后 `My Courses` 须出现：**Data or Specimens Only Research** + **Conflicts of Interest** 两门，方为正确。

## 9. CITI COI 模块测验答案（实测，2026-11-05）

> 用户实测 4/5 通过（80%，COI 模块通常 80% 即过）。以下为 CITI 实际判分标准。

| 题 | 正确选项 | 备注 |
|---|---|---|
| Q1 | Except if income is from the institution that currently employs the investigator | 雇主支付的版税排除 |
| Q2 | **The aggregate of consulting income and stock exceeds $5,000 → significant financial interest** | ⚠️ CITI 按"酬金+股权相加 > $5,000"判；联邦法规字面是各自门槛，但题库以相加为准 |
| Q3 | No later than the time of applying for funding | 初始披露不迟于申请时 |
| Q4 | 30 days | 新增利益更新披露 = 发现/获得后 30 天 |
| Q5 | Any equity interest in a non-publicly traded company must be disclosed | 非公开交易公司股权须披露 |

**更正记录**：此前误告"收入与股权分别判断、不能相加、第4项是陷阱"——实测错误。CITI 此题以相加超 $5,000 为 SFI。

## 10. CITI DoSOR 课程其余测验答案

### 10a. 机构责任组（Q1–Q5，法规作答·待用户实测核对）
| 题 | 正确选项 |
|---|---|
| Q1 | Evaluate whether a significant financial interest is related to research and constitutes an FCOI |
| Q2 | The FCOIs of senior/key personnel on PHS-funded projects |
| Q3 | A report to PHS of efforts to deal with bias found in research conducted while there was an unreported FCOI |
| Q4 | Investigators must disclose SFIs related to institutional responsibilities, not just a particular project |
| Q5 | Disclose new FCOIs to the PHS awarding component within 60 days of discovery |

### 10b. Belmont 基础伦理组（Q1–Q3，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | Determining that the study has a maximization of benefits and a minimization of risks |
| Q2 | Persons with diminished autonomy are entitled to protection |
| Q3 | Respect for Persons, Beneficence, Justice |

### 10c. 法规史 / 伦理史组（Q1–Q5，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | Death of Research Subject (Jesse Gelsinger) |
| Q2 | US Public Health Service Policy |
| Q3 | Voluntary consent |
| Q4 | Prisoners are not free to say no |
| Q5 | Established the National Commission |

### 10d. IRB 实操组（Q1–Q5，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | Report the AE in a timely manner per IRB policies using IRB-provided forms/mechanism |
| Q2 | For a minimum of three years after completion of the study |
| Q3 | ≤ minimal risk AND meets an expedited category |
| Q4 | Changes must be immediately implemented for the health/well-being of the subject |
| Q5 | Occur at least annually |

### 10e. 隐私·保密·HIPAA 组（Q1–Q4，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | A breach of confidentiality |
| Q2 | The research could not practicably be carried out without the waiver of consent |
| Q3 | All of the above |
| Q4 | No interaction/intervention with subjects AND data has no identifiers |

### 10f. 生物样本·基因·GINA 组（Q1–Q5，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | No, because it would be unethical to conduct research not consistent with the original consent |
| Q2 | Health insurance and employment discrimination |
| Q3 | De-Identified |
| Q4 | Understanding the purpose and context of a specific study is critical |
| Q5 | No, because B cannot readily ascertain identity AND agreed not to re-identify |

### 10g. 脆弱性 / NBAC 组（Q1–Q5）
| 题 | 正确选项 | 备注 |
|---|---|---|
| Q1 | Is there a power differential between researchers and subjects? | 高置信 |
| Q2 | Situational cognitive vulnerability | 高置信 |
| Q3 | Physical control, coercion, undue influence, and manipulation | 高置信 |
| Q4 | A physician recruiting patients to be subjects（**四选项均属 deferential，待实测校准**）| ⚠️ 单选但四选项全对，提交时先试医师项，以实测为准 |
| Q5 | Inducements = undue influence if they alter decision-making re: risk-benefit | 高置信 |

### 10h. HIPAA 专门组（Q1–Q5，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | Can qualify as "preparatory to research" for initial contact, but data should not leave the covered entity |
| Q2 | IRB/Privacy Board, Privacy Officer, or Security Officer, depending on the issue |
| Q3 | Development of generalizable knowledge |
| Q4 | Must be more detailed for disclosures involving fewer than 50 subject records |
| Q5 | Uses "plain language" the data subject can understand |

### 10i. COI 法规·机构层组（Q1–Q5，高置信）
| 题 | 正确选项 |
|---|---|
| Q1 | Applicants submitting marketing applications disclose COIs of clinical-study researchers |
| Q2 | No later than the time of proposal submission |
| Q3 | Researcher |
| Q4 | An industry sponsor pays for construction of a new research laboratory at the organization |
| Q5 | Inherent controls |

---

## 11. CITI 完成核验记录（PDF 实测，2026-11-05/06）

> 4 个 PDF 已落盘于 `D:/生信分析/`：`citiCompletionReport_16249084_80783507.pdf`、`citiCompletionCertificate_16249084_80783507.pdf`、`citiCompletionReport_16249084_80783508.pdf`、`citiCompletionCertificate_16249084_80783508.pdf`。已用 workbuddy-pdf 提取核验。

| 字段 | 课程 1（80783507） | 课程 2（80783508） |
|---|---|---|
| Curriculum Group | Human Research | CITI Conflicts of Interest |
| Learner Group | Data or Specimens Only Research | Conflicts of Interest |
| Affiliation | MIT Affiliates (ID 1912) | MIT Affiliates (ID 1912) |
| 姓名 / ID | yongxin yang (16249084) | yongxin yang (16249084) |
| 机构邮箱 | 960856791@qq.com | 960856791@qq.com |
| 完成日期 | 05-Nov-2026 | 05-Nov-2026 |
| 过期日期 | 05-Nov-2029（3 年）| 05-Nov-2030（4 年）|
| 报告得分 | **95**（及格 90）| **90**（及格 80）|
| 模块明细 | Belmont 3/3、History&Ethics 4/5、Basic IRB 5/5、Records-Based 4/4、Genetic 4/5、Populations 5/5、HIPAA 5/5、COI-in-HS 5/5、MIT No Quiz | Financial COI 4/5、Institutional Responsibilities 5/5 |

**核验结论**：两门课均**通过且分数高于及格线**；affiliation 为 MIT Affiliates（免费通道），与申办要求一致。**下一步须上传的是这两份 `Completion Report`（Part 1+2），不是 Certificate**——但 4 份都备着更稳。

**验证链接（必要时自证）**：
- 80783507: www.citiprogram.org/verify/?kdebe2e01-5816-42d8-a921-d46a678be8fc-80783507
- 80783508: www.citiprogram.org/verify/?kc64bd03c-31e9-437f-aac6-f569ebb17bb7-80783508

> ⚠️ 档案记录：CITI 系统存储姓名为小写 "yongxin yang"、Institution Unit 为 "Department of pain"——不影响 PhysioNet 核验，提交 PhysioNet 时仍用标准大写姓名 Yongxin Yang 即可。

---

## 12. 回 PhysioNet 提交步骤（S2.3 / S2.4，已于 2026-11-06 完成；以下留作存档）

1. 登录 PhysioNet → 右上角头像 → **Settings**。
2. **Training** 面板：上传 `citiCompletionReport_16249084_80783507.pdf` 与 `citiCompletionReport_16249084_80783508.pdf`（两份 Report；Certificate 备而不必传）。
3. **Credentialing** 面板：粘贴第 3 节的英文"研究目的声明"；**Reference 栏填一位同事（colleague）的姓名/机构邮箱/单位/职称**（非导师、非自己、非学生；机构邮箱，且须能及时回复，否则拖延审批）。
4. **Profile**：绑 ORCID `0009-0004-9698-6552` + 加机构邮箱（如无可暂用 QQ 邮箱，机构邮箱加速核验）。
5. 提交 → 等 **1–2 周**审核 → 签 **MIMIC-IV DUA** → 开通 BigQuery。

---

## 13. 申请提交记录（2026-11-06 更新）

- **状态**：S2.3（提交 credentialing 申请）+ S2.4（绑 ORCID `0009-0004-9698-6552` / 加机构邮箱 `960856791@qq.com`）已于 **2026-11-06** 完成；当前处于 **S3 审核中**。
- **预计时间线**：以 2026-11-06 为起点，官方口径 **1–2 周**（约 **2026-11-20 前**）出审核结果 → 通过后签 MIMIC-IV DUA → 选 BigQuery 访问 → 解锁 Layer 3。
- **方案含义**：Layer 3 仍为 **"已就绪待解锁"** —— SQL、人群定义、endotype 聚类稳定性与 CAPS 报告风险因子的方向性一致性检验计划须**预先写好**，一旦授权即执行；**Layer 1 / 2 不依赖 MIMIC**，但仍须先完成 W0 的 OpenGWAS ID 核实与 IV 数/效力探针（见 `PROTOCOL.md` §11 时间线）。Layer 3 无蛋白测量，**不声称 CAPS 外部验证**。
- **合规提醒（重申）**：审核期及之后，MIMIC 数据**零留存**——绝不喂云端 LLM，只走 SQL / 本地脚本；论文不发个体级数据；衍生集命名须加 "Ext"（如 `MIMIC-IV-Ext-PeriopALI`）。

---

## 14. 2026-11-09 状态核查（作者反馈两个邮箱均未收到确认邮件）

**触发**：作者反馈 PhysioNet 未发来确认邮件，且申请回执中登记的备用邮箱同样未收到。本轮**只做只读核查**：未登录 PhysioNet、未发送任何邮件、未修改申请、未重跑任何分析。

### 14.1 邮箱实测（QQ 邮箱连接器，只读）

| 范围 | 结果 |
|---|---|
| 收件箱 2026-11-04 起全量（30 封） | 仅 3 封 PhysioNet 自动回执：Account Activation（UTC 11-05 14:06）、training application notification（UTC 17:24）、credentialing application notification（UTC 17:45 = 北京时间 11-06 01:45）。**无任何审核结果信 / reference 确认信** |
| 垃圾箱 2026-11-01 起全量（6 封） | 无 `physionet.org` 来信，未被误拦 |
| 备用邮箱（`suda-edu.cn` 域） | 作者本人 2026-11-09 反馈：同样未收到 |

### 14.2 官方口径（2026-11-09 live 核实原文）

- credentialing 回执原文：`Please allow one week for your application to be reviewed and processed`，状态页 `https://physionet.org/credential-application/`。
- training 回执**独立**，状态页 `https://physionet.org/settings/training/`。官方 FAQ 明确 credentialing 与 training 是**两条独立审核**，CITI training report 也须 approved 后才能签 DUA——本档案 §13 此前只跟踪了 credentialing，此处补记 training 状态同样待查。
- FAQ Q1：`Approval time typically takes 1-2 weeks`；Q2：`If your status has remained pending for more than a week, a confirmation email may have been sent to your reference ... ask your reference to check if they have received an email from credentialing@physionet.org that requires a response`；Q3：按收到顺序审核，**不提供加急**。
- MIMIC Getting Started：`When your application has been approved you will receive an email notification`；`Do not list yourself as reference`；`Submissions that are clearly incomplete, incorrect, or frivolous may be discarded without notice`。
- 官方联系：`contact@physionet.org`（About 页）；reference 确认信发件地址 `credentialing@physionet.org`（FAQ Q2）。

### 14.3 时间判断（**不改变任何既有结论**）

申请提交 2026-11-06。2026-11-09 是第 **3** 天，**未到回执承诺的一周，也远未到 FAQ 的 1–2 周**；发给 reference 的确认信按 FAQ Q2 是在「Pending 超过一周」后才需要排查。因此两个邮箱都没有确认信，**当前属于正常等待，不构成异常、也不构成被拒证据**。三封自动回执反而证明申请已进入系统。

| 时点 | 含义 |
|---|---|
| **2026-11-13** | 满一周 → 首次触发 FAQ Q2 排查（让 reference 查收 `credentialing@physionet.org`，含垃圾箱，并及时回复） |
| **2026-11-20** | 台账预计上限；**同日 OpenGWAS JWT 到期 + G2 决策点**。仍未授权 → 按 `PROTOCOL.md` §5.5 降级，A 稿直接走，不回插 MIMIC 结果 |

### 14.4 ⚠️ 待作者核实（**未核实前不得写成结论**）

1. 申请回执中 reference 邮箱域名记为 `suda-edu.cn`。系统 DNS 实测该域**有 MX**（阿里企业邮 `mx1/2/3.qiye.aliyun.com`），**能收信**，故「两个邮箱都没收到」不是域名不存在或退信导致的。
2. 但苏州大学官方教职工邮箱域为 `@suda.edu.cn`（校方 ITS 页；MX 为网易企业邮）；`@suda-edu.cn` **不是官方域**，疑似把 `.` 误写成 `-`。
3. 该地址前缀与作者 CITI 账号 `yyx-4113` 一致，且 CITI 注册通知亦发至该地址。若它其实是**作者本人的备用邮箱**，则 reference 栏等于填了自己，违反官方 `Do not list yourself as reference`，且确认信不会到达真实推荐人。
4. 回执中登记的 reference 姓名与该邮箱是否属于同一人、是否需要撤回/更正，**只能由作者本人登录状态页核实**；本轮未替作者判定、未向 PhysioNet 发信、未改动申请。按隐私纪律，**完整个人邮箱与推荐人姓名不写入仓库**。

### 14.5 建议动作（按时间，均需作者本人执行）

| 时点 | 动作 |
|---|---|
| 立即 | 登录 `https://physionet.org/credential-application/` 查看 Decision（Pending / 需补材料 / 退回），并同时查 `https://physionet.org/settings/training/` 的 CITI report 状态。**状态页是唯一权威状态源，比等邮件可靠** |
| 立即 | 核对 reference 姓名与邮箱是否匹配、是否为本人邮箱；若确为笔误，查看状态页有无 Edit / Withdraw 入口，无则通过 `contact@physionet.org` 或回复 `credentialing@physionet.org` 请求更正（**需作者明确确认后才可代拟邮件**） |
| 11-13 | 仍 Pending → 请真实推荐人查收 `credentialing@physionet.org` 来信（含垃圾箱）并及时回复 |
| 11-20 | G2 决策点 + JWT 重签；未授权则 Layer 3 保持 `LOCKED`，A 稿按 §5.5 降级直走 |

**合规红线不变**：MIMIC 数据零留存、绝不喂云端 LLM、不发个体级数据、衍生集命名加 `Ext`；Layer 3 仍为 `LOCKED`。

---

## 15. 2026-11-09 研究范围声明登记与「决定：待定」台账

**触发**：作者于 2026-11-09 提供项目原始研究范围声明（自述生效 2026-11-05 12:45），并附状态字段「决定：待定」。本节为**只读核对 + 原样登记**：未登录 PhysioNet、未发信、未改动申请、未重跑任何分析、未改任何 `[A##]` 值。同步记录见 `ROADMAP.md` §7.15。

### 15.1 作者原文（逐字保留，含原有措辞与标点）

> 研究主题：我是一名麻醉学家，研究围手术期急性肺损伤（ALI），具体关注两种机制上不同的内型：心肺搭桥相关急性肺损伤综合征（CPB-ARDS）和胸外科单肺通气相关肺损伤。我将使用MIMIC-IV（v3.1）来（1）定义并提取心脏外科/CPB和胸外科的亚队列，（2）利用结构化表格（diagnoses_icd、procedures_icd、实验室事件、图表事件、通气来源变量）描述ALI/ARDS的发生率和围手术期风险因素，以及（3）比较两种内镜型以指导精准围手术期医学。所有分析都将在认证基础设施上进行;不会将受保护的健康信息重新分发、作为个人记录发布或上传到外部云服务。
> 本协议生效日期：2026年11月5日，中午12：45。
> 决定：待定

> 注：原文「两种内镜型」按上下文应为「两种内型（endotype）」；此处**不代为改写**，只作标注。原文的分号、空格与用词一并保留，以免登记过程引入不可追溯的润色。

### 15.2 时间戳诚实性（禁止回溯式预注册）

| 项 | 值 | 证据性质 |
|---|---|---|
| 作者自述协议生效时点 | 2026-11-05 12:45（北京时间） | 作者本会话提供；**无第三方不可篡改时间戳** |
| 本仓库首次登记该声明 | 2026-11-09 | 本节所在 commit + annotated tag |
| `PROTOCOL.md` v1.0 / v1.1 | 起草 2026-11-06 | 仓库文件 |
| `PROTOCOL.md` v1.2（现行） | 2026-11-08 **post-hoc** 重登记 | `PROTOCOL_AMENDMENT_2026-11-08_DRAFT.md` |
| A 稿内容定稿 v1.0 | 2026-11-09 | tag `v0.4.0-a-route-content-v1.0` |

**硬规则（防 HARKing）**：

1. 本节**不得**被用作 A 稿 `pre-specified primary analysis` 的证据。A 稿主要科学问题是 2026-11-08 在全部结果已知后重登记的，Methods 与 Limitations **双处披露**不变，Gate D 禁语表不变。
2. 本节只登记**原始临床研究意图（Layer 3 / MIMIC-IV）**，不追认任何已执行分析的预指定性，也不改变 `PROTOCOL.md` v1.2 的证据分层。
3. 若需让 2026-11-05 具备「预注册」效力，须补**独立第三方时间戳凭证**（OSF / 期刊注册 / 机构带时间戳存档）；本仓库 11-09 的 commit 不能替代，更不能倒填日期。

### 15.3 「决定：待定」的所指与当前裁决状态

| 编号 | 决策点 | 定义与通过条件 | 触发时点 | 当前状态 | 权威状态源 |
|---|---|---|---|---|---|
| D1 | **G2 MIMIC 授权**（`PROTOCOL.md` §5.5） | DUA 已签 + BigQuery 可用 + 两亚群 P/F 覆盖人数足以聚类 | 2026-11-20（与 OpenGWAS JWT 到期同日）；**2026-11-27 裁决** | **G2 = No-Go（2026-11-27，作者批准）**：三条达标条件 **0/3** 满足 → 执行 §5.5 降级；Layer 3 仍 `LOCKED`；A 稿解除 MIMIC 等待 | 本档案 §15.12（裁决）+ §15.6（预指定规则）；PhysioNet 状态页（本人登录） |
| D2 | **credentialing / training 申请决定** | 两条独立审核均 approved | 11-06 提交 → 11-11 training 批准；**11-17 credentialing 因 ORCID 姓名不匹配被拒（详见 §15.11）** | **NOT APPROVED（可修复）**：training 支路 APPROVED（11-11）；credentialing 支路 2026-11-17 拒（ORCID 中文姓名 vs 英文申请不符），须修 ORCID + **重开新申请**；**非永久拒签** | 拒信原文 + `https://physionet.org/credential-application/`（重开入口） |
| D3 | **A 稿是否投 / 是否三层合并** | 取决于 D1 结果 | 11-20 之后；**2026-11-27 随 D1 裁决** | **已裁决（2026-11-27）**：A 稿按 `PROTOCOL.md` §5.5 降级路径**直走**，作 Layer 1 + Layer 2 两层论文提交，**不做三层合并**；仍 `content-complete / NOT submittable`（B1/B2/B8/B9/B10/B12/B13/B14 未闭） | `draft/manuscript/submission/submission_checklist.md`（B11 已闭） |

**结论：决定维持「待定」，本节不代替作者裁决。** 状态页 Pending 只说明尚未出结果；§14.3 的时间判断（未到一周、不构成异常或被拒证据）与 §14.4 的 reference 邮箱疑点**均不变**。

### 15.4 研究范围与已封版 `PROTOCOL.md` §6 的逐条对应（含不得删除的限制）

| 声明中的目标 | 仓库对应 | 必须保留的预指定限制（**本节不修改这些条文**） |
|---|---|---|
| (1) 定义并提取心脏外科/CPB 与胸外科亚队列 | §6.2 | **OLV 是麻醉技术、无 ICD 操作码，MIMIC-IV 无法验证**；第二亚群已更名为「胸科肺切除」手术类型替代，存在暴露错分，全文不得称 "OLV-endotype 队列"；两亚群 `hadm_id` 重叠须用 `INTERSECT DISTINCT` 实测；**CPB 时长不可用**（`procedureevents` 非必填，缺失 ≠ 未做）；ICD-9 / ICD-10-PCS 须按 `icd_version` 分支并用 `d_icd_procedures.long_title` 逐条校准 |
| (2) 用结构化表描述 ALI/ARDS 发生率与围术期风险因素 | §6.3 | **不能声称 Berlin ARDS**（缺胸片双侧浸润与心源性水肿排除，影像在自由文本，Note 须另签 DUA）；只报「基于 P/F 的低氧血症表型」，ICD 仅作敏感性；PO2 / FiO2 / PEEP 的 `itemid` 必须经字典查询解析，`config/mimic_itemid_map.tsv` 当前 4 项全为 `UNRESOLVED`；缺失**不填补**，须报告 P/F 配对成功率与两亚群覆盖率 |
| (3) 比较两种内型以指导精准围手术期医学 | §6.4 + §1.2 / §1.3a | H1 已降为**假设生成级**（人类 OLV 公开转录组 Go/No-Go = No-Go、两臂六维不可比）；v1.2 主问题为方法学（共定位模型依赖性 + 证据分级）；禁用「验证两种 endotype 可分」「三层闭环互证」；聚类须满足 §5.5 预设 PAC / silhouette / bootstrap ARI 阈值，「得到 ≥2 簇」本身不是证据 |

> **实质差异提示（内容级，非措辞）**：声明把「胸外科单肺通气相关肺损伤」与「ALI/ARDS 发生率」写成可直接观测对象；而 `PROTOCOL.md` v1.1 已判定这两点在 MIMIC-IV 中**分别只能以手术类型替代与 P/F 低氧血症表型替代**实现。若日后执行 Layer 3，论文必须显式披露这层替代与错分风险，**不得按声明原文直书**。

### 15.5 合规承诺与仓库控制的映射（2026-11-09 实测）

| 声明承诺 | 现有控制 | 实测结果 |
|---|---|---|
| 所有分析在认证基础设施进行 | §6.1：DUA 后 BigQuery（首选）/ 本地 PostgreSQL；`central_config.yaml` `mimic_hard_gate: credentialed-active` | **未开通**；Layer 3 `LOCKED`，仓库仅存 SQL 模板与静态 dry-run 校准代码 |
| 不重新分发 PHI / 不作为个人记录发布 | §6.5 只出聚合产物；`no_individual_level_pub: true`；`.gitignore` 排除原始/受限数据 | `git ls-files` 中 MIMIC 相关仅 **6 个文件**（本档案、`config/mimic_itemid_map.tsv`、§6 的 SQL / R / Python 模板），**无个体级数据、无凭据、无渲染后含 billing project 的 SQL** |
| 不上传外部云服务 | `mimic_zero_retention: true`、`no_cloud_llm_on_mimic: true`、`layer3_generated_sql_never_committed: true` | 本会话**未接触任何 MIMIC 记录**；已入库数据均为 deCODE / OpenGWAS / GEO 公共聚合数据；本声明不含 PHI，可安全存入公开复现包 |
| 衍生集命名 `Ext` | `mimic_ext_suffix: "Ext"` | 当前**无任何衍生集** |

**隐私纪律不变**：本档案不写入完整个人邮箱、推荐人姓名、CITI 证书编号或申请附件（§14.4）。

### 15.6 条件式裁决规则（预指定；不预设结论）

| 11-20 核验条件 | 决定 | 动作 |
|---|---|---|
| DUA 已签 + BigQuery 可用 + 两亚群 P/F 覆盖人数足以聚类 | **G2 = Go** | **分析前**先登记 Layer 3 方案；A 稿暂缓投稿，评估三层合并一篇；MIMIC 结果**不得回插为预指定** |
| 拒签 / 延迟 / 覆盖率不足 / G3 聚类不达标 | **G2 = No-Go** | 按 §5.5 降级为公开 CPB/OLV 组学机制对比 + 文献 marker 方向性检验；Layer 3 保持 `LOCKED`；A 稿按降级路径直走 |
| MIMIC 结果在 A 稿投出后才到 | **不得回插** | 只能作为标注 post-hoc 的 revision 分析，或独立第二篇 |
| OpenGWAS JWT 2026-11-20 到期 | 独立维护项 | 本人重签，否则 LD clumping / eQTL 链路中断（与 G2 同日，但不互为条件） |

**裁决落地（2026-11-27，作者批准）**：本表**第 2 行（G2 = No-Go）已具触发条件并已执行**，逐条登记见 §15.12。判定依据为「达标三条件 0/3」（DUA 未签、BigQuery 未开通、两亚群 P/F 覆盖率无法测量），叠加 11-17 credentialing 被拒与 11-20 决定点已过 7 天。**第 1 行（Go）不适用**；**第 3 行（结果晚到不得回插）与第 4 行（JWT 独立维护）继续有效**。

### 15.7 待作者本人执行（本会话未代办）

1. 登录两个状态页核对 credentialing 与 CITI training report 的 Decision（**两条独立审核**）。
2. 核实 reference 姓名与 `suda-edu.cn` 邮箱是否匹配、是否误填本人；若需更正，须作者确认后才代拟邮件。
3. 11-13 满一周仍 Pending → 按 FAQ Q2 请真实推荐人查收 `credentialing@physionet.org`（含垃圾箱）。
4. 若希望 2026-11-05 具备预注册效力 → 提供第三方时间戳凭证（§15.2）。

### 15.8 本轮未做（诚实边界）

未改 `PROTOCOL.md`、A 稿 v1.0 / 补充材料 / 投稿包 / DOCX、`central_config.yaml`、任何 gate 期望值；未重跑任何分析；未改任何 `[A##]` **科学数值**（唯一例外是派生发布计数 `[A74]` 因封版新建第 7 个 annotated tag 由 6→7，由生成器从 `git tag -l` 派生）；未登录 PhysioNet、未发信、未改动申请；未查询任何期刊 IF / JCR / 分区 / 字数；未裁决 G2。**决定：待定，维持不变。**

---

## 15.9 2026-11-11 CITI training 批准邮件登记

**触发**：作者于 2026-11-11（系统时间 GMT+8 19:58）转发 PhysioNet 官方邮件，确认 CITI「Data or Specimens Only Research」training 已 approved。

**原始邮件关键句（逐字保留）**：
> We are pleased to say that your "CITI Data or Specimens Only Research" training was approved. Before accessing protected databases such as MIMIC-III, you will also need to complete the credentialing process. You can submit a new credentialing application or check the status of an existing application at: https://physionet.org/credential-application/

**解释（不预设结论）**：
1. 这是 D2 两条独立审核中的 **training 审核这条**被 PhysioNet APPROVED。§14.2 已记录：credentialing 与 CITI training report 是两条独立审核，且 **training report 也须 approved 后才能签 DUA**。本邮件正是该 training 审核的批准。
2. 邮件明确写「Before accessing protected databases ... you will also need to complete the **credentialing process**」——即 **credentialing 申请本身尚未批准**，仍 Pending。D2 仍为「1/2 已批」，未达「两条独立审核均 approved」的通过条件。
3. 时间：11-06 提交，11-11 收 training 批准（第 6 天），早于 §14.3 预测的 11-13 首周触发点，但 **不改变 11-20 的 G2 决策点 / OpenGWAS JWT 到期点**。

**仍须作者本人执行（不变）**：
- 登录 `https://physionet.org/credential-application/` 查 credentialing 申请的 Decision（仍 Pending 预期）；training 状态可查 `https://physionet.org/settings/training/`。
- §14.4 的 reference 邮箱疑点（`suda-edu.cn` 疑似笔误、可能等于本人备用邮箱、违反 Do-not-list-yourself-as-reference）**依旧未解**；training 批准不触及 reference 环节，该疑点仍需作者登录状态页核实并在必要时更正。
- 11-13 满一周仍 Pending → 按 FAQ Q2 请真实推荐人查收 `credentialing@physionet.org`（含垃圾箱）。
- 11-20 仍未授权 → 按 §5.5 / §15.6 降级，A 稿直走，Layer 3 保持 `LOCKED`。

**诚实边界（本轮未做）**：未登录 PhysioNet、未发信、未改动 credentialing 申请、未重跑任何分析、未改任何 `[A##]` 值或 gate 期望值；仅据作者转发的官方邮件更新本档案状态记录。D1（G2 MIMIC 授权）仍 `LOCKED`——training 批准是必要非充分条件（还需 credentialing 批准 + 签 DUA + BigQuery 可用 + 两亚群 P/F 覆盖率足以聚类）。

---

## 15.10 credentialing 表单「数据使用计划」字段答复模板（2026-11-17）

**触发**：作者在申请表中遇到字段「请详细说明您计划如何使用这些数据，包括您打算使用的具体数据集名称。如果您将使用课程数据，请同时提供课程名称和编号。（最少：20 字）」，需可直接粘贴的答复。

**填写要点（先读）**：

- 本字段与 §3「研究目的声明」是**同一份申请的另一个字段**，措辞须与 §3 已提交文本一致，避免审核官交叉比对时自相矛盾 → 下文以 §3 为基准，仅增补数据集名称、结构化表限定、课程数据声明。
- **数据集名称只写 MIMIC-IV (version 3.1)**；不要写 MIMIC-III（批准邮件里的 MIMIC-III 只是官方举例）。
- **课程数据明确答「不使用」**，因此无需课程名称/编号；若填「使用」会卡在课程编号上，徒增补件往返。
- 明确排除 MIMIC-IV-Note / -ED 与自由文本 —— 与 §6 合规红线一致，也避免被要求另签 DUA。
- 字数（实测）：英文 **139 词** / 中文对照 **213 汉字**，均远超「最少 20 字」。

**英文答复（直接粘贴）**：

> I am an anesthesiologist investigating perioperative acute lung injury (ALI), specifically two mechanistically distinct endotypes: cardiopulmonary bypass-associated ARDS (CPB-ARDS) and one-lung ventilation-associated lung injury in thoracic surgery. The specific dataset I plan to use is MIMIC-IV (version 3.1), and only its structured tables (diagnoses_icd, procedures_icd, labevents, chartevents, and ventilation-derived variables). I will use it to (1) define and extract cardiac-surgery/CPB and thoracic-surgery subcohorts, (2) characterize ALI/ARDS incidence and perioperative risk factors from structured tables, and (3) compare the two endotypes to inform precision perioperative medicine. I will not use MIMIC-IV-Note, MIMIC-IV-ED, MIMIC-III, or any free-text clinical notes, and I will not use any course data (no course name or number applies). All analysis will be performed on credentialed infrastructure; no protected health information will be redistributed, published as individual records, or uploaded to external cloud services.

**中文对照（仅供自查，不建议填入英文表单）**：

> 我是麻醉科医师，研究围术期急性肺损伤（ALI），具体关注两种机制不同的内型：心肺旁路相关 ARDS（CPB-ARDS）与胸外科单肺通气相关肺损伤。我计划使用的具体数据集为 MIMIC-IV（version 3.1），且仅使用其结构化表（diagnoses_icd、procedures_icd、labevents、chartevents 及通气衍生变量）。用途为：(1) 定义并提取心脏手术/CPB 与胸外科亚队列；(2) 用结构化表刻画 ALI/ARDS 发生率与围术期危险因素；(3) 比较两种内型以指导精准围术期医学。我不会使用 MIMIC-IV-Note、MIMIC-IV-ED、MIMIC-III 或任何自由文本临床记录，也不会使用任何课程数据（无课程名称或编号）。所有分析将在认证基础设施上进行；不会重新分发受保护健康信息、不会作为个体记录发布、不会上传至外部云服务。

**措辞张力（诚实披露）**：§3 历史声明写 "one-lung ventilation-associated lung injury"，但 §6 / §15.4 已判定 OLV 是麻醉技术、无 ICD 操作码，MIMIC-IV 只能用胸科肺切除手术类型作替代并声明暴露错分。申请阶段沿用历史措辞保持一致；**日后若执行 Layer 3，论文必须显式披露这层替代与错分，不得按声明原文直书**。

**诚实边界**：本轮未登录 PhysioNet、未代填/提交任何表单、未发信、未改任何 `[A##]` 值或科学结论；仅据作者提供的字段问题起草答复文本。

---

## 15.11 credentialing 申请被拒：ORCID 姓名不匹配（2026-11-17）

**触发**：作者转发 PhysioNet 官方拒信（2026-11-17）——`Your application was not approved`，唯一列明理由：**"The name listed on the ORCID profile does not match the applicant's name."** 并要求 `open a new credentialing application at https://physionet.org/credential-application/`。

### 15.11.1 根因（API 实测，非推测）

| 数据源 | 姓名字符串 | 证据 |
|---|---|---|
| PhysioNet credentialing 申请（按 §2 填报值） | `Yongxin Yang`（英文） | 本档案 §2；CITI PDF §11 亦为小写 `yongxin yang` |
| ORCID 0009-0004-9698-6552 主姓名（given / family） | **永新 / 杨**（中文） | `pub.orcid.org/v3.0/.../person` XML 实测（2026-11-17），`given-names=永新`、`family-name=杨` |
| ORCID credit name | **不存在** | person XML 无 `<credit-name>` |
| ORCID other names（别名） | **空** | `<other-name:other-names path=".../other-names"/>` 空节点 |

→ 中文姓名（ORCID）与英文姓名（申请）**字面完全不同**，PhysioNet 自动身份核验判定不符。CITI 侧因是小写英文 `yongxin yang`、与申请仅差大小写，故 training 审核 11-11 通过（印证 mismatch 只发生在 ORCID 这一路）。

> 顺带修正一处历史表述：档案 §11「CITI 存储姓名为小写 yongxin yang …不影响 PhysioNet 核验」此前只针对 CITI 判断；本次证明 **ORCID 侧姓名不匹配确实会致命**，该结论需按本节更新。

### 15.11.2 官方处理口径（2026-11-17 live 核实）

- 拒信明确：修正后须**新开一份 credentialing application**（不是申诉原申请）。
- PhysioNet 首页公告（2026-06-18）：因人员变动，credentialed access 审核**可能显著延迟**，按收到顺序处理；提高通过率的建议包括「核对申请细节正确」「加机构/教育邮箱作主邮箱」「提醒 reference 及时回复」「交 CITI **report** 而非 certificate」。
- FAQ Q3：加机构邮箱或**链接含机构隶属信息的 ORCID** 有助核验身份、避免延误。
- 参考案例（MIT-LCP eICU-code issue #168，管理员 Tom Pollard）：申请被拒后建议——创建/链接 ORCID、给 ORCID 补机构信息与论文、绑定机构邮箱、提供**有公开档案的推荐人**。

### 15.11.3 修复方案（两条路，均需作者本人执行）

**路线 A（推荐，最快且最稳）：修 ORCID，让姓名与申请一致**
1. 登录 ORCID → Account Settings → Personal information → **Name**，把 given name `永新` / family name `杨` 改为大写英文 **`Yongxin` / `Yang`**（官方规则：given/family/credit name 仅本人可改；ORCID iD 不变，已关联作品不受影响）。
2. 可选但建议：在 **Other names** 增列 `Yongxin Yang` 与 `永新 杨`，覆盖后续任何按别名匹配的核验。
3. ORCID 补机构隶属（已在册：福建省第二人民医院 / 福建中医药大学附属第二人民医院）——FAQ Q3 明确有助核验。
4. 回 PhysioNet 新开 credentialing 申请，姓名填与 ORCID 完全一致的 `Yongxin Yang`；主邮箱尽量用**机构邮箱**（若确实没有，用已验证的常用邮箱并保证及时查收）。

**路线 B（备选）：不改 ORCID，改申请姓名**
- 在 PhysioNet 新申请里把姓名填成与 ORCID 一致的 `Yongxin Yang`... 但 ORCID 主名是**中文**，英文申请无法逐字匹配；除非把申请姓名也填中文「永新 杨」（表单是否接受中文姓名未核实，且可能与 CITI report 的英文名再次冲突）→ **不推荐**，路线 A 更干净。

**两路共同必做**：重开申请前一并复核 §14.4 的 **reference 邮箱疑点**（`suda-edu.cn` 疑似笔误 / 可能误填本人，违反 Do-not-list-yourself-as-reference）——此次拒信虽只列姓名一项，但该疑点未解，重提时若仍在可能成为下一个拒因。**需作者本人登录状态页核实，本会话不代办。**

### 15.11.4 状态更新

- **D2**：由「PENDING（1/2 已批）」→ **credentialing 支路 NOT APPROVED（2026-11-17 拒：ORCID 姓名不匹配），须修正后重开申请**；training 支路仍 APPROVED（11-11）。D2 整体 **NOT APPROVED（可修复）**，**不等于永久拒签**。
- **D1 / G2 MIMIC 授权**：`LOCKED` → 2026-11-27 **裁决为 G2 = No-Go**（详见 §15.12）；11-20 决策点已过且未重新获批，按预指定规则执行降级。Layer 3 保持 `LOCKED`，A 稿不再等待。
- **时间线风险**：官方已公告审核显著延迟。11-17 拒信 + 重提 + 重新排队，**11-20 前获批的现实概率很低**；应把 §15.6 的 No-Go 分支作为**基准情形**准备，而非尾部风险。

### 15.11.5 诚实边界

本轮**未登录 PhysioNet / ORCID、未改任何档案记录、未发信、未重开申请、未重跑分析、未改任何 `[A##]` 值或 gate 期望值**。诊断基于：作者转发的拒信原文 + ORCID 公开 API 实测 + PhysioNet 官方页/FAQ live 核实。修复动作全部需作者本人执行。

### 15.11.6 路线 A 逐步操作清单（作者执行；2026-11-27 已核实 ORCID 界面路径）

**第 1 步：改 ORCID 主姓名（5 分钟）**

1. 登录 `https://orcid.org/signin`。
2. 点右上角自己的名字 → **Account settings**（账户设置）。
3. 在 **Personal information** 区找 **Names**，点右侧铅笔图标编辑。
4. 填：**Given names = `Yongxin`**，**Family name = `Yang`**；如有 "Published name / credit name" 字段，也填 `Yongxin Yang`。→ Save。
5. 目的：让 ORCID 公开显示名从「永新 杨」变为 `Yongxin Yang`，与 PhysioNet 申请的字面完全一致。

**第 2 步：加 Other names（保留中文，防歧义）**

1. 同页 **Other names** → Add。
2. 加两条：`Yongxin Yang` 和 `永新 杨`。
3. **可见性设为 Public 或 Limited**（默认可能为 Private；设私有则外部核验读不到，等于没加）。

**第 3 步：确认机构隶属与邮箱（FAQ Q3：有助核验）**

1. **Employment** 已有「福建省第二人民医院 / 福建中医药大学附属第二人民医院」——检查可见性是否为 **Public**。
2. **Emails**：若有医院/学校邮箱，添加并**完成验证**；把能及时查收的设为 **primary**。

**第 4 步：确认 PhysioNet 侧已同步新姓名**

1. 登录 PhysioNet → Settings → **ORCID** 页面（`https://physionet.org/settings/orcid/`）。
2. 确认页面显示姓名为 `Yongxin Yang`。**若仍显示「永新 杨」** → 断开 ORCID 再重新链接一次（让 PhysioNet 重新拉取）。
3. 此步不可跳过：PhysioNet 若缓存旧姓名，重开申请仍会被同一理由拒。

**第 5 步：重开 credentialing 申请（新申请，非申诉）**

入口：`https://physionet.org/credential-application/`

| 字段 | 填什么 | 来源 |
|---|---|---|
| First / Last name | `Yongxin` / `Yang` | 与 ORCID 完全一致 |
| Email | 与 ORCID primary 一致（优先机构邮箱） | 第 3 步 |
| 研究目的声明 | §3 英文段落，原样粘贴 | 本档案 §3 |
| 数据使用计划字段 | §15.10 英文答复（139 词） | 本档案 §15.10 |
| CITI 报告 | `D:\生信分析\citiCompletionReport_16249084_80783507.pdf` + `..._80783508.pdf` | **Report，不是 Certificate** |
| Reference | 一位**有公开档案**的同事（不是自己、不是学生） | 见下方警告 |

**第 6 步：提交后跟进**

1. 立即提醒 reference 查收 `credentialing@physionet.org` 来信（含垃圾箱）并及时回复——不回则永卡 Pending。
2. 状态页 `https://physionet.org/credential-application/` 是唯一权威状态源，比等邮件可靠。
3. 官方 2026-06-18 公告：审核**显著延迟**，按收到顺序处理，无加急。

> ⚠️ **Reference 警告（§14.4 未解疑点）**：上次申请回执中 reference 邮箱记为 `suda-edu.cn`，疑为 `suda.edu.cn` 笔误、且可能等于作者本人备用邮箱（违反 "Do not list yourself as reference"）。**重开前必须核实该 reference 是谁、邮箱是否正确**，否则本轮可能改完姓名却栽在 reference 上。

> **合规不变**：MIMIC 数据零留存、绝不喂云端 LLM、不发个体级数据、衍生集命名加 `Ext`；Layer 3 仍 `LOCKED`，直到 DUA 签署 + BigQuery 开通。

---

## 15.12 2026-11-27 G2 = No-Go 裁决登记（D1 闭合、D3 随之裁决）

**性质**：这是**按作者 2026-11-09 预指定规则执行的条件式裁决**，不是本轮新增判断。作者于 2026-11-27 明确批准登记（引用语：「把 G2 = No-Go 正式写进档案（§15.6 台账 + ROADMAP + D1 状态），并把 A 稿标记为『解除 MIMIC 等待、按降级路径推进』」）。

### 15.12.1 触发条件核验（`PROTOCOL.md` §5.5 三条达标条件）

| # | 达标条件 | 实测状态（2026-11-27） | 判定 |
|---|---|---|---|
| 1 | DUA 已签 | MIMIC-IV v3.1 页面 DUA 签署入口仅向已通过 credentialing 的用户开放；credentialing 2026-11-17 被拒，故**未签** | ✗ |
| 2 | BigQuery 可用 | 无 DUA → 无 `physionet-data` 访问权；`central_config.yaml` 的 `mimic_hard_gate: credentialed-active` 仍拦阻 | ✗ |
| 3 | 两亚群 P/F 覆盖人数足以聚类 | 无数据访问 → **无法测量**；按 §5.5「不达标 → 降级」的口径，**证据缺失不能当作乐观证据** | ✗ |

**结果：0/3 满足。** 且 §15.6 明确把「拒签 / 延迟 / 覆盖率不足」三种情形一并归入 No-Go；credentialing 于 11-17 被拒、11-20 决定点已过 7 天，两条独立证据同向。

### 15.12.2 裁决与动作

- **D1 = G2 No-Go**（§15.3 台账已同步更新）。
- **D3 随之裁决**：A 稿作 **Layer 1 + Layer 2 两层论文**提交，**不做三层合并**，**不等待 MIMIC**。
- **Layer 3 保持 `LOCKED`**：不开工、不写 MIMIC 结果、不生成任何 Layer 3 产物。
- **claim 降级**：全文（含 cover letter / title page / checklist）**不得声称「临床 endotype 验证」**；MIMIC 线降为「公开 CPB/OLV 组学机制对比 + 文献 marker 方向性检验」，A 稿本身只承载 Layers 1–2 的方法学与证据分级结论。
- **不回插条款生效**：将来若 MIMIC 获批并做出结果，**不得回插本稿**；只能作标注 post-hoc 的 revision，或独立第二篇（§15.6 第 3 行）。

### 15.12.3 本轮落地的文件改动

| 文件 | 改动 |
|---|---|
| `MIMIC-IV_CREDENTIALING.md` | §15.3 D1/D3 台账行改写；§15.6 表下新增「裁决落地」块；§15.11.4 D1 条目改写；新增本节 §15.12 |
| `ROADMAP.md` | 新增 §7.20（裁决登记 + A 稿解除等待） |
| `draft/manuscript/submission/submission_checklist.md` | **B11 → DONE（2026-11-27）** |
| `draft/manuscript/submission/cover_letter.md` | 「Layer 3 仍锁定待 credentialing」→「不在本稿范围、G2 = No-Go 已裁决」；未完成事项 (4) 改为「已于 2026-11-27 解决」 |
| `draft/manuscript/shared-...-plosone_v1.1.md` | 头部新增 **Status update 2026-11-27** 说明块，并从「未完成」清单移除 B11。**由 `config/build_plosone_manuscript.py` 确定性重生成，`diff` 证实正文零改动** |

### 15.12.4 诚实边界

- 本轮**未登录 PhysioNet / ORCID、未提交或撤回任何申请、未发信**。「未签 DUA / BigQuery 未开通」依据的是 **credentialing 未通过这一已知状态 + PhysioNet 访问控制规则**，**不是**本轮登录状态页得到的新观测。
- 第 3 条「覆盖率无法测量」是**证据缺失**，本轮未做任何覆盖率计算；裁决只依赖 §5.5 预指定的降级口径，**未对 MIMIC 数据作任何推断**。
- **本轮未重跑分析、未改任何 `[A##]` 科学数值、未改任何 gate 期望值。**
- **No-Go ≠ 放弃申请**：作者仍可按 §15.11.6 修 ORCID 并重开 credentialing；该线独立推进，只是**不再约束 A 稿投稿时点**。
- A 稿仍 **NOT submittable**：B1/B2/B8/B9/B10/B12/B13/B14 未闭；其中 **B12（OpenGWAS JWT 重签）为独立维护项，不因本次裁决而豁免**。
