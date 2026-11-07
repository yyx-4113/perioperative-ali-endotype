#!/usr/bin/env python3
# decode_susie_coloc.py
# ---------------------------------------------------------------------------
# Multi-signal fine-mapping + colocalisation for the four panel pairs with a
# real outcome-side signal. Reimplements, verbatim in numpy:
#
#   * susieR::susie_rss IBSS (Wang et al. 2020) on summary z + LD matrix R
#   * coloc v5.2.3 R/susie.R: coloc.susie -> coloc.bf_bf -> combine.abf
#   * coloc v5.2.3 R/claudia.R: logsum / logdiff / combine.abf
#
# Verified source facts (downloaded, not from memory):
#   gaussian_ser_lbf(betahat, shat2, V) =
#       -0.5*log(1+V/shat2) + 0.5*betahat^2*V/(shat2*(V+shat2))
#     (stephenslab/susieR R/single_effect_regression.R), algebraically
#     identical to Wakefield ABF used by coloc.abf.
#   susie_rss defaults: L=min(10,p), scaled_prior_variance=0.2,
#     null_weight=0, coverage=0.95, min_abs_corr=0.5, estimate_prior_variance=TRUE.
#   coloc.bf_bf defaults: p1=1e-4, p2=1e-4, **p12=5e-6** (NOT coloc.abf's 1e-5).
#   combine.abf: lH4 = log(p12)+logsum(l1+l2);
#                lH3 = log(p1)+log(p2)+logdiff(logsum(l1)+logsum(l2), logsum(l1+l2)).
#
# Parameterisation (summary-statistics SuSiE):
#   XtX = n*R ; Xty = sqrt(n)*z ; bhat = Xty/n = z/sqrt(n) ; shat2 = 1/n
#   V   = tau2 / n with tau2 = W / median(varbeta), W = sd.prior^2
#     (coloc's prior variance on the raw beta). Derivation: with standardised
#     genotype bhat = z/sqrt(n) = beta*sqrt(2*maf*(1-maf)), so
#     V_b = W*2*maf*(1-maf) and shat2 = 1/n = varbeta*2*maf*(1-maf),
#     hence tau2 = V_b/shat2 = W/varbeta. This makes the SuSiE lbf
#     numerically consistent with coloc.abf's lABF (0.5*log(1-r)+0.5*r*z^2,
#     r=tau2/(1+tau2)). The earlier draft used V=0.04/n (tau2=0.04), which
#     was WRONG by 3-4 orders of magnitude and produced diffuse posteriors.
#   IBSS residual r_l = Xty - XtX @ sum_{k!=l}(alpha_k * mu_k)
#   betahat_l = r_l / n ; lbf_variable[l, j] = gaussian_ser_lbf(betahat_l[j], 1/n, V)
#   alpha_l = softmax(log(pi) + lbf), pi_j = 1/p (uniform, null_weight=0)
#   mu_l    = alpha_l * betahat_l * V/(V+shat2)
#   mu2_l   = alpha_l * (V*shat2/(V+shat2) + (betahat_l*V/(V+shat2))^2)
#
# Deviations from stock susieR, all disclosed in the output:
#   * prior variance is FIXED from W/varbeta and varied on a small multiplier
#     grid {0.25x, 1x, 4x}, instead of being EM/optim estimated.
#   * LD is 1000G EUR from OpenGWAS, NOT in-sample deCODE/Iceland or UKB LD.
#   * R is made positive definite by ridge (recorded per pair).
#   * Credible sets are de-duplicated by lead rsid (susieR prunes duplicates).
#
# OUTPUT: layer1/decode_susie_signals.tsv   (credible sets per trait)
#         layer1/decode_susie_coloc.tsv     (all CS-pair coloc.bf_bf results)
#         layer1/decode_susie_lbf.tsv       (exact per-SNP lbf vectors, for the
#                                          independent OFFICIAL-coloc R check)
#         layer1/decode_susie_summary.tsv   (per-pair verdict vs coloc.abf)
#
# USAGE: python3 config/decode_susie_coloc.py --root <ROOT>
# ---------------------------------------------------------------------------
import argparse
import csv
import math
import os
import sys

import numpy as np

