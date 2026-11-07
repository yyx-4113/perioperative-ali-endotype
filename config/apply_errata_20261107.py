#!/usr/bin/env python3
# config/apply_errata_20261107.py
# ---------------------------------------------------------------------------
# Apply the 2026-11-07 ARDS-GWAS-landscape erratum consistently across the
# whole repository (upstream config -> generated artifacts -> manuscript text).
#
# Background
#   The 2026-11-06 statement "no larger ARDS case-control GWAS exists" was
#   factually wrong. Online verification on 2026-11-07 found Du 2021
#   (GCST012418, PMID 34032881; 1,637 cases / 1,970 controls) in the GWAS
#   Catalog MONDO_0006502 trait page, BUT with NO publicly downloadable full
#   genome-wide summary statistics. The corrected statement is therefore
#   "no DIRECTLY USABLE larger outcome exists". No statistic, threshold or
#   scientific conclusion changes; the trigger stays PENDING.
#
# Discipline
#   * Every replacement is asserted to occur EXACTLY ONCE (fail loudly otherwise).
#   * Originals are backed up outside the repository before this script runs.
#   * A machine-readable errata ledger is written to config/errata_20261107.tsv.
#   * Generated artifacts are NOT hand-edited: rerun
#       python3 config/decode_ards_power_forecast.py
#     after this script to regenerate layer1/decode_ards_reanalysis_readiness.tsv.
#
# USAGE: python3 config/apply_errata_20261107.py [ROOT]
#
# NOTE FOR REPOSITORY-WIDE GREP / AUDIT SCANNERS
#   This file intentionally contains the PRE-ERRATUM sentences verbatim as
#   replacement keys. They are historical quotes, NOT active scientific claims.
#   Exclude config/apply_errata_20261107.py when scanning for the superseded
#   statement; the authoritative current wording is in
#   W0_PROBE_RESULTS section 14.3 and W0_MANUSCRIPT_STATEMENTS A4.3.
# ---------------------------------------------------------------------------
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

R = []  # (file, old, new, reason)


def add(path, old, new, reason):
    R.append((path, old, new, reason))


P = "W0_PROBE_RESULTS_2026-11-06.md"
add(P,
    "### §14.3 ③ 更大 ARDS GWAS：不存在，改为定量触发 + 真参数化重跑链路",
    "### §14.3 ③ 更大 ARDS GWAS：病例数更多者存在但无公开 full summary statistics，改为定量触发 + 真参数化重跑链路\n\n"
    "> **⚠️ ERRATUM 2026-11-07**：本节原标题与结论句「不存在更大的 ARDS GWAS」经在线复核判定为**不准确**，"
    "已按下文修正。修正只涉及研究景观的事实性描述，不改变任何统计数字、阈值或科学结论；`status` 仍为 `PENDING`。",
    "section heading / add erratum banner")
add(P,
    "**在线核实（2026-11-06）**：\n- 最大 ARDS case-control GWAS 仍是 Guillen-Guio 2025 *EBioMedicine*",
    "**在线核实（2026-11-06）+ 2026-11-07 在线复核勘误**：\n"
    "- 公开 **full summary statistics** 的 ARDS case-control GWAS 中，最大的仍是 Guillen-Guio 2025 *EBioMedicine*",
    "qualify 'largest' as publicly usable")
add(P,
    "- → 截至 2026-11-06 **不存在**更大的 ARDS GWAS。不编造数据，改为建立触发阈值与\n"
    "  可一键重跑的链路（`status=PENDING`，见 `config/new_ards_outcome.yaml`）。",
    "- **2026-11-07 在线复核（勘误）**：GWAS Catalog ARDS trait 页（`MONDO_0006502`）共 8 个 study，\n"
    "  其中 **Du 2021 `GCST012418`**（*Intensive Care Med*；PMID 34032881）为\n"
    "  **1,637 cases / 1,970 controls**（EUR 1,250/1,583 + AA 387/387），病例数明显多于 716；\n"
    "  但 Catalog 仅存 3 个 top SNP，原文数据可用性写明 iSPAAR 基因型位于 dbGaP\n"
    "  `phs000631.v1.p1`（受控访问）、MESSI / 非裔队列 \"submission is forthcoming\"，\n"
    "  **full summary statistics 仅 \"available on request to the authors\"**，\n"
    "  不公开、不在 GWAS Catalog / OpenGWAS，无法喂给 7 步链。\n"
    "- 其余已核实项：FinnGen **DF13** `J10_ARDS` 486 例（QC 后 464）、UKB WGS 2025\n"
    "  `GCST90473721` 408 例（K≈0.00089），均更少；Guillen-Guio 2020 `GCST010680` /\n"
    "  Bime 2018 `GCST005805` 274/232 例且不公开 full stats。\n"
    "- 即使取得 Du 2021 的 full stats，仍需单独论证三点：① 表型不同（all-cause ARDS\n"
    "  vs 本项目 sepsis-associated ARDS）；② K≈0.441 与本项目 K=0.1400 的投影不兼容，\n"
    "  2,185 阈值须重算；③ VALID / GenoSEPSIS 与 iSPAAR / MESSI 疑似同源，合并前须查样本重叠。\n"
    "  且 1,637 本身仍 < 2,185。\n"
    "- → **修正后的陈述**：截至 2026-11-07，**存在病例数更多的 ARDS GWAS，但不存在\n"
    "  可直接使用的、有公开全基因组 summary statistics 的更大结局**。不编造数据，\n"
    "  不把 Du 2021 当作可用结局，维持触发阈值与可一键重跑的链路\n"
    "  （`status=PENDING`，见 `config/new_ards_outcome.yaml`）。",
    "replace the false blanket claim with the verified landscape")

