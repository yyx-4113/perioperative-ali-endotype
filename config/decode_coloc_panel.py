#!/usr/bin/env python3
# decode_coloc_panel.py
# ---------------------------------------------------------------------------
# Stage W0-extension: colocalisation on LARGE, mechanism-related outcomes.
#
# WHY
#   On ARDS (716 cases) the outcome-side ABF sum equals log(n) under the
#   global null -> there is NO association signal, so coloc is INDETERMINATE
#   (PP.H4 prior-driven, 1e-4..0.99 across priors) and no estimator change can
#   fix it. To obtain a decidable (and potentially positive) answer we must
#   increase the information: use large blood/immune/metabolic endophenotypes
#   where the outcome side DOES carry signal.
#
# PAIRS below are fixed by EXTERNAL BIOLOGICAL KNOWLEDGE (documented in
# W0_PROBE_RESULTS section 13 with literature), not by p-values from this
# dataset. IMPORTANT DISCLOSURE: the pair list was finalised after the
# exploratory 14x8 MR panel had been computed, therefore ALL results here are
# HYPOTHESIS-GENERATING, not confirmatory, and the manuscript must say so.
#
# MATH: verbatim coloc.abf (chr1swallace/coloc R/claudia.R + private.R),
#       previously cross-validated against an independent Python recomputation
#       (max abs diff 3.33e-16). Natural-log ABF; trait-specific sd.prior;
#       logsum/logdiff enumeration; p1=p2=1e-4, p12=1e-5.
#       lABF depends on beta^2/V only -> allele ORIENTATION does not change
#       H0..H4; we still QC palindromes / invalid values / EAF discordance.
#
# INPUTS
#   layer1/decode_coloc_regions.tsv  (deCODE exposure regional beta/varbeta)
# OUTPUTS
#   layer1/decode_coloc_panel_regions.tsv       (per-SNP, auditable)
#   layer1/decode_coloc_panel.tsv               (PP.H0..H4 per pair)
#   layer1/decode_coloc_panel_sensitivity.tsv   (27 prior grids per pair)
#   layer1/decode_coloc_panel_diagnostics.tsv   (outcome-side signal QC)
#
# CREDENTIALS: env OPENGWAS_JWT or --jwt-file; token never written to artifacts.
# USAGE: python3 config/decode_coloc_panel.py [--jwt-file ...] [--root .]
# ---------------------------------------------------------------------------
import argparse
import csv
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

API = "https://api.opengwas.io/api/associations"

# ---- PRE-SPECIFIED (gene, outcome_id, label, outcome_kind) ----
# kind "cc" -> sd.prior 0.2 ; "quant" -> sd.prior 0.15*sdY (sdY=1)
PAIRS = [
    ("HMOX1", "ebi-a-GCST90025973", "Bilirubin",              "quant"),
    ("HMOX1", "ieu-b-5115",         "Ferritin",               "quant"),
    ("CXCL8", "ieu-b-34",           "Neutrophil_count",       "quant"),
    ("MMP9",  "ieu-b-34",           "Neutrophil_count",       "quant"),
    ("ENPP2", "ebi-a-GCST90018950", "CRP",                    "quant"),
    ("ENPP2", "ebi-a-GCST90028999", "Platelet_count",         "quant"),
    ("CD163", "ieu-b-31",           "Monocyte_count",         "quant"),
    ("PSME2", "ieu-b-4982",         "Sepsis_critical_care",   "cc"),
]
# Rationale (external, pre-data): HMOX1 degrades haem -> bilirubin + iron;
# CXCL8/IL-8 is the canonical neutrophil chemoattractant; MMP9 is stored in
# neutrophil granules; ENPP2/autotaxin produces LPA (platelet activation) and
# tracks systemic inflammation; CD163 is a monocyte/macrophage scavenger
# receptor; PSME2 (immunoproteasome) is tested against critical-care sepsis.


def log(m):
    sys.stderr.write(m + "\n")
    sys.stderr.flush()


def get_jwt(args):
    t = os.environ.get("OPENGWAS_JWT", "").strip()
    if not t and args.jwt_file:
        t = open(args.jwt_file, encoding="utf-8").read().strip()
    if not t:
        sys.exit("ERROR: OpenGWAS JWT missing (env OPENGWAS_JWT or --jwt-file)")
    return t