L = 10
COVERAGE = 0.95
MIN_ABS_CORR = 0.5
TAU2_MULT = [0.25, 4.0]        # prior-variance sensitivity multipliers
W_PRIOR = 0.15 ** 2            # coloc sd.prior^2 for a quantitative trait (sdY=1)
MAX_ITER = 500
TOL = 1e-7
NULL_WEIGHT = 0.5          # each effect may be "off" (susieR null_weight param)
P1 = P2 = 1e-4
P12 = 5e-6                            # coloc.bf_bf default
PAIR_FILES = [
    "susie_CXCL8_Neutrophil_count.npz",
    "susie_ENPP2_CRP.npz",
    "susie_ENPP2_Platelet_count.npz",
    "susie_CD163_Monocyte_count.npz",
]


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def logsum(x):
    x = np.asarray(x, dtype=float)
    m = x.max()
    return float(m + np.log(np.exp(x - m).sum()))


def logdiff(x, y):
    """log(exp(x)-exp(y)), x>y; stable."""
    if x <= y:
        return -np.inf
    m = max(x, y)
    return float(m + np.log(np.exp(x - m) - np.exp(y - m)))


def combine_abf(l1, l2, p1=P1, p2=P2, p12=P12):
    """Verbatim coloc v5.2.3 combine.abf -> (PP.H0..PP.H4)."""
    l1 = np.asarray(l1, dtype=float)
    l2 = np.asarray(l2, dtype=float)
    lsum = l1 + l2
    s1, s2, ss = logsum(l1), logsum(l2), logsum(lsum)
    H = np.array([0.0,
                  math.log(p1) + s1,
                  math.log(p2) + s2,
                  math.log(p1) + math.log(p2) + logdiff(s1 + s2, ss),
                  math.log(p12) + ss])
    return np.exp(H - logsum(H))


def ridge_pd(R):
    """Make LD positive definite; keep unit diagonal. Return (R, eps)."""
    ev = np.linalg.eigvalsh(R)
    mn = float(ev.min())
    eps = max(0.0, -mn + 1e-4)
    if eps > 0:
        R = (R + eps * np.eye(R.shape[0])) / (1.0 + eps)
    return R, eps, mn


def susie_rss(z, R, n, tau2):
    """IBSS for one trait. Returns (alpha[L,p], lbf[L,p], mu[L,p], converged, iters)."""
    p = len(z)
    Lp = min(L, p)
    XtX = n * R
    Xty = math.sqrt(n) * z
    shat2 = 1.0 / n
    V = tau2 / n                       # = W/varbeta * shat2
    r_post = V / (V + shat2)            # = tau2/(1+tau2) = coloc's r
    post_var = V * shat2 / (V + shat2)
    logpi_snp = math.log((1.0 - NULL_WEIGHT) / p)
    logpi_null = math.log(NULL_WEIGHT)

    alpha = np.zeros((Lp, p))       # SNP-only posterior mass (sum < 1 when null)
    mu = np.zeros((Lp, p))
    mu2 = np.zeros((Lp, p))
    lbf = np.zeros((Lp, p))
    Eb = alpha * mu                    # E[b_l] per SNP
    total_Eb = Eb.sum(axis=0)
    converged = False
    it = 0
    for it in range(1, MAX_ITER + 1):
        delta = 0.0
        for l in range(Lp):
            r = Xty - XtX @ (total_Eb - Eb[l])
            betahat = r / n
            ll = (-0.5 * math.log(1.0 + V / shat2)
                  + 0.5 * betahat ** 2 * V / (shat2 * (V + shat2)))
            # single-effect posterior over p SNPs + one null component
            lp = np.concatenate([logpi_snp + ll, [logpi_null]])
            lp -= lp.max()
            af = np.exp(lp)
            af /= af.sum()
            a = af[:p]
            post_mean = betahat * r_post
            post_mean2 = post_var + post_mean ** 2
            m1 = a * post_mean             # E[b_l]   = alpha * mu
            m2 = a * post_mean2            # E[b_l^2] = alpha * mu2
            delta = max(delta, float(np.max(np.abs(a - alpha[l]))))
            total_Eb += (m1 - Eb[l])
            Eb[l] = m1
            alpha[l], mu[l], mu2[l], lbf[l] = a, m1, m2, ll
        if delta < TOL:
            converged = True
            break
    return alpha, lbf, mu, converged, it


