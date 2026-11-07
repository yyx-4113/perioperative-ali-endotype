#!/usr/bin/env python3
# config/materialize_gate_artifacts.py
# ---------------------------------------------------------------------------
# Purpose
#   Materialise the PROTOCOL section 9 / config/artifact_inventory.tsv canonical
#   Layer-1 artifact NAMES from the W0 deCODE result files that already exist.
#
#   This is a SCHEMA ADAPTATION VIEW, NOT a re-analysis:
#     * No MR / coloc statistic is recomputed, re-fitted, filtered or imputed.
#     * Every numeric cell is copied verbatim from a source artifact, except
#       ci_low/ci_high which are the exact log() transform of the source
#       OR_lo/OR_hi columns (asserted below against b +/- 1.96*se).
#     * Every row carries source_artifact + source_row + transform provenance.
#
#   Why this exists (2026-11-07):
#     Gate C reported layer1/mr_pqtl_ards.tsv and layer1/coloc_eqtl_ards.tsv
#     as "NOT YET PRODUCED" although their scientific content already exists in
#     layer1/decode_mr_primary_summary.tsv / decode_mr_estimates.tsv and
#     layer1/decode_coloc.tsv. gate_b_mr_quality.R hard-codes the canonical
#     names, so leaving the mismatch unresolved means Gate B never runs.
#     We DO NOT edit any gate's logic or thresholds to make it pass; we produce
#     the registered artifacts with a fully traceable mapping instead.
#
# Inputs (read-only)
#   layer1/decode_mr_primary_summary.tsv   8 rows, one primary method per protein
#   layer1/decode_mr_estimates.tsv        18 rows, per-method beta/se/sensitivity
#   layer1/decode_coloc.tsv               8 rows, regional coloc PP.H0..H4
#   config/decode_coloc_abf.R             default priors (parsed, never hardcoded)
#   config/central_config.yaml            mr_min_iv_for_ivw + mr_primary_method_contract
#                                        (parsed, never hardcoded)
#
# Outputs
#   layer1/mr_pqtl_ards.tsv               canonical Gate B/C MR artifact
#   layer1/coloc_eqtl_ards.tsv            canonical Gate B/C coloc artifact
#   gates/gate_b_semantic_audit.tsv       honest audit of things Gate B cannot see
#
# USAGE: python3 config/materialize_gate_artifacts.py [ROOT]
# ---------------------------------------------------------------------------
from __future__ import annotations

import csv
import math
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
L1 = ROOT / "layer1"
CFG = ROOT / "config"
GATES = ROOT / "gates"


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columns, delimiter="\t", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def num(s: str) -> float:
    return float(s) if s not in (None, "", "NA") else float("nan")


def fmt(x: float) -> str:
    return "%.17g" % x


# ---------------------------------------------------------------------------
# 1. Parse authoritative constants (never hardcode gate expectations)
# ---------------------------------------------------------------------------
abf_src = (CFG / "decode_coloc_abf.R").read_text(encoding="utf-8")
m = re.search(r"combine_abf\s*<-\s*function\s*\([^)]*p1\s*=\s*([0-9.eE+-]+)[^)]*?"
              r"p2\s*=\s*([0-9.eE+-]+)[^)]*?p12\s*=\s*([0-9.eE+-]+)", abf_src, re.S)
if not m:
    raise SystemExit("FATAL: cannot parse default priors from config/decode_coloc_abf.R")
PRIORS = "p1=%s;p2=%s;p12=%s" % (m.group(1), m.group(2), m.group(3))

cfg_src = (CFG / "central_config.yaml").read_text(encoding="utf-8")
m2 = re.search(r"^\s*mr_min_iv_for_ivw:\s*(\d+)", cfg_src, re.M)
if not m2:
    raise SystemExit("FATAL: cannot parse mr_min_iv_for_ivw from central_config.yaml")
MIN_IV = int(m2.group(1))

# 2026-11-07: the tightened Gate B no longer carries a hard-coded blacklist.
# The method-family regex and the primary-method contract are read from the
# single source of truth in central_config.yaml.
def cfg_str(key: str) -> str:
    m = re.search(r'^\s*%s:\s*"([^"]*)"' % re.escape(key), cfg_src, re.M)
    if not m:
        raise SystemExit("FATAL: cannot parse %s from central_config.yaml" % key)
    return m.group(1)


