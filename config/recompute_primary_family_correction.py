#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# Recompute BH-FDR / Bonferroni for the POST-AMENDMENT primary family.
#
# WHY THIS EXISTS
#   The 2026-11-07 post-hoc amendment demoted PSME2 (n_iv=2) to
#   EXPLORATORY_ONLY, so the primary inferential family is no longer the
#   original 8 proteins. The historical p_fdr / p_bonferroni columns in
#   layer1/mr_pqtl_ards.tsv (verbatim copies of the original 8-protein run)
#   are retained UNCHANGED as a record of that run. This script DERIVES the
#   corrected family values WITHOUT re-running any MR estimate: no beta, se,
#   OR, CI, Q or p value is recomputed or overwritten.
#
# INPUTS (read-only, all MANIFEST-hashed)
#   layer1/mr_pqtl_ards.tsv              canonical Gate C view, has analysis_role
#   layer1/mr_primary_strict_wald.tsv    parallel strict single-lead sensitivity
#   config/central_config.yaml           role labels (single source of truth)
#
# OUTPUTS
#   layer1/mr_primary_amended_family_correction.tsv   per protein x track
#   layer1/mr_primary_amended_family_summary.tsv      family-level comparison
#
# USAGE: python3 config/recompute_primary_family_correction.py [ROOT]
# ---------------------------------------------------------------------------
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
L1 = ROOT / "layer1"
CFG = ROOT / "config" / "central_config.yaml"