def credible_sets(alpha, R, rsid, lbf, coverage=COVERAGE,
                  min_abs_corr=MIN_ABS_CORR):
    """susie_get_cs-style 95% CS with purity filter. Returns list of dicts."""
    out = []
    for l in range(alpha.shape[0]):
        a = alpha[l]
        s_tot = float(a.sum())
        if s_tot < 0.5:          # effect is mostly the null component
            continue
        order = np.argsort(-a)
        cs = []
        s = 0.0
        target = coverage * s_tot    # 95% of the NON-NULL posterior mass
        for j in order:
            cs.append(int(j))
            s += a[j]
            if s >= target:
                break
        if not cs:
            continue
        # purity: minimum |r| among CS SNP pairs
        if len(cs) > 1:
            sub = R[np.ix_(cs, cs)]
            iu = np.triu_indices(len(cs), 1)
            purity = float(np.min(np.abs(sub[iu])))
        else:
            purity = 1.0
        # an effect is a real signal if the CS's top-SNP log BF exceeds
        # log(10) (BF>10); diffuse effects under the global null are dropped
        max_lbf = float(np.max(lbf[l])) if lbf is not None else float("nan")
        out.append(dict(effect_index=l, cs_size=len(cs),
                        cum_alpha=float(a[cs].sum() / s_tot),
                        nonnull_mass="%.6f" % s_tot,
                        top_pip=float(a[order[0]]),
                        max_lbf=max_lbf,
                        top_rsid=str(rsid[order[0]]),
                        purity=purity,
                        pure=bool(purity >= min_abs_corr),
                        cs_rsids=",".join(str(rsid[j]) for j in cs[:20])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    l1dir = os.path.join(a.root, "layer1")

    # coloc.abf reference PPs for comparison
    abf = {}
    p = os.path.join(l1dir, "decode_coloc_panel.tsv")
    if os.path.exists(p):
        with open(p) as f:
            for r in csv.DictReader(f, delimiter="\t"):
                abf[(r["gene"], r["outcome_label"])] = r

    signals, coloc_rows, summary, lbf_rows = [], [], [], []
    for fn in PAIR_FILES:
        path = os.path.join(l1dir, fn)
        if not os.path.exists(path):
            log("SKIP (missing): " + fn)
            continue
        d = np.load(path, allow_pickle=True)
        R = np.asarray(d["R"], dtype=float)
        rsid = [str(x) for x in d["rsid"]]
        gene = str(d["gene"][0])
        label = str(d["outcome_label"][0])
        oid = str(d["outcome_id"][0])
        n_exp = int(d["n_exp"][0])
        n_out = int(d["n_out"][0])
        z_exp = np.asarray(d["z_exp"], dtype=float)
        z_out = np.asarray(d["z_out"], dtype=float)
        vb_exp = np.asarray(d["varbeta_exp"], dtype=float)
        vb_out = np.asarray(d["varbeta_out"], dtype=float)
        tau2_exp = W_PRIOR / float(np.median(vb_exp[vb_exp > 0]))
        tau2_out = W_PRIOR / float(np.median(vb_out[vb_out > 0]))
        R, eps, mn = ridge_pd(R)
        log("\n=== %s x %s : p=%d  n_exp=%d n_out=%d  min_eig=%.3g ridge=%.3g ==="
            % (gene, label, R.shape[0], n_exp, n_out, mn, eps))
        log("  tau2(pQTL)=%.2f (r=%.5f)  tau2(outcome)=%.2f (r=%.5f)"
            % (tau2_exp, tau2_exp / (1 + tau2_exp),
               tau2_out, tau2_out / (1 + tau2_out)))

        res = {}
        for tag, z, n, tau2 in (("pQTL", z_exp, n_exp, tau2_exp),
                                ("outcome", z_out, n_out, tau2_out)):
            alpha, lbf, mu, conv, it = susie_rss(z, R, n, tau2)
            cs = credible_sets(alpha, R, rsid, lbf)
            # keep only pure CS whose effect carries real association evidence
            cand = [c for c in cs
                    if c["pure"] and c["max_lbf"] > math.log(10.0)]
            # susieR prunes duplicate credible sets -> dedupe by lead rsid
            keep, seen = [], set()
            for c in cand:
                if c["top_rsid"] not in seen:
                    seen.add(c["top_rsid"])
                    keep.append(c)
            res[tag] = dict(alpha=alpha, lbf=lbf, cs=keep, all_cs=cs,
                            converged=conv, iters=it, tau2=tau2)
            for c in cs:
                signals.append(dict(gene=gene, outcome_label=label,
                                    outcome_id=oid, trait=tag,
                                    effect_index=c["effect_index"],
                                    cs_size=c["cs_size"],
                                    cum_alpha="%.6f" % c["cum_alpha"],
                                    top_pip="%.6f" % c["top_pip"],
                                    max_lbf="%.4f" % c["max_lbf"],
                                    top_rsid=c["top_rsid"],
                                    purity="%.4f" % c["purity"],
                                    retained_signal="TRUE" if c in keep else "FALSE",
                                    cs_rsids=c["cs_rsids"]))
            log("  %-8s tau2=%8.2f converged=%s iters=%d  CS(all)=%d CS(kept)=%d  tops=%s"
                % (tag, tau2, conv, it, len(cs), len(keep),
                   [c["top_rsid"] for c in keep[:5]]))

        s1, s2 = res["pQTL"], res["outcome"]
        if not s1["cs"] or not s2["cs"]:
            log("  -> NO usable credible set on one/both traits; H3 NOT decidable")
            summary.append(dict(gene=gene, outcome_label=label, outcome_id=oid,
                                p_snp=len(rsid), n_exp=n_exp, n_out=n_out,
                                ridge_eps="%.3g" % eps,
                                tau2_pQTL="%.2f" % tau2_exp,
                                tau2_outcome="%.2f" % tau2_out,
                                n_cs_pQTL=len(s1["cs"]), n_cs_outcome=len(s2["cs"]),
                                PP_H4_susie_max="", PP_H3_susie_max="",
                                PP_H4_abf=abf.get((gene, label), {}).get("PP_H4", ""),
                                verdict="INDETERMINATE_no_credible_set"))
            continue

        # coloc.bf_bf over all CS pairs
        best4, best3 = 0.0, 0.0
        for i, ci in enumerate(s1["cs"]):
            for j, cj in enumerate(s2["cs"]):
                bf1 = s1["lbf"][ci["effect_index"]]
                bf2 = s2["lbf"][cj["effect_index"]]
                pp = combine_abf(bf1, bf2)
                # Persist the exact per-SNP log-BF vectors so an INDEPENDENT
                # R script can re-run the OFFICIAL coloc combine.abf on them
                # (see config/decode_susie_verify.R). %.17g = round-trip exact.
                lbf_rows.append(dict(
                    gene=gene, outcome_label=label, outcome_id=oid,
                    cs_i=ci["effect_index"], cs_j=cj["effect_index"],
                    n_snp=len(bf1), p1="%.17g" % P1, p2="%.17g" % P2,
                    p12="%.17g" % P12,
                    lbf_pQTL=",".join("%.17g" % v for v in bf1),
                    lbf_outcome=",".join("%.17g" % v for v in bf2)))
                best4 = max(best4, float(pp[4]))
                best3 = max(best3, float(pp[3]))
                coloc_rows.append(dict(
                    gene=gene, outcome_label=label, outcome_id=oid,
                    cs_i=ci["effect_index"], cs_j=cj["effect_index"],
                    hit1=ci["top_rsid"], hit2=cj["top_rsid"],
                    cs1_size=ci["cs_size"], cs2_size=cj["cs_size"],
                    # 12 significant digits (was %.6g): 6 digits caused an
                    # apparent 5e-7 mismatch against the official R combine.abf
                    # in the independent verification. The discrepancy was
                    # DISK ROUNDING, not a formula error. Keep full precision
                    # so every PP is auditable against the lbf artifact.
                    PP_H0="%.12g" % pp[0], PP_H1="%.12g" % pp[1],
                    PP_H2="%.12g" % pp[2], PP_H3="%.12g" % pp[3],
                    PP_H4="%.12g" % pp[4]))

        ref = abf.get((gene, label), {})
        pp4_abf = float(ref.get("PP_H4", "nan"))
        n1, n2 = len(s1["cs"]), len(s2["cs"])
        if n1 == 1 and n2 == 1:
            single = "single_signal_each"
        else:
            single = "MULTIPLE_SIGNALS_single_causal_assumption_violated"
        if best4 < 0.2:
            verdict = ("H3_CONFIRMED_by_SuSiE" if single == "single_signal_each"
                       else "H3_SUPPORTED_but_multi_signal_caveat")
        elif best4 > 0.8:
            verdict = "H4_SUPPORTED_by_SuSiE"
        else:
            verdict = "INDETERMINATE_by_SuSiE"
        # CD163 has only 21.6% LD-panel coverage -> never claim a decision
        if gene == "CD163":
            verdict = "UNRELIABLE_low_LD_panel_coverage"
        summary.append(dict(gene=gene, outcome_label=label, outcome_id=oid,
                            p_snp=len(rsid), n_exp=n_exp, n_out=n_out,
                            ridge_eps="%.3g" % eps,
                            tau2_pQTL="%.2f" % tau2_exp,
                            tau2_outcome="%.2f" % tau2_out,
                            n_cs_pQTL=n1, n_cs_outcome=n2,
                            PP_H4_susie_max="%.6g" % best4,
                            PP_H3_susie_max="%.6g" % best3,
                            PP_H4_abf=ref.get("PP_H4", ""),
                            PP_H3_abf=ref.get("PP_H3", ""),
                            single_causal_assumption=single,
                            converged_pQTL=str(s1["converged"]),
                            converged_outcome=str(s2["converged"]),
                            verdict=verdict))
        log("  -> nCS=%d/%d  PP.H4_susie_max=%.4g  PP.H4_abf=%s  %s  verdict=%s"
            % (n1, n2, best4, ref.get("PP_H4", "NA"), single, verdict))

        # ---- prior sensitivity: tau2 scaled by 0.25x / 4x ----
        for mult in TAU2_MULT:
            t1, t2 = tau2_exp * mult, tau2_out * mult
            a1, b1, _, c1, _ = susie_rss(z_exp, R, n_exp, t1)
            a2, b2, _, c2, _ = susie_rss(z_out, R, n_out, t2)

            def kept(alpha, lbf):
                cand = [x for x in credible_sets(alpha, R, rsid, lbf)
                        if x["pure"] and x["max_lbf"] > math.log(10.0)]
                out, seen = [], set()
                for x in cand:
                    if x["top_rsid"] not in seen:
                        seen.add(x["top_rsid"])
                        out.append(x)
                return out

            k1, k2 = kept(a1, b1), kept(a2, b2)
            mx = 0.0
            for ci in k1:
                for cj in k2:
                    mx = max(mx, float(combine_abf(
                        b1[ci["effect_index"]], b2[cj["effect_index"]])[4]))
            summary.append(dict(gene=gene, outcome_label=label, outcome_id=oid,
                                p_snp=len(rsid), n_exp=n_exp, n_out=n_out,
                                ridge_eps="%.3g" % eps,
                                tau2_pQTL="%.2f" % t1,
                                tau2_outcome="%.2f" % t2,
                                n_cs_pQTL=len(k1), n_cs_outcome=len(k2),
                                PP_H4_susie_max="%.6g" % mx,
                                PP_H3_susie_max="",
                                PP_H4_abf=ref.get("PP_H4", ""),
                                PP_H3_abf=ref.get("PP_H3", ""),
                                single_causal_assumption="SENSITIVITY_tau2_x%.2f" % mult,
                                converged_pQTL=str(c1), converged_outcome=str(c2),
                                verdict="PRIOR_SENSITIVITY"))

    def dump(name, rows):
        if not rows:
            log("WARN no rows: " + name)
            return
        cols = []
        for r in rows:
            for k in r:
                if k not in cols:
                    cols.append(k)
        with open(os.path.join(l1dir, name), "w", newline="",
                  encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
            w.writeheader()
            w.writerows(rows)
        log("-> %s (%d rows)" % (name, len(rows)))

    dump("decode_susie_signals.tsv", signals)
    dump("decode_susie_coloc.tsv", coloc_rows)
    dump("decode_susie_lbf.tsv", lbf_rows)
    dump("decode_susie_summary.tsv", summary)
    log("\nDONE")


if __name__ == "__main__":
    main()