CONTRACT = {k: cfg_str(k) for k in (
    "single_iv_method", "multi_iv_method", "exploratory_iv_method",
    "exploratory_iv_role", "exploratory_role_label", "primary_role_label",
    "multi_iv_family_regex")}
FAMILY = [x.strip().lstrip("^") for x in CONTRACT["multi_iv_family_regex"].split("|") if x.strip()]

# ---------------------------------------------------------------------------
# 2. MR view: one row per protein, PRIMARY method, verbatim source cells
# ---------------------------------------------------------------------------
primary = read_tsv(L1 / "decode_mr_primary_summary.tsv")
estimates = read_tsv(L1 / "decode_mr_estimates.tsv")
est_idx = {(r["gene"], r["method"]): (i + 2, r) for i, r in enumerate(estimates)}

mr_rows, checks = [], []
for i, p in enumerate(primary):
    key = (p["gene"], p["method"])
    if key not in est_idx:
        raise SystemExit("FATAL: primary row %s not found in decode_mr_estimates.tsv" % (key,))
    src_row, e = est_idx[key]
    n_iv = int(p["n_iv"])
    # analysis_role is derived from the config contract, never from the data.
    analysis_role = (CONTRACT["primary_role_label"] if n_iv == 1 or n_iv >= MIN_IV
                     else CONTRACT["exploratory_iv_role"])

    beta, se = e["b"], e["se"]
    ci_low, ci_high = fmt(math.log(num(p["OR_lo"]))), fmt(math.log(num(p["OR_hi"])))
    # independent cross-check: log-scale CI must equal b +/- 1.96*se
    lo_exp, hi_exp = num(beta) - 1.96 * num(se), num(beta) + 1.96 * num(se)
    if abs(num(ci_low) - lo_exp) > 1e-9 or abs(num(ci_high) - hi_exp) > 1e-9:
        raise SystemExit("FATAL: CI/SE inconsistency for %s" % p["gene"])
    if abs(math.log(num(p["OR"])) - num(beta)) > 1e-9:
        raise SystemExit("FATAL: beta != log(OR) for %s" % p["gene"])

    mr_rows.append({
        "protein": p["gene"],
        "method": p["method"],
        "n_iv": p["n_iv"],
        "analysis_role": analysis_role,
        "beta": beta,
        "se": se,
        "p": p["p"],
        "ci_low": ci_low,
        "ci_high": ci_high,
        "OR": p["OR"],
        "OR_lo": p["OR_lo"],
        "OR_hi": p["OR_hi"],
        "p_bonferroni": p["p_bonferroni"],
        "p_fdr": p["p_fdr"],
        "q_p": e["Q_p"],
        "egger_int_p": e["egger_intercept_p"],
        "mrpresso_outlier": e["mr_presso_outliers"],
        "source_artifact": "layer1/decode_mr_primary_summary.tsv;layer1/decode_mr_estimates.tsv",
        "source_row": "primary:%d;estimates:%d" % (i + 2, src_row),
        "transform": "verbatim copy; ci_low/ci_high = log(OR_lo/OR_hi), asserted == b +/- 1.96*se; "
                     "analysis_role derived from config mr_primary_method_contract (no numeric cell altered); "
                     "p_bonferroni/p_fdr are HISTORICAL 8-protein family values kept verbatim; "
                     "post-amendment 7-protein family corrections are derived separately in "
                     "layer1/mr_primary_amended_family_correction.tsv",
    })
    checks.append((p["gene"], "CI_SE_consistency", "PASS"))

MR_COLS = ["protein", "method", "n_iv", "analysis_role",
           "beta", "se", "p", "ci_low", "ci_high",
           "OR", "OR_lo", "OR_hi", "p_bonferroni", "p_fdr",
           "q_p", "egger_int_p", "mrpresso_outlier",
           "source_artifact", "source_row", "transform"]

