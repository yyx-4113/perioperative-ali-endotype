# GitHub 复现包发布操作手册（中文）

> 适用项目：`perioperative-ali-endotype`（围术期 ALI 对比 endotype，单作者 Yongxin Yang）
> 账号：`yyx-4113`（科研 GitHub 账号；勿用 `yongxinyang` 课程作业账号）
> 原则：**MANIFEST 必须被 git 跟踪**，才可声称"可经 MANIFEST 校验复现"；版本 tag 须包含全部 `_R*` 产物。

---

## 1. 初始化仓库（首次）

```bash
cd perioperative-ali-endotype
git init
git branch -M main
git remote add origin git@github.com:yyx-4113/perioperative-ali-endotype.git
git add -A
git commit -m "init: ROADMAP + PROTOCOL + credentialing dossier + repo skeleton"
git push -u origin main
```

## 2. 日常提交纪律

- 每个子任务完成即提交，commit message 用动词开头（add / fix / refactor / docs）。
- 不提交任何 MIMIC 数据、CSV、衍生集（仅提交代码、文档、MANIFEST）。
- `data_manifest.tsv` 与 `MANIFEST` 必须提交（gate 依赖）。
- **MANIFEST 只能用 `bash scripts/make_manifest.sh` 生成**（无星号 `hash  file` 格式）；本地与 `.github/workflows/release.yml` 共用同一脚本，CI 会比对 committed 副本并独立执行 `sha256sum -c MANIFEST`。禁止手写或另起一套生成逻辑。
- 提交前跑 `Rscript gates/gate_e_repro.R` 独立重算 SHA-256；仓库尚未创建时它会明确提示"MANIFEST 未被 git 跟踪、不得声称可复现"。

## 3. 打版本 tag（分析里程碑）

```bash
git tag -a v0.1.0-analysis -m "Layer1/2 first-pass analysis artifacts"
git push origin v0.1.0-analysis
```

> ⚠️ tag 前确认：本 tag 包含的 `_R*` 产物齐全；MANIFEST 已重新生成并 commit；无硬编码 gate 期望值（gate 须从产物动态生成）。

## 4. Zenodo 归档（投稿前）

1. Zenodo 连 GitHub：`https://zenodo.org/account/settings/github/` 授权 `yyx-4113`。
2. 打开仓库 → GitHub 标签下选对应 tag → 发布；自动生成 DOI。
3. 将 Zenodo DOI 写入稿件 Data Availability 与 `CITATION.cff` 的 `identifiers`。
4. 稿件数据可用性声明写**实名仓库 URL + 版本 tag + MANIFEST 校验和**，禁止 "available on request"。

## 5. Gate 期望值纪律（关键）

- `gates/*.R` 的期望值**必须派生自产物文件**（如读 `layer1/*.json` 动态生成期望串），**禁止硬编码**旧/假定数字。
- 修任何上游 bug 后，跑全下游 gate + 全文（正文/补充/cover letter/图注）一致性扫描，旧数字可能藏在锚点之外的文本。

## 6. 审核纪律（沿用）

投稿判定前必做三步：(a) 逐行读关键脚本核对实现与描述一致；(b) 核对稿件声明与 git tag / Zenodo 实际状态相符；(c) 独立重算至少一处关键统计量。
