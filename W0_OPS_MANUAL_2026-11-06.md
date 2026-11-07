# W0 硬前置操作手册（2026-11-06）

> 用途：回答"核实 OpenGWAS v4 `/gwasinfo` 请求体形状与具体可调用 ID"以及"现代 pQTL 宿主/许可/工具数 W0 探针、授权后 SQL dry-run 校准，这些怎么做"。
> 原则：**只写实测过的结论**。上午因 JWT 过期做不到的三项（形状 / ID / 枚举），已于 **2026-11-06 11:04 用户提供重签 token 后全部实测闭环**（见 §0a、§2.5）；MIMIC 未授权与 pQTL 工具数未测的部分仍明确标 PENDING 并给出可复制命令。
> 关联：`PROTOCOL.md` v1.1 §3.1/§4.1/§8、`REVIEW_PROTOCOL_v1.0_2026-11-06.md` F2/M1–M5、`REVIEW_FIXES_2026-11-06.md`。

---

## 0. 事实基线（2026-11-06；上午 token 过期 → 11:04 重签后实测闭环）

| # | 事项 | 结论 | 证据 | 状态 |
|---|---|---|---|---|
| 1 | `D:/Desktop/JWT.txt` | 上午的 token `exp=2026-10-23T23:46:08Z` **已过期 13.1 天**；**11:04 用户替换为新 token**：`iat=2026-11-06T03:03:52Z`、`exp=2026-11-20T03:03:52Z`（14 天），`GET /user` 返回 **200** | 本地解析 payload（**未回显 token、未写入仓库**）+ 宿主实测 | ✅ 已重签 |
| 2 | 用 token 实测 | 上午 `GET /user`、三种 `POST /gwasinfo`、`GET /gwasinfo` 全部 **401 "Invalid token"**；新 token 下 **`GET /user` 200、`GET /gwasinfo` 200（20.9 MB）、`POST /gwasinfo` 200** | 本机 python urllib 实测 2026-11-06 上午 / 11:05 | ✅ 已闭环 |
| 3 | API 版本 / 认证 | `https://api.opengwas.io/api`，`/status` 返回 `API__VERSION: 4.0.0`；`/status`、`/batches` 无需 token，**其余所有读端点必须 JWT**；header `Authorization: Bearer <token>`；有配额，超限 429 | 官方 `api.opengwas.io/api/` 首页 + 2024 认证公告 | ✅ |
| 4 | **Swagger 权威声明** | `POST /gwasinfo` 的 `id` 是 **query 参数**，`in=query, type=array, collectionFormat=multi` → `POST /gwasinfo?id=A&id=B` | 官方 `https://api.opengwas.io/api/swagger.json`（swagger 2.0），2026-11-06 抓取 | ✅ 有效（但不完整） |
| 5 | **ieugwasr 权威实现** | `gwasinfo(id)` → `httr::POST(body=query, encode='json')` → **JSON body `{"id":["A","B"]}`** | `MRCIEU/ieugwasr` 官方 `R/query.R` 源码，2026-11-06 抓取 | ✅ 有效 |
| 6 | 两者"冲突" | **实测裁决：两种形状都可用**（多 ID 过滤结果字节数一致 947）。Swagger 只是**没声明 body 形式**，并非错误；裸数组 body `["A"]` 返回 **500** | §0a 对照实验 | ✅ 已裁决 |
| 7 | ARDS 结局 GWAS | `GCST90700332` = 716 发现病例 / 4,399 **高危对照**（复制 430/1,398），PMID 41033104，**队列含 UK Biobank（Fig 1/2 明列 UKBB）**，CC0 + FTP 全量统计 | GWAS Catalog 官方页 + PubMed 41033104 摘要/图注 | ✅ |
| 8 | 二手文献误引 | `GCST90085490` 被某预印本当作 deCODE pQTL；**官方页实为 Backman 2021 RA gene-based burden**（PMID 34662886） | GWAS Catalog study page | ⚠️ 已 flag |
| 9 | deCODE pQTL 宿主 | Ferkingstad 2021（Nat Genet 53:1712，4,907 aptamers / 35,559 冰岛人，摘要 **18,084 个 pQTL 关联**）人类入口 `https://www.decode.com/summarydata/`（2021 条目，含 "Summary data (list)" / "Extra annotation (430 MB)" / "Excluded variants (52 MB)" / Read me）；点击下载会跳到 `download.decode.is/form/...` 的 **React SPA 表单**（填姓名/邮箱/机构 + 接受"科学用途、不再分发"条款，浏览器点击，非可 POST 的 HTML 表单），直接 GET 返回 605 字节 app shell；**许可证未在官方页明示**，Read me 含"科学用途、不再分发"条款 | deCODE 官网 + 论文摘要 + 本机实测 | ⚠️ 许可未核实 |
| 10 | UKB-PPP 宿主/许可 | Sun 2023 Nature，2,923 蛋白 / 54,219 人 / **14,287 个 primary 关联**；Synapse `syn51364943`（DOI 10.7303/syn51364943）+ AWS Open Data，许可证 **CC BY**；本机实测：Synapse 网页 403、匿名 S3 ListBucket 403（path-style 与 virtual-host 均是） | AWS Registry of Open Data、AWS Marketplace、ukb-ppp.gwas.eu + 本机实测 | ⚠️ 需注册/换访问方式 |
| 11 | Pietzner 2021 | **不是独立 pQTL 源**：其 Data availability 明确写"复用 Sun 2018 的全量 pQTL 汇统（phpc.cam.ac.uk/ceu/proteins/）"；Fenland 个体数据走 EGA 受控访问 | Nat Metab s42255-021-00478-5 原文 | ✅ 已从候选中剔除 |
| 12 | BigQuery 项目名 | 共享数据项目 = **`physionet-data`**（`mimiciv_hosp` / `mimiciv_icu` / `mimiciv_derived`）；查询须在**自己的 billing project** 下执行；项目名带连字符，表名必须反引号全限定 | MIMIC 官方 `mimic.mit.edu/docs/gettingstarted/cloud/bigquery.html` + `cloud/request.html` | ✅ |
| 13 | dry-run 参数名 | bq CLI `--dry_run`；REST/JobConfiguration `dryRun: true`；Python `QueryJobConfig(dry_run=True, use_query_cache=False)` → `job.total_bytes_processed`；**不执行、不返回行、不消耗查询配额**；行级安全掩码表会返回 0 字节 | Google Cloud 官方文档 | ✅ |

