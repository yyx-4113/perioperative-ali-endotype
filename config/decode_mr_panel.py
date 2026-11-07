#!/usr/bin/env python3
# decode_mr_panel.py
# ---------------------------------------------------------------------------
# Stage W0-extension: PRE-SPECIFIED, mechanism-driven outcome panel MR.
#
# WHY THIS EXISTS
#   The ARDS outcome (GCST90700332; 716 cases / 4399 at-risk controls, N=5115)
#   has no detectable association signal in any cis region: the coloc ABF sum
#   for the outcome trait equals log(n) under the global null. Consequently
#   NO change of estimator (IVW/Egger/median/PRESSO/prior) can create a signal;
#   the information is simply not in the data. The only legitimate way to
#   obtain an informative (and potentially positive) result is to INCREASE
#   THE INFORMATION, i.e. use a different, larger, mechanistically related
#   outcome - NOT to shop estimators on the same 716 cases.
#
# DESIGN (pre-specified BEFORE results were seen; see PROBE_RESULTS section 13)
#   Instruments : the SAME 19 LD-clumped independent cis leads used for ARDS.
#   Outcomes    : 14 OpenGWAS datasets, split into 4 pre-specified tiers:
#                 DISEASE (5)  - sepsis / pneumonia / critical-care sepsis
#                 CELL    (5)  - neutrophil/monocyte/lymphocyte/WBC/platelet
#                 INFLAMM (2)  - CRP, GlycA
#                 METAB   (2)  - bilirubin (HMOX1 mechanism), ferritin (CD163)
#   All 14 are reported. Nothing is dropped for being null. Multiple-testing
#   correction is applied WITHIN tier (primary = DISEASE, secondary = rest).
#
# CLAIM LEVEL (hard boundary, must be repeated in the manuscript)
#   These are genetic associations of the 9 candidate proteins with SEPSIS /
#   PNEUMONIA / BLOOD-IMMUNE ENDOPHENOTYPES. They are NOT evidence of an effect
#   on ARDS. They support the upstream biology / endotype hypothesis and must
#   never be presented as an ARDS causal result.
#
# INPUTS (local, hashed in MANIFEST)
#   layer1/decode_cis_clumped.tsv        (19 independent leads)
# OUTPUTS
#   layer1/decode_mr_panel_associations.tsv   (raw API rows + harmonisation flags)
#   layer1/decode_mr_panel_estimates.tsv      (gene x outcome primary estimates)
#   layer1/decode_mr_panel_power.tsv          (information comparison vs ARDS)
#
# CREDENTIALS
#   Requires an OpenGWAS JWT. Pass via env OPENGWAS_JWT or --jwt-file.
#   The token is NEVER written to any artifact, repo, or log.
#
# USAGE
#   python3 config/decode_mr_panel.py [--jwt-file D:/Desktop/JWT.txt] [--root .]
# ---------------------------------------------------------------------------
import argparse
import csv
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://api.opengwas.io/api/associations"