# Gate B required columns must be present and fully populated
for c in ["protein", "n_iv", "beta", "se", "p", "ci_low", "ci_high", "method"]:
    if any(r[c] in ("", "NA") for r in mr_rows):
        raise SystemExit("FATAL: Gate B column %s contains missing values" % c)
for c in ["q_p", "egger_int_p", "mrpresso_outlier"]:
    if c not in MR_COLS:
        raise SystemExit("FATAL: Gate B sensitivity column %s absent" % c)

# ---------------------------------------------------------------------------
# 3. coloc view: PP.H0..H4 with the priors actually used
# ---------------------------------------------------------------------------
coloc = read_tsv(L1 / "decode_coloc.tsv")
cc_rows = []
for i, c in enumerate(coloc):
    pp = [num(c["PP_H%d" % k]) for k in range(5)]
    if abs(sum(pp) - 1.0) > 1e-6:
        raise SystemExit("FATAL: PP.H0..H4 do not sum to 1 for %s" % c["gene"])
    cc_rows.append({
        "protein": c["gene"],
        "n_snp": c["n_snp"],
        "PP.H0": c["PP_H0"], "PP.H1": c["PP_H1"], "PP.H2": c["PP_H2"],
        "PP.H3": c["PP_H3"], "PP.H4": c["PP_H4"],
        "top_snp": c["top_snp"],
        "priors": PRIORS,
        "assay": "pQTL(deCODE) x ARDS-GWAS full cis-regional coloc -- NOT eQTL",
        "source_artifact": "layer1/decode_coloc.tsv",
        "source_row": str(i + 2),
        "transform": "verbatim copy; PP_H* renamed to PP.H*; priors parsed from config/decode_coloc_abf.R",
    })
CC_COLS = ["protein", "n_snp", "PP.H0", "PP.H1", "PP.H2", "PP.H3", "PP.H4",
           "top_snp", "priors", "assay", "source_artifact", "source_row", "transform"]

# ---------------------------------------------------------------------------
# 4. Semantic audit: state of the method contract AFTER the 2026-11-07 amendment
# ---------------------------------------------------------------------------
MULTI_FAMILY = tuple(FAMILY)
audit = []
for r in mr_rows:
    n_iv, method, role = int(r["n_iv"]), r["method"], r["analysis_role"]
    is_multi = any(method.startswith(x) or method == x for x in MULTI_FAMILY)
    # The tightened Gate B detects method FAMILIES by the config regex, so it
    # now sees every multi-IV row. The pre-amendment FAIL proves this.
    gateb_would_flag = is_multi

    if n_iv < MIN_IV and is_multi:
        audit.append({
            "protein": r["protein"], "n_iv": n_iv, "method": method,
            "check": "multi_IV_method_below_min_iv",
            "status": "EXPLORATORY_ONLY" if role == CONTRACT["exploratory_role_label"] else "UNRESOLVED_DEVIATION",
            "detail": "n_iv=%d < mr_min_iv_for_ivw=%d with method %s; the amended protocol "
                      "DEMOTES this row to %s (excluded from the primary inferential family). "
                      "mr_min_iv_for_ivw was NOT lowered. Numeric estimate unchanged."
                      % (n_iv, MIN_IV, method, CONTRACT["exploratory_role_label"]),
            "gate_b_catches": str(gateb_would_flag).upper(),
            "action": "See PROTOCOL_AMENDMENT_2026-11-07.md section 4 and "
                      "config/method_label_errata_20261107.tsv. Report as exploratory only; "
                      "do not quote its family-level FDR as amended primary inference.",
        })
    elif n_iv >= MIN_IV and is_multi:
        audit.append({
            "protein": r["protein"], "n_iv": n_iv, "method": method,
            "check": "primary_method_vs_protocol_4_2_amended",
            "status": "COMPLIANT_POST_AMENDMENT",
            "detail": "n_iv=%d >= %d: %s is the AMENDED primary estimator (2026-11-07). "
                      "The strict single-lead Wald ratio is reported in parallel in "
                      "layer1/mr_primary_method_comparison.tsv; both tracks stay null."
                      % (n_iv, MIN_IV, method),
            "gate_b_catches": str(gateb_would_flag).upper(),
            "action": "Disclose the post-hoc amendment in Methods AND Limitations; "
                      "never write 'pre-specified primary analysis' without both disclosures.",
        })
    else:
        audit.append({
            "protein": r["protein"], "n_iv": n_iv, "method": method,
            "check": "primary_method_vs_protocol_4_2_amended",
            "status": "CONSISTENT",
            "detail": "single-lead Wald ratio, consistent with both the original and amended section 4.2",
            "gate_b_catches": "NOT_APPLICABLE",
            "action": "",
        })

    # PP.H4 threshold from config is 0.70; report, never gate on significance
    c = next((x for x in cc_rows if x["protein"] == r["protein"]), None)
    if c is not None:
        audit.append({
            "protein": r["protein"], "n_iv": n_iv, "method": method,
            "check": "coloc_informativeness", "status": "INDETERMINATE",
            "detail": "PP.H4=%s; ARDS-side sum_lABF ~ log(n) -> global-null-like, "
                      "posterior is prior-driven. NEVER write 'no colocalisation'." % c["PP.H4"],
            "gate_b_catches": "NOT_CHECKED",
            "action": "Keep INDETERMINATE wording in all manuscript text.",
        })