---

## 0a. 有效 JWT 实测结果（2026-11-06 11:05–11:20；本节为最终结论）

### 形状对照实验（`POST /gwasinfo`）

| 请求 | 返回 | 结论 |
|---|---|---|
| JSON body `{"id":["ieu-b-4982","finn-b-J10_ARDS"]}` | **200**，返回 2 条，947 字节 | ✅ `ieugwasr` 形状可用，支持多 ID |
| query `?id=ieu-b-4982&id=finn-b-J10_ARDS`（无 body） | **200**，返回 2 条，947 字节 | ✅ `swagger` 形状可用，支持多 ID |
| query `?id=ieu-b-DOESNOTEXIST` | **200 + `[]`** | ⚠️ 未知 ID 不是 404；**2xx 不等于存在** |
| 无任何参数 | **200**，20,917,306 字节，**以 ID 为键的字典**，50,066 条 | 全量目录；原脚本按数组解析会静默产 0 行（已修） |
| 裸数组 body `["ieu-b-4982"]` | **500 Internal Server Error** | ❌ 禁止使用 |

> 裁决：`ieugwasr` 与 `swagger` **都正确**；`config/opengwas_api_contract.json` 里 `winning_shape: "ieugwasr"` 只是**默认形状**，不是"唯一可用形状"。官方 Swagger 是不完整，不是错误。

### 全量枚举与逐 ID 核实

| 项 | 实测结果 | 产物 |
|---|---|---|
| 全库规模 | **50,066** 个数据集 | `config/opengwas_all_datasets_20261106.tsv` |
| `prot-a-*` | **3,282** 个具体蛋白 ID | `config/opengwas_ids_prot_a.tsv` |
| `eqtl-a-ENSG*` | **19,935** 个基因级 ID | `config/opengwas_ids_eqtl_a_ENSG.tsv` |
| 注册表具体 ID | **2/10** 在 OpenGWAS（其余是前缀 / GWAS Catalog / 外部源，符合预期） | `config/opengwas_catalog_subset_20261106.csv` |
| 逐 ID 核实 | **5/5 全部 200 返回** | `config/gwas_metadata_20261106.csv` |