def api_post(jwt, variants, ids, retries=8):
    body = json.dumps({"variant": variants, "id": ids, "proxies": 0,
                       "align_alleles": 0, "palindromes": 0,
                       "maf_threshold": 0.3}).encode("utf-8")
    for a in range(retries):
        req = urllib.request.Request(
            API, data=body,
            headers={"Authorization": "Bearer " + jwt,
                     "Content-Type": "application/json",
                     "X-Api-Source": "decode_coloc_panel/1.0"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and a < retries - 1:
                ra = e.headers.get("Retry-After")
                wait = min(int(ra), 120) if ra and ra.isdigit() else 15 * (a + 1)
                wait = max(wait, 5)
                log("    429; waiting %ds (allowance reset)" % wait)
                time.sleep(wait)
                continue
            raise RuntimeError("HTTP %d: %s" % (e.code, e.read()[:200]))
        except Exception as e:
            if a < retries - 1:
                time.sleep(3)
                continue
            raise RuntimeError("API: %s" % e)
    raise RuntimeError("API retries exhausted")


def fetch_region(jwt, rsids, oid, workers=6):
    """64 variants x 1 id per request; parallel HTTP (API round-trip bound)."""
    chunks = [rsids[i:i + 64] for i in range(0, len(rsids), 64)]
    out, done = [], 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(api_post, jwt, c, [oid]): i for i, c in enumerate(chunks)}
        for fu in as_completed(futs):
            rows = fu.result()
            out.extend(rows if isinstance(rows, list) else [])
            done += 1
            if done % 20 == 0 or done == len(chunks):
                log("    %3d/%3d chunks; %d assoc rows" % (done, len(chunks), len(out)))
    return out


# ---- verbatim coloc.abf math ----
def logsum(v):
    if not v:
        return float("-inf")
    m = max(v)
    return m + math.log(sum(math.exp(x - m) for x in v))


def logdiff(x, y):
    if y >= x:
        return float("-inf")
    m = x
    return m + math.log(1.0 - math.exp(y - m))


def abf(beta, V, sdprior):
    z = beta / math.sqrt(V)
    r = sdprior ** 2 / (sdprior ** 2 + V)
    return 0.5 * (math.log(1 - r) + r * z * z)


def coloc(l1, l2, p1=1e-4, p2=1e-4, p12=1e-5):
    ls = [a + b for a, b in zip(l1, l2)]
    H = [0.0,
         math.log(p1) + logsum(l1),
         math.log(p2) + logsum(l2),
         math.log(p1) + math.log(p2) + logdiff(logsum(l1) + logsum(l2), logsum(ls)),
         math.log(p12) + logsum(ls)]
    d = logsum(H)
    return [math.exp(h - d) for h in H], H


def pal(a, b):
    return (a, b) in (("A", "T"), ("T", "A"), ("G", "C"), ("C", "G"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jwt-file", default=None)
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = args.root.rstrip("/\\")
    jwt = get_jwt(args)
    L1 = os.path.join(root, "layer1")

    regions = {}
    with open(os.path.join(L1, "decode_coloc_regions.tsv"),
              newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            regions.setdefault(r["gene"], {})[r["rsid"]] = r
    log("region SNP sets: " + ", ".join("%s=%d" % (g, len(v)) for g, v in regions.items()))

    # cache API calls by outcome id (several genes share an outcome)
    def dump(name, rows, cols=None):
        if not rows:
            return
        cols = cols or list(rows[0].keys())
        with open(os.path.join(L1, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", extrasaction="ignore")
            w.writeheader(); w.writerows(rows)

    assoc_cache, region_rows, results, diagnostics, sens = {}, [], [], [], []
    for gene, oid, label, kind in PAIRS:
        log("\n=== %s x %s (%s) ===" % (gene, label, kind))
        # fetch only this gene's rsids for this outcome
        rsids = sorted(regions.get(gene, {}))
        if not rsids:
            log("    SKIP: no region SNPs")
            continue
        raw = fetch_region(jwt, rsids, oid)
        byrs = {}
        for a in raw:
            byrs.setdefault(a.get("rsid", ""), a)
        log("    API returned %d assoc rows for %d queried rsids (%.1f%%)" %
            (len(raw), len(rsids), 100.0 * len(raw) / len(rsids)))

        l1, l2, kept = [], [], []
        n_pal = n_bad = 0
        for rs, ex in regions[gene].items():
            a = byrs.get(rs)
            if a is None:
                continue
            ea, nea = a.get("ea", ""), a.get("nea", "")
            if pal(ea, nea):
                n_pal += 1
                continue
            try:
                be = float(ex["beta_exp"]); ve = float(ex["varbeta_exp"])
                bo = float(a["beta"]);      vo = float(a["se"]) ** 2
                e1 = float(ex["eaf"]);      e2 = float(a.get("eaf") or "nan")
            except (ValueError, TypeError, KeyError):
                n_bad += 1
                continue
            if ve <= 0 or vo <= 0 or not all(map(math.isfinite, (be, ve, bo, vo))):
                n_bad += 1
                continue
            sd2 = 0.2 if kind == "cc" else 0.15
            x1 = abf(be, ve, 0.15)
            x2 = abf(bo, vo, sd2)
            l1.append(x1); l2.append(x2)
            edisc = min(abs(e1 - e2), abs(e1 - (1 - e2))) if math.isfinite(e2) else float("nan")
            kept.append((gene, label, oid, rs, ex["pos_hg38"], be, ve, bo, vo,
                         ea, nea, e1, e2, x1, x2))
            region_rows.append(dict(gene=gene, outcome_label=label, outcome_id=oid,
                                    rsid=rs, pos_hg38=ex["pos_hg38"],
                                    beta_exp="%.8g" % be, varbeta_exp="%.8g" % ve,
                                    beta_out="%.8g" % bo, varbeta_out="%.8g" % vo,
                                    out_ea=ea, out_nea=nea, eaf_exp="%.6g" % e1,
                                    eaf_out="%.6g" % e2, eaf_discordance="%.6g" % edisc,
                                    lABF_exp="%.8g" % x1, lABF_out="%.8g" % x2))
        log("    QC: palindromic=%d invalid=%d ; kept %d SNPs" % (n_pal, n_bad, len(l1)))
        if len(l1) < 10:
            log("    SKIP coloc: <10 SNPs")
            continue

        pp, H = coloc(l1, l2)
        top = max(range(len(l1)), key=lambda i: l1[i] + l2[i])
        diagnostics.append(dict(
            gene=gene, outcome_label=label, outcome_id=oid, n_snp=len(l1),
            sum_lABF_exp="%.3f" % logsum(l1), max_lABF_exp="%.3f" % max(l1),
            sum_lABF_out="%.3f" % logsum(l2), max_lABF_out="%.3f" % max(l2),
            log_n="%.3f" % math.log(len(l1)),
            outcome_ABF_excess="%.3f" % (logsum(l2) - math.log(len(l1))),
            top_snp=kept[top][3], top_snp_lABF_out="%.3f" % l2[top],
            outcome_signal="PRESENT" if (logsum(l2) - math.log(len(l1))) > 3 else "ABSENT/WEAK"))
        results.append(dict(gene=gene, outcome_label=label, outcome_id=oid,
                            kind=kind, n_snp=len(l1),
                            PP_H0="%.6g" % pp[0], PP_H1="%.6g" % pp[1],
                            PP_H2="%.6g" % pp[2], PP_H3="%.6g" % pp[3],
                            PP_H4="%.6g" % pp[4],
                            H0="%.4f" % H[0], H1="%.4f" % H[1], H2="%.4f" % H[2],
                            H3="%.4f" % H[3], H4="%.4f" % H[4],
                            top_snp=kept[top][3]))
        for p1v in (1e-5, 1e-4, 1e-3):
            for p2v in (1e-5, 1e-4, 1e-3):
                for p12v in (1e-6, 1e-5, 1e-4):
                    q, _ = coloc(l1, l2, p1v, p2v, p12v)
                    sens.append(dict(gene=gene, outcome_label=label, outcome_id=oid,
                                     p1=p1v, p2=p2v, p12=p12v,
                                     PP_H4="%.6g" % q[4], PP_H3="%.6g" % q[3]))
        log("    PP.H4=%.4g  PP.H3=%.4g  outcome_ABF_excess=%.2f  top=%s" %
            (pp[4], pp[3], logsum(l2) - math.log(len(l1)), kept[top][3]))
        # incremental flush: every completed pair is immediately auditable
        dump("decode_coloc_panel_regions.tsv", region_rows)
        dump("decode_coloc_panel.tsv", results)
        dump("decode_coloc_panel_sensitivity.tsv", sens)
        dump("decode_coloc_panel_diagnostics.tsv", diagnostics)

    log("\n=== writing artifacts (final) ===")
    log("  -> decode_coloc_panel_regions.tsv (%d rows)" % len(region_rows))
    dump("decode_coloc_panel.tsv", results)
    dump("decode_coloc_panel_sensitivity.tsv", sens)
    dump("decode_coloc_panel_diagnostics.tsv", diagnostics)

    log("\n=== SUMMARY (default priors p1=p2=1e-4, p12=1e-5) ===")
    for r in results:
        d = next(x for x in diagnostics if x["gene"] == r["gene"] and x["outcome_id"] == r["outcome_id"])
        log("  %-7s %-23s n=%5d  PP.H4=%-10s outcome_signal=%s" %
            (r["gene"], r["outcome_label"], r["n_snp"], r["PP_H4"], d["outcome_signal"]))
    log("DONE.")


if __name__ == "__main__":
    main()