# ---- PRE-SPECIFIED PANEL (fixed 2026-11-06, before any results were seen) ----
# id, label, tier, N, ncase, ncontrol, scale
PANEL = [
    ("ieu-b-4980",            "Sepsis",                  "DISEASE", 486484, 11643, 474841, "logOR"),
    ("ieu-b-4976",            "Pneumonia",               "DISEASE", 486484, 22567, 463917, "logOR"),
    ("ieu-b-69",              "Sepsis_2020",             "DISEASE", 462918, 10154, 454764, "logOR"),
    ("ebi-a-GCST90018901",    "Pneumonia_Sakaue",        "DISEASE", 480299, 16887, 463412, "logOR"),
    ("ieu-b-4982",            "Sepsis_critical_care",    "DISEASE", 431365,  1380, 429985, "logOR"),
    ("ieu-b-34",              "Neutrophil_count",        "CELL",    563946,    None, None, "SD"),
    ("ieu-b-31",              "Monocyte_count",          "CELL",    563946,    None, None, "SD"),
    ("ieu-b-32",              "Lymphocyte_count",        "CELL",    563946,    None, None, "SD"),
    ("ieu-b-30",              "White_blood_cell_count",  "CELL",    563946,    None, None, "SD"),
    ("ebi-a-GCST90028999",    "Platelet_count",          "CELL",    600968,    None, None, "SD"),
    ("ebi-a-GCST90018950",    "CRP",                     "INFLAMM", 353466,    None, None, "SD"),
    ("ebi-a-GCST90092821",    "GlycA",                   "INFLAMM", 115082,    None, None, "SD"),
    ("ebi-a-GCST90025973",    "Bilirubin",               "METAB",   436055,    None, None, "SD"),
    ("ieu-b-5115",            "Ferritin",                "METAB",   246139,    None, None, "SD"),
]
# ARDS reference (the original, information-limited outcome)
ARDS_REF = ("GCST90700332", "ARDS_sepsis_associated", "ARDS", 5115, 716, 4399, "logOR")

# MR-PRESSO is not run here (needs >=3 leads + simulation); the panel keeps
# the same 19 leads and uses IVW + per-SNP Wald, matching the ARDS primary.


def log(msg):
    sys.stderr.write(msg + "\n")
    sys.stderr.flush()


def get_jwt(args):
    t = os.environ.get("OPENGWAS_JWT", "").strip()
    if not t and args.jwt_file:
        with open(args.jwt_file, encoding="utf-8") as fh:
            t = fh.read().strip()
    if not t:
        sys.exit("ERROR: OpenGWAS JWT missing. Set OPENGWAS_JWT or --jwt-file.")
    return t


