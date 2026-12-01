# Editorial review, Round 19 — 铸造 Zenodo 0.9.0，让存档追上 v2.10

**日期**：2026-12-01　**触发**：作者「铸造一版，存档跟 v2.10 对齐」。

## 结论

新版本已铸出并独立核验：**Zenodo 0.9.0，DOI `10.5281/zenodo.24720145`**，concept DOI `10.5281/zenodo.24671639` 未变。归档内稿件为 v2.10（含 PLOS short title）。投稿件升为 **v2.11**，只改 Data availability 一段，使其引用真正装载自己的 0.9.0。

## 执行链

| 步骤 | 结果 |
|---|---|
| 推送 3 个未同步 commit + 元数据 commit | `main` 更新到 `2356734` |
| tag `v0.9.0-zenodo-archive-v2.10` | 已推送，zip 从该 tag 生成 |
| workflow run `46662740028` | **失败**：上传 33 MB 时 `BrokenPipeError`；draft `24720145` 已建立、未发布 |
| workflow run `46663166129` | **成功**：`REUSE_ID=24720145` 复用同一 draft，未产生孤儿版本 |
| 独立 GET `zenodo.org/api/records/24720145` | `published / done / submitted`，version 0.9.0，36,804,102 B，md5 `0913f0475dec6d5fa7a71483b264a933` |

第一次失败后没有盲目重跑，而是从日志取出 draft ID 并走 `reuse_id` 路径——脚本会先删除残留文件再重传。这是本轮唯一一次网络层故障。

## 一个不可忽视的核验缺口

下载 Zenodo 上的 36 MB zip 经本机代理两次超时，未能逐字节比对。替代验证：从 tag 本地 `git archive` 重建，字节数**完全一致**（36,804,102），且归档内确含 `..._submission_v2.10.md` 与带 `**Short title.**` 的 DOCX。但**本地 zip 的 MD5 与 Zenodo 记录不同**（`89033f9a…` vs `0913f047…`），只能归因于 git/zip 工具链差异，不能证明为同一字节流。这是诚实披露的缺口，不是已闭合的验证。

## 为什么还需要 v2.11

存档中的 v2.10 写的是「archived at version 0.8.1」——那是它被冻结时最新的版本，按 lineage 规则是**正确**的历史陈述。但正在投稿的稿件若继续这样写，审稿人解析 DOI 会落到 0.8.1（内含 v2.7），比投稿件旧一代。因此新增 v2.11，仅把 Data availability 指向 0.9.0，并明写「The manuscript inside that archive is version 2.10. This copy differs from it only in this paragraph.」结构性的代差仍存在（存档永远无法包含引用自身 DOI 的那一版），但已从「指向错误版本」变成「明确披露的一行差异」。

## 门禁的结构性修正

铸造后 11 条旧断言立即失败，根因是它们把「当时最新 DOI」硬当「所有稿件的期望 DOI」。这不是回归，而是它们原本就只描述 0.8.1 时代。本轮按 Round 14 建立的 lineage 规则重写：

- 冻结稿 v2.8 / v2.9 / v2.10 的期望 DOI 一律从 `cited_by_manuscript` 映射派生，不再读 deposit 顶层；
- v2.8 的归档事实（DOI / 字节 / MD5 / tag / 版本）从其所属 lineage 条目取，其"上一代"从版本号严格小于它的条目中取——`previous_version` 字段每次铸造都会前移，不能当历史真源；
- r15 的包内 DOI 检查只要求"全部属于 lineage"，当前 DOI 的存在性交给新包检查；cover letter 改读仓库活文档而非 v2.8 归档内的旧副本；
- 新增 5 条 `r19_*`：v2.11 除 Data availability 外与 v2.10 逐字节相同、当前 DOI 恰出现一次、DOCX 含五项归档事实、v2.11 包 18 文件与 README/投稿信一致、lineage 明确标记 v2.11 为引用者。

三个自身错误：`float("0.9.0")` → 三段版本号需用 tuple 比较；patch 脚本只更新了 lineage 却漏写 Gate D 文件（打印了成功却什么也没改）；r19 块插在 r18 之前导致 `V210` 未定义。第三条的修法是在 r19 块内自带路径，而不是调整执行顺序去碰已经稳定的 r18。

## 验证

Gate D **262 PASS / 0 FAIL**；A/B/C/E 全 PASS；MANIFEST 全部重算匹配。四个投稿包（v2.11 与三个归档）各 17/17 校验通过。归档包保留而不是删除——它们是由 tag 定义的、可解析的历史状态。
