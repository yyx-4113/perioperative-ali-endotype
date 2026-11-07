#!/usr/bin/env python3
"""Diagnostic: per-gene standalone LD clump + eaf<0.01 panel-exclusion check."""
import csv, json, sys, urllib.request, urllib.error
from collections import defaultdict

JWT = open("D:/Desktop/JWT.txt").readline().strip()
HARM = "layer1/decode_cis_instruments_harmonised.tsv"
API = "https://api.opengwas.io/api/ld/clump"

by_gene = defaultdict(list)
with open(HARM, newline="") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        if row.get("harmonised") == "TRUE":
            eaf = float(row["exp_eaf"])
            by_gene[row["gene"]].append((row["rsid"], float(row["pval_exposure"]), eaf))

print(f"{'gene':10} {'n_harm':>7} {'eaf<0.01':>8} {'clumped':>8}")
for g, items in sorted(by_gene.items()):
    rsids = [x[0] for x in items]
    pvals = [x[1] for x in items]
    n_rare = sum(1 for x in items if x[2] < 0.01)
    body = json.dumps({"rsid": rsids, "pval": pvals, "pthresh": 5e-8,
                       "r2": 0.001, "kb": 1000, "pop": "EUR"}).encode()
    req = urllib.request.Request(API, data=body, method="POST")
    req.add_header("Authorization", "Bearer " + JWT)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            kept = json.loads(resp.read().decode())
        nk = len(kept)
    except urllib.error.HTTPError as e:
        nk = f"ERR{e.code}"
    print(f"{g:10} {len(rsids):>7} {n_rare:>8} {str(nk):>8}")