| ID | 宿主真实元数据（2026-11-06） |
|---|---|
| `finn-b-J10_ARDS` | "Adult respiratory distress syndrome"，**165 病例 / 216,363 对照**，16,380,461 SNP，欧洲，HG19/GRCh37，year 2021 |
| `ieu-b-4982` | **"Sepsis (critical care)"**（trait 从"未核实"确认），**1,380 病例 / 429,985 对照**，12,243,372 SNP，Hamilton F 2021 UK Biobank，HES 二级编码 / regenie v2.2.4 |
| `prot-a-1` | "APOBEC1 complementation factor"，N=3,301，10,534,735 SNP，Sun BB 2018 |
| `eqtl-a-ENSG00000000003` | N=9,188，10,125 SNP，Vosa U 2018 |
| `ieu-a-2` | "Body mass index"，N=339,224，Locke AE 2015（API 阳性对照） |

### 本轮新发现的两个科学数字问题

1. **FinnGen release 错配**：方案旧写"FinnGen R12 `J10_ARDS`，431 病例"，但 R12 官方 endpoint（431 病例 / 493,301 对照，见 PMC12662425 Table 1、Front Pharmacol 2025）**不在 OpenGWAS 全库**；全库扫描只找到 `finn-b-J10_ARDS`（165 病例，早期 release）。→ **二选一**：走 OpenGWAS 就写 165；坚持 R12 就必须从 FinnGen 官方另行下载（未做）。已在 PROTOCOL / ROADMAP / README / config / data_manifest 全文更正。
2. **新的样本重叠**：`ieu-b-4982` 是 UK Biobank 来源，而 `GCST90700332` 含 UKBB → 除 UKB-PPP 外，**脓毒症暴露也须量化重叠**。已写入 config 与 PROTOCOL。

> 另修了 3 个真实代码 bug：① `GET /gwasinfo` 返回 keyed dict 而非数组，原解析器静默产 0 行；② 全量产物改为紧凑 `id/trait/sample_size` + 注册表子集完整元数据，避免 20 MB 入仓；③ 逐 ID 元数据按**返回体自身的 id** 绑定，不按请求位置绑定（避免特征-标签错配），未知 ID 明确写 `NOT_RETURNED` 行并**非零退出**。

---

## 1. JWT 更新（**2026-11-06 11:04 已完成**；本节保留为 token 再次过期时的复现 SOP）

1. 浏览器登录 **https://api.opengwas.io/**（Microsoft / GitHub / 邮箱验证均可）。
2. 账户页生成 token；官方口径：**有效期 14 天**、同一时间**只能有一个有效 token**、可随时 reset。
3. 把 token 存到本机文件（如 `D:/Desktop/JWT.txt`，不要放进项目目录），**只通过环境变量传给脚本**：

```bash
# Git Bash
export OPENGWAS_JWT="$(cat 'D:/Desktop/JWT.txt')"
```

```powershell
# PowerShell
$env:OPENGWAS_JWT = (Get-Content -Raw 'D:/Desktop/JWT.txt').Trim()
```

4. `.gitignore` 已排除 `*JWT*` / `*token*` / `.Renviron` / `.env`。**任何情况下不要把 token 写进仓库、日志、MANIFEST 或对话。**
5. 冒烟验证（不需要猜形状，`GET /gwasinfo` 无参，一次请求）：

```bash
python config/opengwas_verify.py --list-all --prefix prot-a- eqtl-a-ENSG finn-b-J10_ARDS ieu-b-4982
```

**2026-11-06 实跑结果**：HTTP 200、**50,066** 条数据集；`prot-a-` **3,282**、`eqtl-a-ENSG` **19,935**、`finn-b-J10_ARDS` **1**、`ieu-b-4982` **1**。若仍 401，脚本会解析 token 的 `exp` 并明确告诉你是"过期"还是"无效/被 reset/有空白字符"，不会假绿。

> 配额提醒：OpenGWAS 有每用户 allowance，用尽会 429。`--list-all` 只发 1 个请求拿到全量清单，比逐 ID 查询省得多。

---

## 2. `/gwasinfo` 请求体形状 + 具体可调用 ID：怎么做

### 2.1 为什么必须实测

见 §0 第 4–6 行与 §0a：**Swagger 说参数在 query，ieugwasr 说参数在 JSON body**。本项目纪律禁止"从文档抄一个形状就写代码"，所以 `config/opengwas_verify.py` **逐个实测三种形状**。**2026-11-06 实测结论：JSON body 与 query multi 两种形状都返回 200 且正确过滤多个 ID（响应字节数一致 947），裸数组 body 返回 500**。Swagger 是"不完整"（只声明了一种），不是错误。`config/opengwas_api_contract.json` 记录 `accepted_shapes` / `rejected_shapes` 及宿主行为证据。

