#!/usr/bin/env python3
# decode_ards_power_forecast.py
# ---------------------------------------------------------------------------
# Task (3): "wait for a larger ARDS GWAS, then pull all conclusions back to
# the ARDS endpoint". NOT a claim that such a GWAS exists. Deliverables:
#   (a) online-verified inventory of the CURRENTLY LARGEST ARDS GWAS;
#   (b) a quantitative trigger: how many cases are needed before the
#       a-priori mRnd minimum detectable OR drops below 1.5 / 1.3 / 1.2;
#   (c) a parameterised re-analysis readiness check driven by a config file,
#       so that when a new GWAS appears, the whole chain can be re-run
#       without rewriting scripts.
#
# VERIFIED 2026-11-06 (WebSearch, not from memory):
#   * Guillen-Guio et al. 2025 EBioMedicine, DOI 10.1016/j.ebiom.2025.105951,
#     716 sepsis-associated ARDS cases / 4,399 at-risk controls (N=5,115).
#     Currently the LARGEST ARDS case count. Used throughout this project
#     (GCST90700332).
#   * FinnGen R12 J10_ARDS: 431 cases / 493,301 controls (N=493,732),
#     released 2024-11-04. Used by Li 2025 (PMID 41327652) and others.
#     FEWER cases; the huge control set does not compensate (see below).
#   * Suarez-Pajes et al. 2026-01 medRxiv (10.64898/2026.01.14.26344107):
#     209 sepsis patients for biomarker pQTL GWAS + 272 ARDS / 550 controls
#     whole-exome sequencing. NOT a larger case-control GWAS.
#   => As of 2026-11-06 there is NO larger ARDS case-control GWAS.
#
# mRnd binary-outcome power (Brion 2013 / CNSGenomics binary_derivation),
# identical formula to config/decode_power_mrnd_clumped.R:
#   S   = (z_{1-alpha/2} + z_power)^2
#   b01 = sqrt(S*K*(1-K) / (N*R2 + S))
#   t   = 1 + b01/K
#   OR  = t*(1-K)/(1-t*K)          [valid only when t*K < 1]
#
# OUTPUT: layer1/decode_ards_power_forecast.tsv  (scenario x gene)
#         layer1/decode_ards_trigger_thresholds.tsv
#         layer1/decode_ards_reanalysis_readiness.tsv
#
# USAGE: python3 config/decode_ards_power_forecast.py --root <ROOT>
# ---------------------------------------------------------------------------
import argparse
import csv
import gzip
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outcome_registry import get_outcome

ALPHA = 0.05
POWER = 0.80
ZA = 1.959963984540054     # norm.ppf(1 - alpha/2)
ZB = 0.8416212335729143    # norm.ppf(power)
S = (ZA + ZB) ** 2
TARGET_ORS = [1.5, 1.3, 1.2]


def build_scenarios(out):
    """(label, ncase, ncontrol, source, verified); CURRENT comes from config."""
    return [
        ("CURRENT_" + (out["id"] or "configured_GWAS"),
         out["ncase"], out["ncontrol"],
         "%s / %s (from config: %s)" % (out["id"], out["citation"], out["source"]),
         "YES"),
        ("FinnGen_R12_J10_ARDS", 431, 493301,
         "FinnGen R12 2024-11-04; PMID 41327652", "YES"),
        ("HYPOTHETICAL_2000cases", 2000, 12286, "projection only, K held fixed", "NO"),
        ("HYPOTHETICAL_5000cases", 5000, 30714, "projection only, K held fixed", "NO"),
        ("HYPOTHETICAL_10000cases", 10000, 61429, "projection only, K held fixed", "NO"),
        ("HYPOTHETICAL_20000cases", 20000, 122857, "projection only, K held fixed", "NO"),
    ]


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def mrnd_or(ncase, ncontrol, r2):
    """Brion 2013 binary-outcome minimum detectable OR (80% power)."""
    N = ncase + ncontrol
    K = ncase / N
    denom = N * r2 + S
    if denom <= 0 or r2 <= 0:
        return float("nan")
    b01 = math.sqrt(S * K * (1 - K) / denom)
    t = 1.0 + b01 / K
    if t * K >= 1.0:
        return float("nan")
    return t * (1 - K) / (1 - t * K)