def rd(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def wr(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise SystemExit("FATAL: refusing to write an empty artifact: %s" % path)
    cols = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def fmt(x: float) -> str:
    # %.17g: full round-trip precision. A previous %.6g disk-rounding bug
    # produced a false verification FAIL; never repeat that.
    return "%.17g" % x


def bh_adjust(ps: list[float]) -> list[float]:
    """Benjamini-Hochberg, identical to R p.adjust(p, method='BH')."""
    n = len(ps)
    order = sorted(range(n), key=lambda i: ps[i])
    q = [0.0] * n
    prev = 1.0
    for rank in range(n, 0, -1):          # largest p first
        i = order[rank - 1]
        prev = min(prev, min(1.0, ps[i] * n / rank))
        q[i] = prev
    return q


def correction(ps: list[float]) -> tuple[list[float], list[float]]:
    n = len(ps)
    return bh_adjust(ps), [min(1.0, p * n) for p in ps]


# --- role labels come from config, never hardcoded -------------------------
cfg_txt = CFG.read_text(encoding="utf-8")
m_pri = re.search(r"^\s*primary_role_label:\s*\"([^\"]+)\"", cfg_txt, re.M)
m_min = re.search(r"^\s*mr_min_iv_for_ivw:\s*(\d+)", cfg_txt, re.M)
if not m_pri or not m_min:
    raise SystemExit("FATAL: cannot parse primary_role_label / mr_min_iv_for_ivw from config")
PRIMARY_ROLE = m_pri.group(1)
MIN_IV = int(m_min.group(1))

base = rd(L1 / "mr_pqtl_ards.tsv")
strict = rd(L1 / "mr_primary_strict_wald.tsv")

primary_proteins = [r["protein"] for r in base if r["analysis_role"] == PRIMARY_ROLE]
exploratory = [r["protein"] for r in base if r["analysis_role"] != PRIMARY_ROLE]
if not primary_proteins or not exploratory:
    raise SystemExit("FATAL: expected both PRIMARY and demoted rows in mr_pqtl_ards.tsv")
base_idx = {r["protein"]: r for r in base}
str_idx = {r["protein"]: r for r in strict}
if set(base_idx) != set(str_idx):
    raise SystemExit("FATAL: the two tracks do not cover the same protein set")
if sorted(primary_proteins) != sorted(p for p in primary_proteins if p in str_idx):
    raise SystemExit("FATAL: strict-Wald track is missing a PRIMARY protein")

tracks = [
    ("amended_ivw_primary", base_idx, "layer1/mr_pqtl_ards.tsv",
     "amended PRIMARY estimator (Wald for n_iv=1, IVW_fixed for n_iv>=%d)" % MIN_IV),
    ("strict_wald_sensitivity", str_idx, "layer1/mr_primary_strict_wald.tsv",
     "parallel outcome-blind strongest-single-lead Wald ratio sensitivity track"),
]

rows: list[dict] = []
summary: list[dict] = []

for track, idx, src, desc in tracks:
    # ---- post-amendment family: PRIMARY rows only -------------------------
    fam = [p for p in primary_proteins]
    ps = [float(idx[p]["p"]) for p in fam]
    q_new, b_new = correction(ps)

    # ---- historical family: ALL rows, using their stored values ----------
    hist_all = [p for p in base_idx]
    hist_p = [float(idx[p]["p"]) for p in hist_all]
    q_hist, b_hist = correction(hist_p)
    hist_q = dict(zip(hist_all, q_hist))
    hist_b = dict(zip(hist_all, b_hist))

    for p, qv, bv in zip(fam, q_new, b_new):
        stored_q = float(idx[p]["p_fdr"])
        stored_b = float(idx[p]["p_bonferroni"])
        # Verify our historical recomputation reproduces the stored 8-protein
        # values. This is an IMPLEMENTATION CHECK against the artifact, not a
        # circular proof that the original analysis was correct.
        if abs(stored_q - hist_q[p]) > 1e-12 or abs(stored_b - hist_b[p]) > 1e-12:
            raise SystemExit("FATAL: stored historical correction does not reproduce "
                             "an 8-protein BH/Bonferroni for %s / %s" % (track, p))
        rows.append({
            "track": track,
            "track_description": desc,
            "protein": p,
            "analysis_role": PRIMARY_ROLE,
            "n_family_amended": len(fam),
            "n_family_historical": len(hist_all),
            "p": idx[p]["p"],
            "p_bonferroni_amended": fmt(bv),
            "p_fdr_amended": fmt(qv),
            "p_bonferroni_historical_8family": idx[p]["p_bonferroni"],
            "p_fdr_historical_8family": idx[p]["p_fdr"],
            "bonferroni_changed": "YES" if abs(bv - stored_b) > 1e-12 else "NO",
            "fdr_changed": "YES" if abs(qv - stored_q) > 1e-12 else "NO",
            "source_artifact": src,
            "derivation": "BH/Bonferroni recomputed over analysis_role==%s rows ONLY; "
                          "no MR estimate re-run, no numeric estimate altered" % PRIMARY_ROLE,
        })

    bh_same = abs(min(q_new) - min(q_hist)) < 1e-12
    bh_expl = (
        "BH step-up (R p.adjust method='BH'): q is the reverse cumulative minimum "
        "of n/rank*p over p sorted descending. Here all PRIMARY q values collapse to "
        "the value set by the largest p, which remains in the family; the rank-1 value "
        "n*min(p) exceeds it, so reducing n from 8 to 7 leaves min(q) unchanged. "
        "This is a NUMERICAL COINCIDENCE, NOT a licence to quote the historical "
        "8-protein derivation."
        if bh_same else
        "BH step-up (R p.adjust method='BH'): the excluded PSME2 row was the rank "
        "whose n/rank*p value set the reverse cumulative minimum in the 8-protein "
        "family. Removing it changes the step-up lower bound, so min(q) genuinely "
        "changes from 0.624339 to 0.631805 on this sensitivity track. This track "
        "is a SENSITIVITY, not the amended primary family."
    )
    summary.append({
        "track": track,
        "excluded_from_amended_family": ",".join(exploratory),
        "n_family_amended": len(fam),
        "n_family_historical": len(hist_all),
        "min_p_amended": fmt(min(ps)),
        "min_p_protein": fam[ps.index(min(ps))],
        "min_bh_q_amended": fmt(min(q_new)),
        "min_bonferroni_amended": fmt(min(b_new)),
        "min_bh_q_historical": fmt(min(q_hist)),
        "min_bonferroni_historical": fmt(min(b_hist)),
        "bh_q_numerically_identical": "YES" if bh_same else "NO",
        "bonferroni_numerically_identical": "YES" if abs(min(b_new) - min(b_hist)) < 1e-12 else "NO",
        "bh_identity_explanation": bh_expl,
        "any_p_below_0_05": "YES" if min(ps) < 0.05 else "NO",
        "any_q_below_0_05": "YES" if min(q_new) < 0.05 else "NO",
        "source_artifact": src,
    })

wr(L1 / "mr_primary_amended_family_correction.tsv", rows)
wr(L1 / "mr_primary_amended_family_summary.tsv", summary)

print("[write] layer1/mr_primary_amended_family_correction.tsv  rows=%d" % len(rows))
print("[write] layer1/mr_primary_amended_family_summary.tsv    rows=%d" % len(summary))
for s in summary:
    print("  %-25s n=%d  min_p=%s  min_BH_q=%s (historical %s, identical=%s)  "
          "min_Bonf=%s (historical %s, identical=%s)" %
          (s["track"], s["n_family_amended"], s["min_p_amended"],
           s["min_bh_q_amended"], s["min_bh_q_historical"], s["bh_q_numerically_identical"],
           s["min_bonferroni_amended"], s["min_bonferroni_historical"],
           s["bonferroni_numerically_identical"]))
print("  excluded from amended family: %s" % ", ".join(exploratory))
