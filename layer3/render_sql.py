#!/usr/bin/env python3
"""Render the MIMIC-IV SQL TEMPLATE into executable, per-statement BigQuery SQL.

WHY (2026-11-06, post-DUA dry-run calibration)
----------------------------------------------
The BigQuery project name for PhysioNet shared data is `physionet-data`
(verified at mimic.mit.edu/docs/gettingstarted/cloud/bigquery.html). It contains
a hyphen, so every table reference MUST be backtick-quoted and FULLY qualified.
The old unqualified `mimiciv_hosp.procedures_icd` form fails a dry run. Derived
tables must live in the researcher's OWN billing project (BigQuery bills compute
to a project you control), not in physionet-data.

This script refuses to emit SQL while any placeholder is unresolved, and emits
one file per statement so layer3/bq_dry_run.py can validate them individually.

USAGE
-----
  python layer3/render_sql.py --billing-project my-gcp-project \
      --ext-dataset mimic_ext_periopali
  python layer3/render_sql.py --billing-project my-gcp-project \
      --ext-dataset mimic_ext_periopali --enable-pf

OUTPUT (all under layer3/generated/, none contain individual-level data)
  render_manifest.json   parameters + timestamp + resolved placeholders
  stmt_NN.sql            one executable DDL/DML statement each
  counts_NN.sql          AGGREGATE-ONLY calibration queries (COUNT / INTERSECT)
"""

import argparse
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEMPLATE = os.path.join(HERE, "01_mimic_extract.sql")
ITEMIDS = os.path.join(ROOT, "config", "mimic_itemid_map.tsv")
OUTDIR = os.path.join(HERE, "generated")


def read_itemids():
    out = {}
    with open(ITEMIDS, "r", encoding="utf-8-sig", newline="") as fh:
        import csv
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["itemid"] and row["itemid"] != "UNRESOLVED" and row["status"] == "RESOLVED":
                out.setdefault(row["concept"], []).append(row["itemid"])
    return out


def extract_commented_block(text, tag):
    lines = text.splitlines()
    try:
        a = next(i for i, ln in enumerate(lines) if "@@BEGIN_%s@@" % tag in ln)
        b = next(i for i, ln in enumerate(lines) if "@@END_%s@@" % tag in ln)
    except StopIteration:
        sys.exit("Template missing @@BEGIN_%s@@ / @@END_%s@@ markers." % (tag, tag))
    if b <= a:
        sys.exit("Template block %s has END before BEGIN." % tag)
    return "\n".join(re.sub(r"^--\s?", "", ln) for ln in lines[a + 1:b])


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--billing-project", required=True,
                    help="YOUR OWN GCP project id that pays for BigQuery compute")
    ap.add_argument("--ext-dataset", default="mimic_ext_periopali",
                    help="YOUR OWN dataset for derived tables; keep the DUA-mandated Ext naming")
    ap.add_argument("--physionet-project", default="physionet-data",
                    help="verified 2026-11-06 from MIMIC official BigQuery docs")
    ap.add_argument("--enable-pf", action="store_true",
                    help="include the P/F phenotype statement (requires RESOLVED PO2+FIO2 itemids)")
    args = ap.parse_args()

    with open(TEMPLATE, "r", encoding="utf-8") as fh:
        text = fh.read()

    itemids = read_itemids()
    if args.enable_pf and not (itemids.get("PO2") and itemids.get("FIO2")):
        sys.exit("FAILED: --enable-pf requires RESOLVED PO2 and FIO2 itemids in "
                 "config/mimic_itemid_map.tsv. Run the step-0 dictionary queries first.")

    mapping = {
        "PHYSIONET_PROJECT": args.physionet_project,
        "BILLING_PROJECT": args.billing_project,
        "EXT_DATASET": args.ext_dataset,
        "PO2_ITEMIDS": ", ".join(itemids.get("PO2", [])) if itemids.get("PO2") else "UNRESOLVED",
        "FIO2_ITEMIDS": ", ".join(itemids.get("FIO2", [])) if itemids.get("FIO2") else "UNRESOLVED",
    }

    def render(s):
        for key, val in mapping.items():
            s = s.replace("{{%s}}" % key, val)
        return s

    # 1. Active (uncommented) DDL statements from the template.
    active = "\n".join(ln for ln in text.splitlines()
                       if not ln.lstrip().startswith("--"))
    stmts = re.findall(r"CREATE\s+OR\s+REPLACE\s+TABLE.*?;", active, re.S | re.I)
    # 2. Optional P/F block (commented in the template; explicitly enabled).
    if args.enable_pf:
        stmts.append(extract_commented_block(text, "PF").strip())
    # 3. Aggregate-only calibration queries.
    counts_block = extract_commented_block(text, "COUNTS")
    counts = [s.strip() + ";" for s in counts_block.split(";") if s.strip()]

    all_sql = [render(s) for s in stmts + counts]
    unresolved = [s for s in all_sql if "{{" in s or "UNRESOLVED" in s]
    if unresolved:
        sys.exit("FAILED: %d rendered statements still contain unresolved placeholders "
                 "(likely PO2/FIO2 itemids). Nothing written." % len(unresolved))

    os.makedirs(OUTDIR, exist_ok=True)
    manifest = {
        "rendered_on": dt.datetime.now().isoformat(timespec="seconds"),
        "template": os.path.relpath(TEMPLATE, ROOT),
        "billing_project": args.billing_project,
        "ext_dataset": args.ext_dataset,
        "physionet_project": args.physionet_project,
        "enable_pf": args.enable_pf,
        "resolved_itemids": itemids,
        "n_statements": len(stmts),
        "n_count_queries": len(counts),
        "compliance": "SQL text only; no individual-level MIMIC data in this directory",
    }
    with open(os.path.join(OUTDIR, "render_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    for i, s in enumerate(render(s) for s in stmts):
        with open(os.path.join(OUTDIR, "stmt_%02d.sql" % (i + 1)), "w", encoding="utf-8") as fh:
            fh.write(s.strip() + "\n")
    for i, s in enumerate(render(s) for s in counts):
        with open(os.path.join(OUTDIR, "counts_%02d.sql" % (i + 1)), "w", encoding="utf-8") as fh:
            fh.write(s.strip() + "\n")
    print("Rendered %d statements + %d aggregate calibration queries -> %s" %
          (len(stmts), len(counts), OUTDIR))
    print("Project refs: `%s.mimiciv_*` (source), `%s.%s.*` (derivatives)" %
          (args.physionet_project, args.billing_project, args.ext_dataset))
    print("Next: python layer3/bq_dry_run.py --billing-project %s" % args.billing_project)


if __name__ == "__main__":
    main()
