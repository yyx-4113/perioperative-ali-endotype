#!/usr/bin/env python3
"""Independent evidence that official vs SuSiE-style credible sets describe the
SAME signals, even when their effect indices / lead labels differ.

IMPORTANT: the two implementations do NOT number credible sets identically.
A fixed `official_cs_index = style_effect_index + 1` mapping produces spurious
"DISJOINT" pairs for ENPP2 x platelet count (the last five CS are rotated).
Therefore this script does a maximum-Jaccard ONE-TO-ONE matching per
(region, trait) instead of assuming an index correspondence.

Only `retained_signal == TRUE` style CS are compared (decode_susie_signals.tsv
also contains discarded CS).

Output: layer1/coloc_susie_official_cs_overlap.tsv

Usage:
    python3 config/verify_official_cs_overlap.py --root C:/Users/Administrator/pa
"""

import argparse
import csv
import os
from collections import Counter, defaultdict

REG = {
    "CXCL8": ("CXCL8", "Neutrophil_count"),
    "ENPP2_CRP": ("ENPP2", "CRP"),
    "ENPP2_Platelet_count": ("ENPP2", "Platelet_count"),
    "CD163_Monocyte_count": ("CD163", "Monocyte_count"),
}


def jac(a, b):
    u = a | b
    return len(a & b) / len(u) if u else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    l1 = os.path.join(os.path.abspath(a.root), "layer1")

    off = defaultdict(list)
    for x in csv.DictReader(open(os.path.join(l1, "coloc_susie_official_all_cs.tsv")),
                           delimiter="\t"):
        off[(x["tag"], x["trait"])].append((
            int(x["cs_index"]),
            set(x["snps"].split(",")) if x["snps"] else set()))

    off_hit = defaultdict(dict)
    for x in csv.DictReader(open(os.path.join(l1, "coloc_susie_official_all_pairs.tsv")),
                           delimiter="\t"):
        off_hit[(x["tag"], "pQTL")][int(x["idx1"])] = x["hit1"]
        off_hit[(x["tag"], "outcome")][int(x["idx2"])] = x["hit2"]

    sty = defaultdict(list)
    for x in csv.DictReader(open(os.path.join(l1, "decode_susie_signals.tsv")),
                           delimiter="\t"):
        if x["retained_signal"] != "TRUE":
            continue
        key = (x["gene"], x["outcome_label"])
        if key not in REG.values():
            continue
        tag = next(k for k, v in REG.items() if v == key)
        sty[(tag, x["trait"])].append((
            int(x["effect_index"]),
            set(x["cs_rsids"].split(",")) if x["cs_rsids"] else set(),
            x["top_rsid"]))

    rows = []
    for key in sorted(set(off) | set(sty)):
        tag, trait = key
        O, S = off.get(key, []), sty.get(key, [])
        # all candidate pairs, best Jaccard first; greedy one-to-one matching
        cand = sorted(((jac(o[1], s[1]), i, j) for i, o in enumerate(O)
                       for j, s in enumerate(S)), reverse=True)
        used_o, used_s, matched = set(), set(), []
        for score, i, j in cand:
            if i in used_o or j in used_s:
                continue
            used_o.add(i); used_s.add(j); matched.append((score, i, j))
        for score, i, j in matched:
            oi, oset = O[i]
            sj, sset, shit = S[j]
            ohit = off_hit.get(key, {}).get(oi, "")
            rows.append(dict(
                tag=tag, trait=trait, official_cs_index=oi,
                style_effect_index=sj,
                index_mapping_agree=str(oi == sj + 1),
                n_official=len(oset), n_style=len(sset),
                n_shared=len(oset & sset), jaccard="%.6f" % score,
                official_hit=ohit, style_hit=shit,
                official_hit_in_style=str(ohit in sset) if ohit else "",
                style_hit_in_official=str(shit in oset),
                verdict=("SAME_SIGNAL" if score >= 0.5 else
                         "PARTIAL_OVERLAP" if score > 0 else "DISJOINT")))
        for i, (oi, oset) in enumerate(O):
            if i not in used_o:
                rows.append(dict(tag=tag, trait=trait, official_cs_index=oi,
                                 style_effect_index="", index_mapping_agree="",
                                 n_official=len(oset), n_style="", n_shared="",
                                 jaccard="", official_hit=off_hit.get(key, {}).get(oi, ""),
                                 style_hit="", official_hit_in_style="",
                                 style_hit_in_official="", verdict="UNMATCHED_OFFICIAL_CS"))
        for j, (sj, sset, shit) in enumerate(S):
            if j not in used_s:
                rows.append(dict(tag=tag, trait=trait, official_cs_index="",
                                 style_effect_index=sj, index_mapping_agree="",
                                 n_official="", n_style=len(sset), n_shared="",
                                 jaccard="", official_hit="", style_hit=shit,
                                 official_hit_in_style="", style_hit_in_official="",
                                 verdict="UNMATCHED_STYLE_CS"))

    out = os.path.join(l1, "coloc_susie_official_cs_overlap.tsv")
    with open(out, "w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()),
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    c = Counter(x["verdict"] for x in rows)
    print("[overlap] %d rows; %s" % (len(rows), dict(c)))
    for tag in REG:
        v = [x for x in rows if x["tag"] == tag and x["jaccard"]]
        if v:
            js = sorted(float(x["jaccard"]) for x in v)
            print("  %-26s matched=%-3d medianJ=%.4f minJ=%.4f  index_agree=%d/%d" %
                  (tag, len(v), js[len(js) // 2], js[0],
                   sum(x["index_mapping_agree"] == "True" for x in v), len(v)))
    print("[overlap] wrote", os.path.basename(out))


if __name__ == "__main__":
    main()