def api_post(jwt, variants, ids, retries=5):
    body = json.dumps({
        "variant": variants, "id": ids,
        "proxies": 0,          # NO LD proxies: honest coverage, no hidden LD
        "r2": 0.8,
        "align_alleles": 0,    # we harmonise ourselves against deCODE alleles
        "palindromes": 0,
        "maf_threshold": 0.3,
    }).encode("utf-8")
    for attempt in range(retries):
        req = urllib.request.Request(
            API, data=body,
            headers={"Authorization": "Bearer " + jwt,
                     "Content-Type": "application/json",
                     "X-Api-Source": "decode_mr_panel/1.0"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                wait = 5 * (attempt + 1)
                log("  429 rate-limited; waiting %ds" % wait)
                time.sleep(wait)
                continue
            raise RuntimeError("API HTTP %d: %s" % (e.code, e.read()[:300]))
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(3)
                continue
            raise RuntimeError("API failed: %s" % e)
    raise RuntimeError("API exhausted retries")


def fetch_all(jwt, rsids):
    """Chunk so that len(variants)*len(ids) <= 60 (API cap 64)."""
    ids = [p[0] for p in PANEL]
    out = []
    vchunks = [rsids[i:i + 6] for i in range(0, len(rsids), 6)]
    ichunks = [ids[i:i + 9] for i in range(0, len(ids), 9)]
    for ci, vc in enumerate(vchunks, 1):
        for cj, ic in enumerate(ichunks, 1):
            rows = api_post(jwt, vc, ic)
            out.extend(rows if isinstance(rows, list) else [])
            log("  chunk %d/%d x %d/%d -> %d rows" %
                (ci, len(vchunks), cj, len(ichunks), len(rows) if isinstance(rows, list) else 0))
            time.sleep(0.4)
    return out


def is_palindromic(a1, a2):
    return (a1, a2) in (("A", "T"), ("T", "A"), ("G", "C"), ("C", "G"))


def harmonise(exp_ea, exp_oa, out_ea, out_nea):
    """Return (sign, reason). sign=+1/-1 flips outcome beta to exp effect allele."""
    if not out_ea or not out_nea:
        return 0, "missing_alleles"
    if is_palindromic(out_ea, out_nea):
        return 0, "palindromic"
    if out_ea == exp_ea and out_nea == exp_oa:
        return 1, "ok"
    if out_ea == exp_oa and out_nea == exp_ea:
        return -1, "ok_flipped"
    return 0, "allele_mismatch"


def norm_sf(z):
    """Two-sided normal survival (P(|Z|>|z|))."""
    return math.erfc(abs(z) / math.sqrt(2))


def gammq(a, x):
    """Regularized upper incomplete gamma Q(a,x); Numerical Recipes."""
    if x < 0 or a <= 0:
        return float("nan")
    if x < a + 1.0:  # series for P, then Q = 1-P
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(500):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-14:
                break
        return 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    # continued fraction
    b, c, d = x + 1.0 - a, 1e300, 1.0 / (x + 1.0 - a)
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-300:
            d = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def chi2_sf(q, df):
    return gammq(df / 2.0, q / 2.0)


def bh_adjust(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [None] * m
    prev = 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        v = min(prev, pvals[i] * m / (rank + 1))
        out[i] = min(1.0, v)
        prev = v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jwt-file", default=None)
    ap.add_argument("--root", default=".")
    args = ap.parse_args()
    root = args.root.rstrip("/\\")
    jwt = get_jwt(args)

    # ---- instruments (unchanged, same 19 leads as the ARDS analysis) ----
    leads = []
    with open(os.path.join(root, "layer1", "decode_cis_clumped.tsv"),
              newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            leads.append(r)
    log("instruments: %d independent leads across %d genes" %
        (len(leads), len({r["gene"] for r in leads})))
    rsids = [r["rsid"] for r in leads]
    by_rsid = {r["rsid"]: r for r in leads}

    log("fetching %d outcomes x %d rsids (proxies=0, self-harmonised)..." %
        (len(PANEL), len(rsids)))
    raw = fetch_all(jwt, rsids)
    log("raw association rows: %d" % len(raw))

    meta = {p[0]: p for p in PANEL}

    # ---- per-SNP harmonisation ----
    assoc_rows = []
    for a in raw:
        exp = by_rsid.get(a.get("rsid", ""))
        if exp is None:
            continue
        sign, reason = harmonise(exp["exp_effectAllele"], exp["exp_otherAllele"],
                                 a.get("ea"), a.get("nea"))
        bx = float(exp["beta_exposure_harmonised"])
        bxs = float(exp["se_exposure"])
        by_raw = float(a["beta"]) if a.get("beta") is not None else float("nan")
        byse = float(a["se"]) if a.get("se") is not None else float("nan")
        by = sign * by_raw if sign else by_raw
        p_out = a.get("p")
        assoc_rows.append(dict(
            gene=exp["gene"], rsid=exp["rsid"], outcome_id=a["id"],
            outcome_label=meta[a["id"]][1], tier=meta[a["id"]][2],
            n=meta[a["id"]][3], ncase=meta[a["id"]][4] or "",
            ncontrol=meta[a["id"]][5] or "", scale=meta[a["id"]][6],
            exp_ea=exp["exp_effectAllele"], exp_oa=exp["exp_otherAllele"],
            out_ea=a.get("ea", ""), out_nea=a.get("nea", ""),
            beta_out_raw=by_raw, beta_out_harmonised=by,
            se_out=byse, eaf_out=a.get("eaf", ""), p_out=p_out,
            beta_exp=bx, se_exp=bxs,
            orientation=sign, harmonised="TRUE" if sign != 0 else "FALSE",
            drop_reason=reason if sign == 0 else "",
            wald_ratio=(by / bx) if (sign and bx != 0 and math.isfinite(by)) else "",
            se_wald=(byse / abs(bx)) if (sign and bx != 0 and math.isfinite(byse)) else "",
        ))
    with open(os.path.join(root, "layer1", "decode_mr_panel_associations.tsv"),
              "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(assoc_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(assoc_rows)

    # ---- method labels derived from the single source of truth -------------
    # 2026-11-07: the historical artifact labelled EVERY row "IVW_fixed", which
    # is imprecise for n_iv==1 (IVW degenerates to a Wald ratio) and misleading
    # for n_iv<mr_min_iv_for_ivw (must be EXPLORATORY_ONLY after the amendment).
    # The generator is fixed here; the historical artifact is NOT re-run because
    # this script requires a live OpenGWAS JWT and re-fetches association data.
    with open(os.path.join(root, "config", "central_config.yaml"), encoding="utf-8") as fh:
        cfg_txt = fh.read()
    mm = re.search(r"^\s*mr_min_iv_for_ivw:\s*(\d+)", cfg_txt, re.M)
    if not mm:
        raise SystemExit("FATAL: cannot parse mr_min_iv_for_ivw from central_config.yaml")
    min_iv = int(mm.group(1))

    # ---- per gene x outcome IVW ----
    est = []
    for gid, lab, tier, N, nc, nct, scale in PANEL:
        for gene in sorted({r["gene"] for r in leads}):
            rows = [r for r in assoc_rows
                    if r["gene"] == gene and r["outcome_id"] == gid
                    and r["harmonised"] == "TRUE"
                    and r["wald_ratio"] != "" and r["se_wald"] != ""
                    and math.isfinite(float(r["se_wald"])) and float(r["se_wald"]) > 0]
            k = len(rows)
            if k == 0:
                est.append(dict(gene=gene, outcome_id=gid, outcome_label=lab, tier=tier,
                                n_iv=0, n=N, ncase=nc or "", scale=scale,
                                b="", se="", p="", Q="", Q_df="", Q_p="",
                                effect="", effect_lo="", effect_hi="",
                                note="NO_HARMONISED_IV"))
                continue
            w = [1.0 / float(r["se_wald"]) ** 2 for r in rows]
            bj = [float(r["wald_ratio"]) for r in rows]
            b = sum(wi * bi for wi, bi in zip(w, bj)) / sum(w)
            se = math.sqrt(1.0 / sum(w))
            z = b / se
            p = norm_sf(z)
            Q = sum(wi * (bi - b) ** 2 for wi, bi in zip(w, bj))
            Qdf = max(k - 1, 1)
            Qp = chi2_sf(Q, Qdf) if k > 1 else float("nan")
            lo, hi = b - 1.96 * se, b + 1.96 * se
            if scale == "logOR":
                eff, elo, ehi = math.exp(b), math.exp(lo), math.exp(hi)
            else:
                eff, elo, ehi = b, lo, hi   # SD units, NOT an odds ratio
            if k == 1:
                method_note = "Wald_ratio (fixed-effect IVW degenerates to single-instrument Wald ratio)"
            elif k < min_iv:
                method_note = ("IVW_fixed_EXPLORATORY_ONLY (n_iv=%d < mr_min_iv_for_ivw=%d)"
                               % (k, min_iv))
            else:
                method_note = "IVW_fixed"
            est.append(dict(gene=gene, outcome_id=gid, outcome_label=lab, tier=tier,
                            n_iv=k, n=N, ncase=nc or "", scale=scale,
                            b="%.6f" % b, se="%.6f" % se, p="%.6g" % p,
                            Q="%.6f" % Q, Q_df=Qdf if k > 1 else "",
                            Q_p="%.6g" % Qp if k > 1 else "",
                            effect="%.6f" % eff, effect_lo="%.6f" % elo,
                            effect_hi="%.6f" % ehi,
                            note=method_note))

    # ---- multiple testing: WITHIN tier, all tests reported ----
    for tier in sorted({e["tier"] for e in est}):
        idx = [i for i, e in enumerate(est) if e["tier"] == tier and e["p"] != ""]
        ps = [float(est[i]["p"]) for i in idx]
        bh = bh_adjust(ps)
        m = len(ps)
        for j, i in enumerate(idx):
            est[i]["p_BH_%s" % tier] = "%.6g" % bh[j]
            est[i]["p_Bonf_%s" % tier] = "%.6g" % min(1.0, ps[j] * m)
    # fill empty correction cells
    allcols = set()
    for e in est:
        allcols.update(e.keys())
    for e in est:
        for c in allcols:
            e.setdefault(c, "")

    with open(os.path.join(root, "layer1", "decode_mr_panel_estimates.tsv"),
              "w", newline="", encoding="utf-8") as fh:
        cols = ["gene", "outcome_id", "outcome_label", "tier", "n_iv", "n", "ncase",
                "scale", "b", "se", "p", "Q", "Q_df", "Q_p", "effect",
                "effect_lo", "effect_hi", "note"] + \
               sorted(c for c in allcols if c.startswith("p_BH_") or c.startswith("p_Bonf_"))
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        w.writerows(est)

    # ---- information comparison (mRnd binary power, same formula as stage W0) ----
    def min_or(K, N, R2, alpha=0.05, power=0.80):
        za = 2.0 * (1.0 - 0.5 * (1.0 + math.erf(
            (0.0) / math.sqrt(2))))  # placeholder, replaced below
        # z for two-sided alpha and one-sided power, via bisection on normal CDF
        def z_of_upper(q):
            lo, hi = 0.0, 10.0
            for _ in range(200):
                mid = (lo + hi) / 2
                if math.erfc(mid / math.sqrt(2)) / 2 > q:
                    lo = mid
                else:
                    hi = mid
            return (lo + hi) / 2
        za = z_of_upper(alpha / 2)
        zb = z_of_upper(1 - power)
        S = (za + zb) ** 2
        b01 = math.sqrt(S * K * (1 - K) / (N * R2 + S))
        t = 1 + b01 / K
        return t * (1 - K) / (1 - t * K)

    with open(os.path.join(root, "layer1", "decode_mr_panel_power.tsv"),
              "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["outcome_id", "outcome_label", "tier", "N", "ncase", "ncontrol",
                    "K", "R2_assumed", "min_OR_mRnd_singleSNP", "vs_ARDS_case_count"])
        for gid, lab, tier, N, nc, nct, scale in [ARDS_REF] + PANEL:
            if nc is None:
                w.writerow([gid, lab, tier, N, "", "", "", "", "",
                            "quantitative: no binary-case bound"])
                continue
            K = nc / N
            for R2 in (0.01, 0.02):
                mo = min_or(K, N, R2)
                w.writerow([gid, lab, tier, N, nc, nct, "%.6f" % K,
                            "%.2f" % R2, "%.4f" % mo,
                            "%.1fx" % (nc / ARDS_REF[4])])

    log("\n=== coverage / harmonisation ===")
    tot = len(leads) * len(PANEL)
    log("expected lead x outcome cells : %d" % tot)
    log("API rows returned             : %d (%.1f%%)" % (len(raw), 100.0 * len(raw) / tot))
    ok = sum(1 for r in assoc_rows if r["harmonised"] == "TRUE")
    log("harmonised cells              : %d (%.1f%%)" % (ok, 100.0 * ok / tot))
    log("\n=== nominal p<0.05 (uncorrected; corrected values in the artifact) ===")
    sig = [e for e in est if e["p"] != "" and float(e["p"]) < 0.05]
    for e in sorted(sig, key=lambda x: float(x["p"])):
        log("  %-8s %-24s n_iv=%s p=%s effect=%s (%.3f-%.3f) %s" %
            (e["gene"], e["outcome_label"], e["n_iv"], e["p"], e["effect"],
             float(e["effect_lo"]), float(e["effect_hi"]), e["scale"]))
    log("  total nominal hits: %d / %d tests" %
        (len(sig), len([e for e in est if e["p"] != ""])))
    log("\nDONE. Outputs in layer1/decode_mr_panel_*.tsv")


if __name__ == "__main__":
    main()
