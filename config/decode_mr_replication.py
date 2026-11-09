#!/usr/bin/env python3
# decode_mr_replication.py
# ---------------------------------------------------------------------------
# Technical replication of the outcome-panel MR using INDEPENDENT STUDIES for
# the same traits (different consortia / imputation / QC pipelines).
#
# HONESTY NOTE (must be repeated in the manuscript):
#   Most of these GWAS include UK Biobank participants, so the replication
#   cohorts OVERLAP with the discovery GWAS. This is a TECHNICAL / analytical
#   replication, NOT an independent-sample replication. It tests robustness
#   to study-specific genotyping, imputation and phenotype definitions; it
#   does NOT provide the same strength of evidence as a truly independent
#   cohort.
#
# DESIGN
#   * All 8 genes are tested against all 8 replication outcomes (64 tests).
#     ALL results are reported - we do NOT report only the ones that replicate.
#   * Replication targets are the 12 nominal (p<0.05) findings from the
#     exploratory panel that have a same-trait counterpart here. Targets were
#     fixed from the DISCOVERY analysis before this script was run.
#   * Same 19 clumped leads, same proxies=0 / self-harmonisation as discovery.
#
# OUTPUT: layer1/decode_mr_replication.tsv
# ---------------------------------------------------------------------------
import argparse
import csv
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("dmp", os.path.join(HERE, "decode_mr_panel.py"))
dmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dmp)

REPL = [
    ("ieu-b-35",           "CRP_repl",             "INFLAMM", 204402, "SD"),
    ("ebi-a-GCST90002374", "WBC_repl",             "CELL",    562243, "SD"),
    ("ebi-a-GCST90002351", "Neutrophil_repl",      "CELL",    519288, "SD"),
    ("ebi-a-GCST90002357", "Platelet_repl",        "CELL",    542827, "SD"),
    ("ebi-a-GCST90002316", "Lymphocyte_repl",      "CELL",    524923, "SD"),
    ("ieu-a-1050",         "Ferritin_repl",        "METAB",   23986,  "SD"),
    ("ebi-a-GCST90018973", "Bilirubin_repl",       "METAB",   342829, "SD"),
    ("met-d-GlycA",        "GlycA_repl",           "INFLAMM", 115078, "SD"),
]

# Discovery counterpart for each replication dataset, used to DETECT DUPLICATE
# SOURCES. OpenGWAS contains several accessions that are byte-identical
# re-uploads of the same summary statistics; treating those as "replication"
# would be circular. Verified empirically 2026-11-06 (identical beta/se).
SOURCE_PAIRS = {
    "ieu-b-35":           "ebi-a-GCST90018950",  # CRP
    "ebi-a-GCST90002374": "ieu-b-30",            # WBC
    "ebi-a-GCST90002351": "ieu-b-34",            # neutrophil
    "ebi-a-GCST90002357": "ebi-a-GCST90028999",  # platelet
    "ebi-a-GCST90002316": "ieu-b-32",            # lymphocyte
    "ieu-a-1050":         "ieu-b-5115",          # ferritin
    "ebi-a-GCST90018973": "ebi-a-GCST90025973",  # bilirubin
    "met-d-GlycA":        "ebi-a-GCST90092821",  # GlycA
}