三种候选：

| 形状名 | 实际请求 |
|---|---|
| `ieugwasr` | `POST /gwasinfo`，JSON body `{"id":["A","B"]}` |
| `swagger` | `POST /gwasinfo?id=A&id=B`（query 数组，无 body） |
| `legacy-list` | `POST /gwasinfo`，JSON body `["A","B"]`（旧脚本默认，已不推荐） |

### 2.2 三步命令（换新 token 后照抄）

```bash
# Step 1 —— 全量枚举，先拿到"确实存在"的真实 ID（1 个请求）
python config/opengwas_verify.py --list-all --prefix prot-a- eqtl-a-ENSG finn-b-J10_ARDS ieu-b-4982
#   -> config/opengwas_all_datasets_YYYYMMDD.tsv   全量清单
#   -> config/opengwas_ids_<prefix>.tsv            每个前缀的具体 ID 清单（解决 prot-a-* / eqtl-a-* 的枚举）

# Step 2 —— 从 Step 1 结果里挑一个确定存在的 ID，用它裁决形状
python config/opengwas_verify.py --probe-contract --probe-id ieu-b-4982
#   -> config/opengwas_api_contract.json   accepted_shapes / rejected_shapes / 宿主行为证据

# Step 3 —— 用默认形状核实注册表具体 ID（外加 3 个可调用性抽检）
python config/opengwas_verify.py --from-registry --ids ieu-a-2 prot-a-1 eqtl-a-ENSG00000000003
#   -> config/gwas_metadata_YYYYMMDD.csv  （Gate A 输入，逐 ID 记录 trait/ncase/ncontrol/样本量等）
```

**以上三步已于 2026-11-06 全部实跑**：Step 2 返回 `Contract: VERIFIED / Accepted shapes: ieugwasr, swagger (default: ieugwasr) / Rejected shapes: legacy-list`；Step 3 返回 `Verification: 5/5 IDs returned`。

判定标准：`opengwas_api_contract.json` 的 `winning_shape` 非 null 且 `status=VERIFIED` 才算形状已核实；**401 / 5xx / 返回体不含请求 ID 一律是 FAILED，不写"通过"**；**未知 ID 返回 `200 + []`，因此 2xx 本身也不算通过**。核实完已据此更新 `config/gwas_id_registry.tsv` 的 `callable / verified_on / evidence`，并复跑 `Rscript gates/gate_a_accession_check.R`。

### 2.3 具体 ID 的最终状态（2026-11-06 实测回填）

| ID | 角色 | 状态 | 宿主实测结论 |
|---|---|---|---|
| `GCST90700332` | 主结局 | ✅ `LOCAL_FILE`，**不是 OpenGWAS ID** | 50,066 全库确认无此记录；走 GWAS Catalog 官方页 + FTP 全量统计（CC0），本地列名映射必填 |
| `finn-b-J10_ARDS` | 敏感性结局 | ✅ `VERIFIED` | `POST /gwasinfo` 200；**165 病例 / 216,363 对照**（早期 FinnGen release）。⚠️ **R12 的 431 病例是另一个 release，不在 OpenGWAS**（见 §0a） |
| `ieu-b-4982` | 暴露修饰 | ✅ `VERIFIED` | trait 确认 **"Sepsis (critical care)"**，1,380 / 429,985；UKBB 来源须量化重叠 |
| `prot-a` / `eqtl-a` | 前缀 | ❌ `NOT_CALLABLE` | 全库确认**不存在**这两个 ID；`extract_exposures('prot-a')` 必然失败 |
| `prot-a-*` | 暴露枚举 | ✅ `ENUMERATED` | **3,282** 个具体 ID，`config/opengwas_ids_prot_a.tsv`；存在性已核，**工具数未测** |
| `eqtl-a-ENSG*` | 共定位枚举 | ✅ `ENUMERATED` | **19,935** 个基因级 ID，`config/opengwas_ids_eqtl_a_ENSG.tsv`；coloc 只需 H1 anchor 的单个 locus |
| `FINNGEN_R12_J10_ARDS_OFFICIAL` | 备选敏感性 | ⚠️ `NOT_IN_OPENGWAS` | 431 / 493,301 属 FinnGen R12 官方；要用须从 FinnGen 直接下载（**未做**） |
| `Olink_IEU_new` | 候选 | ❌ `NO_ID` | 文献链与 50,066 全库均无具体 accession，禁止写作"可用" |