audit.append({
    "protein": "__GATE_B_IMPLEMENTATION__", "n_iv": "", "method": "",
    "check": "gate_b_method_family_detection",
    "status": "RESOLVED_POST_AMENDMENT",
    "detail": "Gate B was rewritten on 2026-11-07: method families detected by regex [%s] "
              "derived from central_config.yaml, and method x n_iv x analysis_role asserted "
              "on EVERY row. With the pre-amendment contract it FAILED and caught all 4 "
              "deviations plus PSME2 (evidence: gates/gate_b_precheck_fail_20261107.txt). "
              "No gate logic was edited to force a pass." % ", ".join(FAMILY),
    "gate_b_catches": "YES (verified by precheck FAIL)",
    "action": "Keep the precheck FAIL artifact in the release; it is the proof of detection.",
})

AUDIT_COLS = ["protein", "n_iv", "method", "check", "status", "detail",
              "gate_b_catches", "action"]

# ---------------------------------------------------------------------------
# 5. Write + console summary
# ---------------------------------------------------------------------------
write_tsv(L1 / "mr_pqtl_ards.tsv", mr_rows, MR_COLS)
write_tsv(L1 / "coloc_eqtl_ards.tsv", cc_rows, CC_COLS)
write_tsv(GATES / "gate_b_semantic_audit.tsv", audit, AUDIT_COLS)

print("materialize_gate_artifacts: MR rows = %d, coloc rows = %d" % (len(mr_rows), len(cc_rows)))
print("  priors (parsed from decode_coloc_abf.R) = %s" % PRIORS)
print("  mr_min_iv_for_ivw (parsed from central_config.yaml) = %d" % MIN_IV)
print("  numeric assertions: %d/%d CI-vs-SE consistency PASS, beta=log(OR) PASS, sum(PP)=1 PASS" %
      (len(checks), len(checks)))
print("  contract: 1->%s, >=%d->%s, 2..%d->%s; roles: %s" %
      (CONTRACT["single_iv_method"], MIN_IV, CONTRACT["multi_iv_method"],
       MIN_IV - 1, CONTRACT["exploratory_iv_method"],
       dict((r["protein"], r["analysis_role"]) for r in mr_rows)))
print("  semantic audit rows = %d; COMPLIANT_POST_AMENDMENT = %d; EXPLORATORY_ONLY = %d; "
      "UNRESOLVED_DEVIATION = %d; GATE_RESOLVED = %d" %
      (len(audit),
       sum(1 for a in audit if a["status"] == "COMPLIANT_POST_AMENDMENT"),
       sum(1 for a in audit if a["status"] == "EXPLORATORY_ONLY"),
       sum(1 for a in audit if a["status"] == "UNRESOLVED_DEVIATION"),
       sum(1 for a in audit if a["status"] == "RESOLVED_POST_AMENDMENT")))
print("  NOTE: filename 'coloc_eqtl_ards.tsv' is retained from the pre-registered inventory,")
print("        but assay column records the TRUTH: pQTL x ARDS, NOT eQTL. Naming debt logged.")