# discovery nominal hit -> replication trait (fixed BEFORE running replication)
TARGETS = {
    ("ENPP2", "CRP_repl"), ("ENPP2", "Platelet_repl"),
    ("ENPP2", "GlycA_repl"), ("ENPP2", "WBC_repl"),
    ("CXCL8", "WBC_repl"), ("CXCL8", "Neutrophil_repl"),
    ("HMOX1", "Ferritin_repl"), ("TLR2", "Ferritin_repl"),
    ("MMP9", "Lymphocyte_repl"), ("MMP9", "WBC_repl"),
    ("MMP9", "Neutrophil_repl"), ("TXNDC5", "Lymphocyte_repl"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jwt-file", default=None)
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    root = a.root.rstrip("/\\")
    L1 = os.path.join(root, "layer1")
    jwt = dmp.get_jwt(a)

    leads = list(csv.DictReader(open(os.path.join(L1, "decode_cis_clumped.tsv")),
                                delimiter="\t"))
    rsids = [r["rsid"] for r in leads]
    meta = {p[0]: p for p in REPL}
    sys.stderr.write("replication: %d outcomes x %d rsids\n" % (len(REPL), len(rsids)))

    # custom fetch (REPL panel, not dmp.PANEL)
    out = []
    ids = [p[0] for p in REPL]
    for i in range(0, len(rsids), 6):
        for j in range(0, len(ids), 9):
            rows = dmp.api_post(jwt, rsids[i:i + 6], ids[j:j + 9])
            out.extend(rows if isinstance(rows, list) else [])
    sys.stderr.write("raw association rows: %d\n" % len(out))

    by_rsid = {r["rsid"]: r for r in leads}
    assoc = {}
    src_rows = []                       # (repl_id, rsid, harmonised beta, se)
    for x in out:
        e = by_rsid.get(x.get("rsid", ""))
        if e is None:
            continue
        sign, reason = dmp.harmonise(e["exp_effectAllele"], e["exp_otherAllele"],
                                     x.get("ea"), x.get("nea"))
        if sign == 0:
            continue
        try:
            bx = float(e["beta_exposure_harmonised"])
            bo = sign * float(x["beta"]); se = float(x["se"])
        except (ValueError, TypeError, KeyError):
            continue
        if not math.isfinite(bo) or not math.isfinite(se) or se <= 0 or bx == 0:
            continue
        assoc.setdefault((e["gene"], x["id"]), []).append((bo / bx, se / abs(bx)))
        src_rows.append((x["id"], e["rsid"], bo, se))

    # ---- source-duplication check against the DISCOVERY associations ----
    disc = {}
    for r in csv.DictReader(open(os.path.join(L1, "decode_mr_panel_associations.tsv")),
                            delimiter="\t"):
        if r["harmonised"] == "TRUE" and r["beta_out_harmonised"]:
            disc[(r["outcome_id"], r["rsid"])] = (float(r["beta_out_harmonised"]),
                                                  float(r["se_out"]))
    src_stat = {}
    for rid, rs, bo, se in src_rows:
        did = SOURCE_PAIRS.get(rid)
        if did is None:
            continue
        st = src_stat.setdefault(rid, {"n": 0, "same": 0})
        d = disc.get((did, rs))
        if d is None:
            continue
        st["n"] += 1
        if abs(d[0] - bo) < 1e-9 and abs(d[1] - se) < 1e-9:
            st["same"] += 1
    for rid, st in src_stat.items():
        pct = 100.0 * st["same"] / st["n"] if st["n"] else 0.0
        st["pct"] = pct
        st["status"] = ("DUPLICATE_SOURCE_NOT_A_REPLICATION" if pct >= 95
                        else "DISTINCT_SOURCE_TECHNICAL_REPLICATION" if st["n"] >= 3
                        else "TOO_FEW_OVERLAPPING_SNPS")
        sys.stderr.write("  source check %-22s n=%2d identical=%5.1f%% -> %s\n" %
                         (rid, st["n"], pct, st["status"]))

    rows = []
    for gid, lab, tier, N, scale in REPL:
        for gene in sorted({r["gene"] for r in leads}):
            v = assoc.get((gene, gid), [])
            st = src_stat.get(gid, {})
            rec = dict(gene=gene, outcome_id=gid, outcome_label=lab, tier=tier,
                       n=N, n_iv=len(v),
                       discovery_id=SOURCE_PAIRS.get(gid, ""),
                       source_overlap_snps=st.get("n", 0),
                       source_identical_pct="%.1f" % st.get("pct", 0.0),
                       source_status=st.get("status", "UNKNOWN"),
                       replication_target="YES" if (gene, lab) in TARGETS else "NO")
            if not v:
                rec.update(b="", se="", p="", effect="", effect_lo="", effect_hi="",
                           Q="", Q_p="", verdict="NO_IV")
            else:
                w = [1 / s ** 2 for _, s in v]
                b = sum(wi * bi for wi, (bi, _) in zip(w, v)) / sum(w)
                se = math.sqrt(1 / sum(w))
                p = dmp.norm_sf(b / se)
                Q = sum(wi * (bi - b) ** 2 for wi, (bi, _) in zip(w, v))
                Qp = dmp.chi2_sf(Q, max(len(v) - 1, 1)) if len(v) > 1 else float("nan")
                rec.update(b="%.6f" % b, se="%.6f" % se, p="%.6g" % p,
                           effect="%.6f" % b,
                           effect_lo="%.6f" % (b - 1.96 * se),
                           effect_hi="%.6f" % (b + 1.96 * se),
                           Q="%.6f" % Q, Q_p="%.6g" % Qp if len(v) > 1 else "",
                           verdict=(
                               "DUPLICATE_SOURCE_NOT_A_REPLICATION"
                               if rec["source_status"].startswith("DUPLICATE")
                               else "REPLICATED_nominal_independent_source" if p < 0.05
                               else "NOT_replicated"))
            rows.append(rec)

    # BH across all 64 replication tests
    tested = [r for r in rows if r["p"] != ""]
    ps = [float(r["p"]) for r in tested]
    order = sorted(range(len(tested)), key=lambda i: ps[i])
    bh = [None] * len(tested); prev = 1.0
    for rank in range(len(tested) - 1, -1, -1):
        i = order[rank]; v = min(prev, ps[i] * 64 / (rank + 1))
        bh[i] = min(1.0, v); prev = v
    # BUGFIX 2026-11-09 (ROADMAP section 7.10): bh[] is indexed by the ORIGINAL
    # row position (`bh[i]` above), NOT by rank. The previous code wrote
    # `bh[j]` with `j` enumerating `order`, which scrambled the corrected
    # p-values across 40/55 tested rows (earlier documents mis-stated 41/55)
    # and produced a spurious
    # "min BH(64) = 0.208, no FDR survival" in downstream documents.
    # Iterate over original positions so each row receives its own q.
    for i in range(len(tested)):
        tested[i]["p_BH64"] = "%.6g" % bh[i]
    for r in rows:
        r.setdefault("p_BH64", "")

    with open(os.path.join(L1, "decode_mr_replication.tsv"), "w",
              newline="", encoding="utf-8") as f:
        cols = ["gene", "outcome_label", "outcome_id", "discovery_id", "tier", "n", "n_iv",
                "replication_target", "source_overlap_snps", "source_identical_pct",
                "source_status", "b", "se", "p", "p_BH64", "effect",
                "effect_lo", "effect_hi", "Q", "Q_p", "verdict"]
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

    tg = [r for r in rows if r["replication_target"] == "YES"]
    valid = [r for r in tg if not r["source_status"].startswith("DUPLICATE")]
    rep = [r for r in valid if r["p"] != "" and float(r["p"]) < 0.05]
    print("=== targets=%d | distinct-source targets=%d | nominal replications=%d ===" %
          (len(tg), len(valid), len(rep)))
    for r in sorted(tg, key=lambda x: float(x["p"]) if x["p"] else 9):
        print("  %-7s %-18s n_iv=%s p=%-11s BH64=%-10s %-38s %s" %
              (r["gene"], r["outcome_label"], r["n_iv"], r["p"] or "NA",
               r["p_BH64"] or "NA", r["source_status"][:38], r["verdict"]))
    print("\nALL 64 tests written to layer1/decode_mr_replication.tsv (no cherry-picking).")


if __name__ == "__main__":
    main()