Q = "W0_MANUSCRIPT_STATEMENTS_2026-11-06.md"
add(Q,
    "### A4.3 No larger ARDS GWAS exists; a quantitative re-analysis trigger is in place",
    "### A4.3 No directly usable larger ARDS GWAS; a quantitative re-analysis trigger is in place\n\n"
    "> **ERRATUM 2026-11-07.** The original heading and first sentence stated that no larger "
    "ARDS case-control GWAS exists. That statement was inaccurate and is corrected below. "
    "No statistic, threshold or conclusion is changed; the trigger remains `PENDING`.",
    "A4.3 heading + erratum banner")
add(Q,
    "Online verification on 2026-11-06 found no ARDS case-control GWAS larger than\n"
    "Guillen-Guio 2025 (`GCST90700332`; 716 cases / 4,399 at-risk controls).\n"
    "FinnGen R12 `J10_ARDS` has **fewer** cases (431) and a worse minimum detectable OR\n"
    "(1.990 vs 1.895); Suarez-Pajes 2026 is a biomarker-pQTL / whole-exome study, not a\n"
    "larger case-control GWAS. We therefore did **not** substitute a different endpoint\n"
    "or invent data. Using the mRnd binary-outcome formula with instrument strength taken",
    "Online verification on 2026-11-06, **corrected on 2026-11-07**, establishes that\n"
    "Guillen-Guio 2025 (`GCST90700332`; 716 cases / 4,399 at-risk controls) is the\n"
    "largest ARDS case-control GWAS with publicly downloadable full genome-wide summary\n"
    "statistics. A GWAS with more cases **does exist**: Du 2021 (`GCST012418`;\n"
    "*Intensive Care Medicine*; PMID 34032881) reports 1,637 cases / 1,970 controls\n"
    "(1,250/1,583 European; 387/387 African-American). However, the GWAS Catalog holds\n"
    "only three top SNPs for that study; the paper places iSPAAR genotypes in dbGaP\n"
    "`phs000631.v1.p1` (controlled access), states that MESSI / African-American\n"
    "submission is forthcoming, and makes full summary statistics available only on\n"
    "request to the authors. No full summary statistics are publicly downloadable from\n"
    "the GWAS Catalog, OpenGWAS, or any other repository, so Du 2021 cannot be fed into\n"
    "the pre-specified 7-step chain. FinnGen R12 `J10_ARDS` (431 cases), FinnGen DF13\n"
    "(486 cases) and UK Biobank WGS 2025 (`GCST90473721`; 408 cases) are all smaller;\n"
    "Suarez-Pajes 2026 is a biomarker-pQTL / whole-exome study. Even if the Du 2021\n"
    "statistics were obtained, the phenotype (all-cause vs sepsis-associated ARDS),\n"
    "the case fraction (K≈0.441 vs the K=0.1400 projection used here) and possible\n"
    "cohort overlap (VALID / GenoSEPSIS vs iSPAAR / MESSI) would require separate\n"
    "justification, and 1,637 cases is still below the 2,185-case trigger. We\n"
    "therefore did **not** substitute a different endpoint or invent data. Using the\n"
    "mRnd binary-outcome formula with instrument strength taken",
    "A4.3 body: corrected landscape, unchanged numbers")
add(Q,
    '**Never write:** "a larger ARDS GWAS is available", "ARDS conclusions changed", or\n'
    "any claim that the endophenotype associations demonstrate an ARDS effect.",
    '**Never write:** "no larger ARDS GWAS exists" (a larger one exists but is not\n'
    'publicly usable), "a larger ARDS GWAS is available / usable", "ARDS conclusions\n'
    "changed\", or any claim that the endophenotype associations demonstrate an ARDS\n"
    "effect.",
    "A4.3 claim boundaries")