> **上午的 401 是 token 过期，不是这些 ID 不存在**——这一点已被新 token 下的 5/5 返回证实。`config/gwas_id_registry.tsv`、`data_manifest.tsv`、`config/central_config.yaml` 已按上表回填。

### 2.4 不需要 JWT 的替代路径（重要，可绕开 W0 阻塞）

Layer 1 的 MR **并不必须**依赖 OpenGWAS API：

```
暴露侧：deCODE / UKB-PPP 原始 pQTL 汇总统计（见 §3，直接下载）
结局侧：GCST90700332 的 GWAS Catalog FTP 全量统计（CC0，公开）
分析侧：TwoSampleMR::read_exposure_data() / 本地 harmonise + Wald ratio + coloc
```

走这条路时 OpenGWAS JWT 只用于 `eqtl-a-*` 共定位与 FinnGen 敏感性，主分析可以现在就推进（前提是 §3 的 pQTL 下载与工具数探针先完成）。这是本轮复核带来的**实质性方案改进**：把"一个 14 天就过期的 token"从关键路径上移走。

---

## 3. 现代 pQTL 宿主 / 许可 / 工具数 W0 探针：怎么做

### 3.1 台账已落盘

`config/pqtl_source_registry.tsv`（6 行，全部带 `verified_on` + `evidence` + `overlap_with_GCST90700332` + `instrument_count_status` + `gate_a_status`）。三个关键结论：

