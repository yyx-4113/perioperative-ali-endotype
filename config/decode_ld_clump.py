#!/usr/bin/env python3
"""
LD clumping of deCODE cis instruments via OpenGWAS API (EUR 1000G reference panel).
Bypasses ieugwasr::ld_clump (which segfaults on Windows R-4.4.3 httr layer against
gwas-api.mrcieu.ac.uk) by calling api.opengwas.io/api/ld/clump directly with urllib.

Endpoint behaviour (verified): POST JSON
  {"rsid":[...], "pval":[...], "pthresh":5e-8, "r2":0.001, "kb":1000, "pop":"EUR"}
returns a JSON array of retained (independent, lead) rsids. SNPs absent from the
1000G EUR panel or in LD with a lower-p index SNP are dropped -> not in the array.
This matches ieugwasr::ld_clump_api's `subset(dat, rsid %in% res)` semantics.

Output: layer1/decode_cis_clumped.tsv  (full harmonised rows for retained rsids)
        plus per-gene retained counts printed to stdout.
"""
import csv, json, sys, urllib.request, urllib.error
from collections import Counter

JWT_PATH = "D:/Desktop/JWT.txt"
HARM = "layer1/decode_cis_instruments_harmonised.tsv"
OUT = "layer1/decode_cis_clumped.tsv"
API = "https://api.opengwas.io/api/ld/clump"

with open(JWT_PATH) as f:
    JWT = f.readline().strip()
if not JWT:
    sys.exit("ERROR: empty JWT file")

rows = []
with open(HARM, newline="") as f:
    r = csv.DictReader(f, delimiter="\t")
    cols = r.fieldnames
    for row in r:
        if row.get("harmonised") == "TRUE":
            rows.append(row)

rsids = [x["rsid"] for x in rows]
pvals = [float(x["pval_exposure"]) for x in rows]
print(f"sending {len(rsids)} harmonised cis SNPs for global EUR clumping", flush=True)

body = json.dumps({
    "rsid": rsids,
    "pval": pvals,
    "pthresh": 5e-8,
    "r2": 0.001,
    "kb": 1000,
    "pop": "EUR",
}).encode("utf-8")

req = urllib.request.Request(API, data=body, method="POST")
req.add_header("Authorization", "Bearer " + JWT)
req.add_header("Content-Type", "application/json")

try:
    with urllib.request.urlopen(req, timeout=300) as resp:
        kept = json.loads(resp.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    sys.exit(f"HTTPError {e.code}: {e.read().decode('utf-8')[:400]}")
except Exception as e:
    sys.exit(f"REQUEST FAILED: {type(e).__name__}: {e}")

print(f"API returned {len(kept)} independent lead SNPs", flush=True)
kept_set = set(kept)

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
    w.writeheader()
    n = 0
    for row in rows:
        if row["rsid"] in kept_set:
            w.writerow(row)
            n += 1

print(f"WROTE {n} retained instruments -> {OUT}", flush=True)
cnt = Counter(row["gene"] for row in rows if row["rsid"] in kept_set)
print("per-gene retained (clumped):")
for g, k in sorted(cnt.items()):
    print(f"  {g}: {k}")