add(Q,
    '   non-UKB cohorts", "a larger ARDS GWAS exists", "ARDS conclusions changed".',
    '   non-UKB cohorts", "no larger ARDS GWAS exists", "a larger ARDS GWAS is publicly usable", "ARDS conclusions changed".',
    "A4.7 prohibited-phrasing list")

Y = "config/new_ards_outcome.yaml"
add(Y,
    "# ARDS GWAS. Verified 2026-11-06: no ARDS GWAS larger than 716 cases exists\n"
    "# (Guillen-Guio 2025 EBioMedicine, GCST90700332). FinnGen R12 J10_ARDS has\n"
    "# 431 cases / 493,301 controls -> FEWER cases, so it does NOT qualify.",
    "# ARDS GWAS. ERRATUM 2026-11-07: a larger GWAS DOES exist (Du 2021,\n"
    "# GCST012418, 1,637 cases / 1,970 controls, PMID 34032881), but its full\n"
    '# genome-wide summary statistics are NOT publicly downloadable (Catalog has\n'
    "# only 3 top SNPs; full stats \"available on request to the authors\"); it also\n"
    "# differs in phenotype, case fraction and possible cohort overlap, and is\n"
    "# still below the 2,185-case trigger. The largest DIRECTLY USABLE outcome\n"
    "# remains Guillen-Guio 2025 (GCST90700332; 716 cases / 4,399 controls).\n"
    "# FinnGen R12 (431) / DF13 (486) and UKB WGS 2025 (408) are all smaller.",
    "trigger header comment")
add(Y,
    "notes: no larger ARDS case-control GWAS verified as of 2026-11-06",
    'notes: "ERRATUM 2026-11-07: Du 2021 GCST012418 has MORE cases (1637) but NO public full summary statistics; largest DIRECTLY USABLE outcome remains GCST90700332 (716 cases). status stays PENDING."',
    "trigger notes field")

C = "config/central_config.yaml"
add(C,
    '    status: "ACTIVE - no larger ARDS case-control GWAS verified as of 2026-11-06"',
    '    status: "ACTIVE - ERRATUM 2026-11-07: a larger ARDS GWAS exists (Du 2021, 1637 cases) but has NO public full summary statistics; largest DIRECTLY USABLE outcome is still GCST90700332 (716 cases)"',
    "central config status")
add(C,
    "online-verified 2026-11-06 - NONE larger than GCST90700332 (716 cases / 4399 at-risk controls)",
    "online-verified 2026-11-06, ERRATUM 2026-11-07 - a LARGER GWAS does exist (Du 2021 GCST012418, 1637 cases / 1970 controls, PMID 34032881) but its full genome-wide summary statistics are NOT public (Catalog has 3 top SNPs only; available on request), so it is NOT directly usable; the largest DIRECTLY USABLE outcome remains GCST90700332 (716 cases / 4399 at-risk controls)",
    "central config 9_three_followups long description")
add(C,
    "or that a larger ARDS GWAS exists.",
    "or that a larger ARDS GWAS is publicly usable.",
    "central config hard-boundary wording")

F = "config/decode_ards_power_forecast.py"
add(F,
    '                          detail="status=%s; no larger ARDS GWAS verified as of 2026-11-06"',
    '                          detail="status=%s; ERRATUM 2026-11-07: Du 2021 GCST012418 (1637 cases) exists but has NO public full summary statistics; no DIRECTLY USABLE larger outcome"',
    "forecast script -> regenerated readiness artifact")

# ---------------------------------------------------------------------------
# Apply with strict single-occurrence assertions
# ---------------------------------------------------------------------------
ledger = []
for path, old, new, reason in R:
    f = ROOT / path
    s = f.read_text(encoding="utf-8")
    n = s.count(old)
    if n != 1:
        raise SystemExit("FATAL: %s -> pattern occurs %d times (expected 1): %.70r" % (path, n, old))
    s2 = s.replace(old, new, 1)
    f.write_text(s2, encoding="utf-8", newline="\n")
    ledger.append({
        "file": path,
        "reason": reason,
        "old_sha256": hashlib.sha256(old.encode("utf-8")).hexdigest()[:16],
        "new_sha256": hashlib.sha256(new.encode("utf-8")).hexdigest()[:16],
        "old_chars": len(old), "new_chars": len(new),
        "status": "APPLIED",
        "erratum_date": "2026-11-07",
    })
    print("APPLIED %-45s %s" % (path, reason))

out = ROOT / "config" / "errata_20261107.tsv"
with out.open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(ledger[0].keys()), delimiter="\t", lineterminator="\n")
    w.writeheader(); w.writerows(ledger)
print("Errata ledger: %s (%d replacements)" % (out, len(ledger)))
print("NEXT: python3 config/decode_ards_power_forecast.py  (regenerates the readiness artifact)")