def cases_needed(target_or, r2, K):
    """Smallest integer ncase (with K fixed) giving mrnd_or <= target."""
    lo, hi = 100, 5_000_000
    if mrnd_or(int(lo * K / (1 - K)), lo, r2) != mrnd_or(lo, int(lo * (1 - K) / K), r2):
        pass  # (no-op; kept explicit for readability of the bisection below)
    def f(nc):
        nct = nc * (1 - K) / K
        return mrnd_or(nc, nct, r2)
    if not math.isfinite(f(lo)) or f(lo) <= target_or:
        return int(lo)
    if f(hi) > target_or:
        return -1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if f(mid) <= target_or:
            hi = mid
        else:
            lo = mid
    return int(hi)


def read_config(path):
    """Minimal YAML reader for the flat new-outcome config (no PyYAML here)."""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if not line or ":" not in line:
                continue
            k, v = line.split(":", 1)
            v = v.strip().strip('"').strip("'")
            if v.lower() in ("null", "~", ""):
                v = ""
            out[k.strip()] = v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    l1 = os.path.join(a.root, "layer1")
    cfg = os.path.join(a.root, "config", "new_ards_outcome.yaml")

    # ---- ACTIVE outcome from the registry (single source of truth) ----
    out = get_outcome(a.root)
    K_FIXED = out["ncase"] / float(out["ncase"] + out["ncontrol"])
    SCENARIOS = build_scenarios(out)
    log("ACTIVE outcome: %s  ncase=%d ncontrol=%d K=%.4f  source=%s"
        % (out["id"], out["ncase"], out["ncontrol"], K_FIXED, out["source"]))

    # ---- measured instrument strength from the authoritative artifact ----
    genes = []
    with open(os.path.join(l1, "decode_mr_power_mrnd_clumped.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["status"] == "MR_eligible":
                genes.append((r["gene"], float(r["R2_combined"]),
                              float(r["mrnd_OR_combined"])))
    log("MR-eligible genes with measured R2_combined: %d" % len(genes))
    r2_best = max(g[1] for g in genes)
    r2_med = float(np.median([g[1] for g in genes]))
    log("R2_combined: best(ENPP2)=%.6f  median=%.6f" % (r2_best, r2_med))

    # ---- consistency check: reproduce the CURRENT scenario from the formula --
    errs = []
    for g, r2, or_ref in genes:
        v = mrnd_or(out["ncase"], out["ncontrol"], r2)
        errs.append(abs(v - or_ref))
    log("independent formula vs decode_mr_power_mrnd_clumped.tsv: "
        "max abs diff = %.3g" % max(errs))
    if max(errs) > 1e-6:
        log("FATAL: power formula does not reproduce the artifact")
        sys.exit(2)

    # ---- scenario table ----
    rows = []
    for lab, nc, nct, src, verified in SCENARIOS:
        for g, r2, _ in genes:
            rows.append(dict(scenario=lab, ncase=nc, ncontrol=nct,
                             N=nc + nct, K="%.6f" % (nc / (nc + nct)),
                             gene=g, R2_combined="%.8f" % r2,
                             mrnd_min_OR="%.6f" % mrnd_or(nc, nct, r2),
                             source=src, verified=verified))
        rows.append(dict(scenario=lab, ncase=nc, ncontrol=nct, N=nc + nct,
                         K="%.6f" % (nc / (nc + nct)), gene="BEST_ENPP2_R2",
                         R2_combined="%.8f" % r2_best,
                         mrnd_min_OR="%.6f" % mrnd_or(nc, nct, r2_best),
                         source=src, verified=verified))

    # ---- trigger thresholds ----
    trig = []
    for target in TARGET_ORS:
        for tag, r2 in (("BEST_ENPP2", r2_best), ("MEDIAN", r2_med)):
            nc = cases_needed(target, r2, K_FIXED)
            trig.append(dict(target_OR=target, instrument_basis=tag,
                             R2_combined="%.8f" % r2,
                             min_cases_needed=nc,
                             implied_controls_at_K=int(nc * (1 - K_FIXED) / K_FIXED)
                             if nc > 0 else -1,
                             note="K held fixed at %.4f (%d/%d); projection only"
                                  % (K_FIXED, out["ncase"],
                                     out["ncase"] + out["ncontrol"])))

    # ---- re-analysis readiness ----
    c = read_config(cfg)
    status = c.get("status", "CONFIG_MISSING")
    ready = []
    if status.upper() != "READY" or not c.get("path"):
        ready.append(dict(check="new_ards_gwas_available", value="NO",
                          detail="status=%s; ERRATUM 2026-11-07: Du 2021 GCST012418 (1637 cases) exists but has NO public full summary statistics; no DIRECTLY USABLE larger outcome"
                                 % status,
                          action="keep ARDS conclusions as-is; re-run when a GWAS "
                                 "with >= trigger-threshold cases is released"))
    else:
        # Resolve through the SAME registry the analysis scripts use. strict=False
        # lets us REPORT a missing file instead of crashing the readiness check.
        try:
            cand = get_outcome(a.root, strict=False)
            p = cand["path"]
        except Exception as e:
            p = ""
            ready.append(dict(check="registry_resolution", value="FAIL",
                              detail=str(e),
                              action="fix config/new_ards_outcome.yaml"))
        ready.append(dict(check="file_exists",
                          value=str(bool(p) and os.path.exists(p)),
                          detail=p or "unresolved", action=""))
        if p and os.path.exists(p):
            # New GWAS may be plain TSV or .tsv.gz; support both.
            opener = gzip.open if p.lower().endswith(".gz") else open
            with opener(p, "rt") as f:
                hdr = f.readline().rstrip("\n").lower().replace("-", "_").split("\t")
            need = ["rsid", "effect_allele", "other_allele", "beta",
                    "standard_error", "p_value", "effect_allele_frequency"]
            miss = [x for x in need if x not in hdr]
            ready.append(dict(check="required_columns",
                              value="PASS" if not miss else "FAIL",
                              detail="missing=" + ",".join(miss), action=""))
            rs = set()
            if "rsid" in hdr:
                ix = hdr.index("rsid")
                with opener(p, "rt") as f:
                    f.readline()
                    for line in f:
                        q = line.rstrip("\n").split("\t")
                        if len(q) > ix:
                            rs.add(q[ix])
            leads = set()
            with open(os.path.join(l1, "decode_cis_clumped.tsv")) as f:
                for r in csv.DictReader(f, delimiter="\t"):
                    leads.add(r["rsid"])
            ov = len(rs & leads)
            ready.append(dict(check="lead_snp_coverage",
                              value="%d/%d" % (ov, len(leads)),
                              detail="clumped independent leads present in new GWAS",
                              action=""))
    for t in trig:
        ready.append(dict(
            check="trigger_OR_%.1f_%s" % (t["target_OR"], t["instrument_basis"]),
            value="%s cases" % t["min_cases_needed"],
            detail="cases required for 80%% power to detect OR<=%.1f; "
                   "R2_combined=%s; K=%.4f held fixed; projection only"
                   % (t["target_OR"], t["R2_combined"], K_FIXED),
            action="re-run the chain only when a GWAS with >= this many cases "
                   "is released"))
    ready.append(dict(
        check="rerun_command_chain", value="7 steps",
        detail="0) set config/new_ards_outcome.yaml status=READY + path/ncase/ncontrol "
               "(or edit data_ids/active_ards_outcome in central_config.yaml); "
               "1) config/decode_harmonise.py  2) config/decode_ld_clump.py  "
               "3) config/decode_power_mrnd_clumped.R  4) config/decode_mr.R  "
               "5) config/decode_coloc_region.py + decode_coloc_abf.R  "
               "6) config/decode_ards_power_forecast.py  "
               "7) regenerate MANIFEST -> gate E",
        action="config/outcome_registry.py resolves the outcome path for ALL W0 "
               "consumers (decode_harmonise.py, decode_coloc_region.py) and the "
               "power script reads ncase/ncontrol from the same registry; "
               "NO script edits required. Verify the resolved path first with "
               "'python3 config/outcome_registry.py --root <ROOT>'."))

    def dump(name, rws):
        if not rws:
            return
        cols = []
        for r in rws:
            for k in r:
                if k not in cols:
                    cols.append(k)
        with open(os.path.join(l1, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
            w.writeheader()
            w.writerows(rws)
        log("-> %s (%d rows)" % (name, len(rws)))

    dump("decode_ards_power_forecast.tsv", rows)
    dump("decode_ards_trigger_thresholds.tsv", trig)
    dump("decode_ards_reanalysis_readiness.tsv", ready)

    log("\n=== min detectable OR (BEST instrument, ENPP2 R2=%.5f) ===" % r2_best)
    for lab, nc, nct, _, _ in SCENARIOS:
        log("  %-28s cases=%6d controls=%7d  OR=%.4f"
            % (lab, nc, nct, mrnd_or(nc, nct, r2_best)))
    log("\n=== trigger thresholds (cases needed, K=0.14) ===")
    for t in trig:
        log("  OR<=%.1f  %-12s -> %s cases" %
            (t["target_OR"], t["instrument_basis"], t["min_cases_needed"]))


if __name__ == "__main__":
    main()