- **deCODE（Ferkingstad 2021）**：冰岛队列，与含 UKBB 的 ARDS GWAS **重叠风险较低**；下载是 React SPA/**表单门控**（须填姓名/邮箱/机构，**直接 GET 返回 605 字节 app shell**）；下载页条款明示 **"for scientific purposes only"、"will not redistribute"**——可用但**绝不入库、绝不随 MIT 代码分发**；页面本身未给 CC0/CC-BY 许可声明。主文件 `assocvariants.annotated.txt.gz` = **430 MB**。详见 `W0_DECISION_2026-11-06.md` §B。
- **UKB-PPP（Sun 2023）**：数据最丰富（2,923 蛋白 / 14,287 primary 关联）、**CC BY**，但它就是 UK Biobank，而 ARDS GWAS 含 UKBB → **两样本 MR 的样本独立性被破坏**。只能作为"已 flag 的敏感性分析"，或先量化/剔除重叠。
- **Pietzner 2021 已剔除**：不是独立 pQTL 源，只是复用 Sun 2018。`GCST90085490` 已标 `MISATTRIBUTION-WARNING`。

### 3.2 命令（每一步都有产物，不编造数字）

```bash
# (1) 宿主可达性 + 许可文字复核（今天已实跑：9 个 URL，结果在 config/pqtl_probe_report.tsv）
python config/pqtl_probe.py --check-hosts

# (2) 按台账宿主下载一个现代 pQTL 全量汇总统计文件（浏览器/表单/Synapse 注册，按许可条款）
#     deCODE: https://www.decode.com/summarydata/  -> 2021 -> Ferkingstad -> proteomics folder
#     UKB-PPP: https://www.synapse.org/#!Synapse:syn51364943  (需注册) 或 AWS CLI --no-sign-request

# (3) 实测每个蛋白的工具数（p < 5e-8；可给基因 BED 做 cis ±1Mb 过滤）
python config/pqtl_probe.py --count-instruments \
  --source deCODE_Ferkingstad2021 \
  --file data/pqtl/deCODE/proteomics_sumstats.tsv.gz \
  --gene-bed data/annotation/protein_gene_tss.bed --cis-window 1000000 \
  --p-threshold 5e-8
#   -> config/pqtl_instrument_counts.tsv   每蛋白 n_significant_snp / n_cis_significant_snp

# (4) 与结局 GWAS harmonise 后，生成 power probe 的权威输入
python config/pqtl_probe.py --count-instruments \
  --source deCODE_Ferkingstad2021 --file <同上> \
  --outcome-harmonised data/harmonised/exposure_outcome.tsv
#   -> layer1/iv_count_probe.tsv （列：protein snp beta_exposure se_exposure eaf n_exposure beta_outcome se_outcome）

# (5) 算可检测效应量下限（无论方向或显著性都报告）
Rscript layer1/02_power_probe.R
#   -> layer1/mr_power.tsv
```

**没有真实下载文件就绝不会产生工具数**：脚本缺文件/缺列/无 harmonised 结局表时写 `config/pqtl_probe_status.txt` = `INCOMPLETE` 并以非零码退出，`layer1/02_power_probe.R` 随后会 `stop()`。今天的玩具数据冒烟测试产物已删除，仓库里没有任何假的工具数。

### 3.3 Go / No-Go 判据（预注册，不是结果）

| 条件 | Go | No-Go 的处理 |
|---|---|---|
| 至少一个现代源可合法下载且许可允许本项目分析 | ✅ | Layer 1 降为"共享因果背景层"，不产出效力声明 |
| 每蛋白 cis 工具数中位数 ≥1，且 `n_iv≥3` 的蛋白数足以支撑多 IV 敏感性 | ✅ | 主分析只用单 cis **Wald ratio + 共定位**，IVW/Egger/PRESSO 只在可用子集做并报告子集大小 |
| 样本重叠可量化（尤其 UKB-PPP × UKBB） | ✅ | 换 deCODE 作主暴露；UKB-PPP 标注为有重叠风险的敏感性分析 |
| `min_detectable_OR` 落在有临床解释力的范围 | ✅ | 如实报告"该结局 GWAS 不足以检测该量级效应"，不靠措辞找阳性 |

> 这直接落实复核报告 F2：Sun 2018 是 2,995 蛋白 / 1,927 pQTL（平均 <1 工具/蛋白），"IV 多、效力高"已被推翻；现代源是否解决，**必须实测而不能假设**。

---

## 4. MIMIC 授权后 SQL dry-run 校准：怎么做

### 4.1 前置（预计 ~2026-11-20 审核结果）

1. PhysioNet credentialing 通过 → 签 **MIMIC-IV DUA**（当前**未签**，`credentialed-pending`）。
2. PhysioNet 个人页 Settings → Cloud 绑定 Google 账号；到 **MIMIC-IV 项目页 Files → "Request access using Google BigQuery"**（对已签 DUA 的 credentialed 用户即时开通）。
3. 创建/选定**自己的 GCP billing project**（BigQuery 计算计费落在这里），在控制台 `+ ADD DATA → Star a project by name → physionet-data` 固定共享项目。
4. `pip install google-cloud-bigquery`，配好 ADC（`gcloud auth application-default login`）。

### 4.2 五步命令（全链路今天已用示例项目跑通渲染 + 静态检查）

```bash
# (1) 解析 itemid —— 绝不凭记忆写数字。在 BigQuery 里跑模板 step-0 的两条字典查询，
#     把结果填进 config/mimic_itemid_map.tsv，把对应行 status 改成 RESOLVED。
#     (未 RESOLVED 时 render_sql.py 会拒绝启用 P/F 语句。)

# (2) 渲染模板：把 {{PHYSIONET_PROJECT}} / {{BILLING_PROJECT}} / {{EXT_DATASET}} /
#     {{PO2_ITEMIDS}} / {{FIO2_ITEMIDS}} 全部替换为真实值，并按语句拆成单文件
python layer3/render_sql.py --billing-project <你的GCP项目> --ext-dataset mimic_ext_periopali
#     等 itemid 就绪后加 --enable-pf 生成 P/F 表语句

# (3) 静态校准（不需要 GCP）：占位符已解析、表名全限定反引号、无 icustay_id、
#     无带小数点的 ICD LIKE。今天实测 5 个 SQL 文件 / 0 problem。
python layer3/bq_dry_run.py --static-check

# (4) 真正的 dry run：逐语句 QueryJobConfig(dry_run=True, use_query_cache=False)
python layer3/bq_dry_run.py --dry-run --billing-project <你的GCP项目>
#     -> layer3/dryrun_report.tsv  (segment / VALIDATED / total_bytes_processed / error)

# (5) 聚合计数校准（这是唯一会真正执行查询的步骤，只返回 COUNT/INTERSECT 数字）
python layer3/bq_dry_run.py --counts --billing-project <你的GCP项目>
#     -> layer3/cohort_summary.tsv
```

等价的 bq CLI 写法（可交叉验证）：

```bash
bq query --use_legacy_sql=false --dry_run 'SELECT ... FROM `physionet-data.mimiciv_hosp.patients` LIMIT 1'
```

### 4.3 dry-run 只做什么、不做什么

- ✅ 校验 SQL 语法、表/项目权限、预估扫描字节数（`total_bytes_processed`）。
- ❌ **不执行、不返回任何行、不消耗查询配额**；行级安全掩码表会返回 0 字节，所以 0 不能当作"队列为空"。
- ❌ 不能回答"两个亚群各有多少人"——那必须走 `--counts`（只跑聚合，导出的只是数字）。

### 4.4 校准清单（授权后逐项打勾，产物化）

| # | 校准项 | 产物 |
|---|---|---|
| 1 | itemid 从 `d_labitems` / `d_items` 解析，Po2/FiO2/PEEP/潮气量逐条核对；字典里没有的一律标 MISSING，不发明 | `config/mimic_itemid_map.tsv` |
| 2 | ICD-9/ICD-10-PCS 候选码逐个对 `d_icd_procedures.long_title` / `d_icd_diagnoses.long_title` 复核；记录最终码表 | `config/mimic_icd_codebook.tsv`（新增） |
| 3 | 两个 `CREATE OR REPLACE TABLE` 语句 dry-run 全部 `VALIDATED` | `layer3/dryrun_report.tsv` |
| 4 | 两亚群入院数/患者数 + `INTERSECT DISTINCT` 重叠数（不假定天然互斥） | `layer3/cohort_summary.tsv` |
| 5 | P/F 可用覆盖率：每个亚群有可用 P/F 的入院数与缺失比例；缺失只报告不插补 | `layer3/cohort_summary.tsv` |
| 6 | 聚类可行性：任一方样本不足则触发 `PROTOCOL.md §5.5` 的 Go/No-Go，不静默推进 | 决策记录 |

### 4.5 已知不可修复的局限（复核 M4/M5，方案里已写明）

- 肺切除 ≠ 单肺通气：MIMIC 无 OLV 字段，该亚群只能叫 **thoracic lung-resection subcohort**。
- CPB 时长非 MIMIC-IV 常规字段；`procedureevents` 非必填，**缺失 ≠ 未做**，只能用缺失指示 + 可获得的代理变量。
- 无自由文本/影像 → 结局只能是 **基于 P/F 的低氧血症表型**，**不是 Berlin ARDS**。

### 4.6 合规红线

PhysioNet DUA 明确禁止把受控数据发给第三方 LLM / 在线服务（零留存）。本项目：只在 BigQuery / 本地执行；派生表留在自己的 GCP 项目、按 DUA 要求 `Ext` 命名；**不导出任何行级数据、不上传云端 LLM、不发布个体级信息**；`layer3/generated/` 已被 `.gitignore` 排除。

---

## 5. 产物清单与当前状态

| 产物 | 内容 | 今天状态 |
|---|---|---|
| `config/opengwas_verify.py` | 形状探测 + 全量枚举 + 逐 ID 核实 + token 过期诊断 | ✅ 重写并实跑；修了 keyed-dict 解析、按返回 ID 绑定元数据、未知 ID 非零退出 3 个真实 bug |
| `config/opengwas_api_contract.json` | 形状对照 + 宿主行为证据 | ✅ **`VERIFIED` 2026-11-06**：accepted `ieugwasr` + `swagger`，rejected `legacy-list`；含未知 ID / 无参数行为 |
| `config/gwas_id_registry.tsv` | ID 状态台账 | ✅ 已回填 `VERIFIED` / `ENUMERATED` / FinnGen release 错配警示 |
| `config/opengwas_all_datasets_20261106.tsv` | 50,066 条紧凑 ID 目录 | ✅ 已生成 |
| `config/opengwas_catalog_subset_20261106.csv` | 注册表 10 个 ID 的完整宿主元数据（含 `catalog_found=NO`） | ✅ 已生成 |
| `config/opengwas_ids_prot_a.tsv` / `config/opengwas_ids_eqtl_a_ENSG.tsv` | 3,282 / 19,935 个具体 ID | ✅ 已生成 |
| `config/gwas_metadata_20261106.csv` | 5/5 逐 ID POST 核实元数据 | ✅ 已生成（Gate A 输入） |
| `config/pqtl_source_registry.tsv` | 6 条现代/遗留 pQTL 宿主、许可、规模、重叠风险 | ✅ 已核实 |
| `config/pqtl_probe.py` | 宿主可达性 + 真实工具数/cis 计数 + W0 输入构建 | ✅ 冒烟测试通过（玩具产物已删） |
| `config/pqtl_probe_report.tsv` | 9 个 URL 的实测状态 | ✅ 已生成（本地可重生成，gitignore 排除） |
| `config/mimic_itemid_map.tsv` | itemid 模板 | ⏳ 全部 `UNRESOLVED`，等授权 |
| `layer3/01_mimic_extract.sql` | BigQuery 全限定模板 + `@@BEGIN_*@@` 块标记 | ✅ 重写 |
| `layer3/render_sql.py` / `bq_dry_run.py` | 渲染 + 静态检查 + dry-run + 聚合计数 | ✅ 渲染 2 语句/3 查询、静态检查 0 problem |
| `.gitignore` | 排除 token / 缓存 / 渲染 SQL / 原始与受控数据 | ✅ 新建 |

---

## 6. 今天没做完的（不打折清单）

✅ **本轮已闭环（2026-11-06 11:04 用户提供重签 token 后）**：JWT、`/gwasinfo` 形状裁决、50,066 全量枚举、3,282 + 19,935 具体 ID、5/5 逐 ID 宿主元数据、`finn-b-J10_ARDS` 与 `ieu-b-4982` 的 trait/病例数，以及 **FinnGen R12 版本错配的查明**。上午清单里的前两项已不再是阻塞项。

仍未完成（诚实清单）：

1. **现代 pQTL 的每蛋白 cis 工具数未测（FORM-GATED）**：deCODE 入口 `www.decode.com/summarydata/` 的 2021 Ferkingstad 条目，点击下载会跳到 `download.decode.is` 的 **React SPA 表单**（须填姓名/邮箱/机构并勾选"科学用途、不再分发"条款——浏览器点击步骤，非可程序化 POST 的表单）；发布文件含 "Summary data (list)"（GWAS 汇总统计，cis 计数所需）、"Extra annotation (430 MB)"（蛋白/坐标注释）、"Excluded variants (52 MB)"。UKB-PPP 约 2 TB 沙箱排除。实测须用户先在浏览器走完表单取文件 → 见 `W0_DECISION_2026-11-06.md` §B.2；另提供 OpenGWAS `prot-a`（Sun 2018）回退路由（B.3，**已实测完成**，证伪"多工具"假设，仅 1/19 候选有 cis IV）。
2. **FinnGen release 决策已做（默认方案 A）**：详见 `W0_DECISION_2026-11-06.md` §A → 默认走 OpenGWAS `finn-b-J10_ARDS`（165 病例，已实测可调用）；仅当确需多 266 病例 power 才下载 R12（431），并显式标注"非 OpenGWAS"。
3. **样本重叠未量化**：UKB-PPP 与 `ieu-b-4982` 都是 UKBB 来源，而 `GCST90700332` 含 UKBB；须在 MR 执行前量化或作敏感性标注。
4. **MIMIC DUA 未签、BigQuery 未开通**，因此真实 dry-run 与聚合计数**今天无法执行**；只做了渲染与静态校准。
5. 仓库仍未 `git init` / 推送 `yyx-4113`，无 Zenodo DOI；Layer 1/2/3 脚本仍是骨架，**尚无任何统计数字**。
   > **⚠️ 本节为 2026-11-06 11:04 的状态快照，已部分过期（保留原貌以便审计）。** 当日后续已完成 deCODE 下载、每蛋白 cis 工具数实测、LD clumping / Excluded variants / harmonisation / mRnd 效力、实际 MR + coloc、机制驱动 panel、SuSiE 多信号拆解、非 UKB 复制与 ARDS 重跑预案，现有大量统计数字，见 `W0_PROBE_RESULTS_2026-11-06.md` §11–§14。截至本轮收尾，MANIFEST 113 行 113/113 校验通过、gate E PASS，但**仓库仍未 git-init / 打 tag、无 Zenodo DOI** —— 这一点依然成立，故仍不得声称 "reproducible via MANIFEST"。

> 顺序建议：**§3 下载与工具数探针 → power 探针**（JWT / 形状 / ID 三步已完成）；MIMIC 授权后并行做 §4。Gate C 是分析完整性门，不要求阳性，也不会因为今天这些 PENDING 项而"通过"。
