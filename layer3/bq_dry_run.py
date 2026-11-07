#!/usr/bin/env python3
"""Post-DUA BigQuery dry-run + aggregate-count calibration for Layer 3.

WHAT A DRY RUN IS (verified 2026-11-06, Google Cloud docs / MIMIC docs)
-----------------------------------------------------------------------
  * bq CLI      : bq query --use_legacy_sql=false --dry_run 'SELECT ...'
  * REST/API    : configuration.query.dryRun = true  (JobConfiguration)
  * Python      : bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
  * Returns     : validation result + total_bytes_processed / total_bytes_billed
  * It does NOT execute the query, does NOT return rows, and does NOT consume
    query quota. Caveat: dry runs on row-level-security masked tables return
    0 bytes, so a 0 is not proof of an empty cohort.

MIMIC BigQuery access (verified 2026-11-06):
  * Source tables live in the shared project `physionet-data`
    (mimiciv_hosp / mimiciv_icu / mimiciv_derived); pin that project.
  * Queries must run under YOUR OWN billing project.
  * Access is granted via the MIMIC-IV PhysioNet project page ->
    "Request access using Google BigQuery" (instant for credentialed users
    who have signed the DUA).
  * Zero retention: PhysioNet DUA prohibits sending MIMIC data to third-party
    LLM/online services. Derived tables stay inside your GCP project and use
    the DUA-mandated "Ext" naming.

MODES
-----
  --static-check   (no GCP needed) verify generated SQL is fully qualified,
                   placeholder-free, and free of the known MIMIC-III mistakes.
  --dry-run        (needs google-cloud-bigquery + provisioned access) validate
                   each statement and record bytes that WOULD be processed.
  --counts         (needs access) execute AGGREGATE-ONLY calibration queries
                   and write layer3/cohort_summary.tsv. Never exports rows.

USAGE
-----
  python layer3/render_sql.py --billing-project my-gcp-project
  python layer3/bq_dry_run.py --static-check
  python layer3/bq_dry_run.py --dry-run --billing-project my-gcp-project
  python layer3/bq_dry_run.py --counts --billing-project my-gcp-project
"""

import argparse
import csv
import datetime as dt
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GEN = os.path.join(HERE, "generated")
DRYRUN_REPORT = os.path.join(HERE, "dryrun_report.tsv")
COHORT_SUMMARY = os.path.join(HERE, "cohort_summary.tsv")

FORBIDDEN = [
    (r"\bicustay_id\b", "MIMIC-III field; MIMIC-IV uses stay_id"),
    (r"LIKE\s+'36\.1%'", "ICD-9 codes have NO decimal point"),
    (r"LIKE\s+'32\.4%'", "ICD-9 codes have NO decimal point"),
    (r"\{\{", "unresolved template placeholder"),
    (r"UNRESOLVED", "unresolved itemid / configuration"),
    (r"\bFROM\s+mimiciv_", "unqualified MIMIC table (must use `project.dataset.table`)"),
]


def generated(pattern):
    return sorted(glob.glob(os.path.join(GEN, pattern)))


def static_check():
    files = generated("stmt_*.sql") + generated("counts_*.sql")
    if not files:
        sys.exit("FAILED: no generated SQL. Run layer3/render_sql.py --billing-project ... first.")
    problems = []
    for path in files:
        sql = open(path, "r", encoding="utf-8").read()
        for pat, why in FORBIDDEN:
            if re.search(pat, sql, re.I):
                problems.append((os.path.basename(path), why))
        # statements must reference fully-qualified backticked BigQuery tables
        for tbl in re.findall(r"FROM\s+([^\s\n,()]+)", sql, re.I):
            if tbl.startswith("`") and tbl.count(".") >= 2:
                continue
            if tbl.upper() in ("(", "UNNEST", "") or tbl.startswith("("):
                continue
            if tbl.startswith("mimiciv") or tbl.upper() in ("PO2", "FIO2", "PAIRED", "BEST", "CPB_COHORT"):
                continue
            # CTE names / subqueries are fine; only flag bare mimiciv_* tables
            if re.match(r"^mimiciv_\w+\.\w+$", tbl):
                problems.append((os.path.basename(path), "unqualified table " + tbl))
    rows = [{"file": f, "problem": p} for f, p in problems]
    print("Static check: %d SQL files, %d problems" % (len(files), len(rows)))
    for f, p in rows:
        print("  FAIL %-16s %s" % (f, p))
    if rows:
        sys.exit(2)
    print("PASS: placeholders resolved, fully-qualified BigQuery table refs, "
          "no MIMIC-III field names / dotted ICD LIKE patterns.")


def client_for(project):
    try:
        from google.cloud import bigquery
    except ImportError:
        sys.exit("FAILED: google-cloud-bigquery is not installed. "
                 "Install with: pip install google-cloud-bigquery  "
                 "(do NOT report a dry-run as passing without actually running it).")
    return bigquery.Client(project=project), bigquery


def dry_run(project):
    client, bq = client_for(project)
    files = generated("stmt_*.sql")
    if not files:
        sys.exit("FAILED: no stmt_*.sql; run render_sql.py first.")
    rows = []
    for path in files:
        sql = open(path, "r", encoding="utf-8").read()
        rec = {"segment": os.path.basename(path), "kind": "DDL",
               "status": "", "total_bytes_processed": "", "error": "",
               "verified_on": dt.date.today().isoformat()}
        try:
            cfg = bq.QueryJobConfig(dry_run=True, use_query_cache=False)
            job = client.query(sql, job_config=cfg)
            rec["status"] = "VALIDATED"
            rec["total_bytes_processed"] = job.total_bytes_processed
        except Exception as exc:  # noqa: BLE001
            rec["status"] = "FAILED"
            rec["error"] = ("%s: %s" % (type(exc).__name__, str(exc)))[:400]
        rows.append(rec)
        print("  %-16s %-10s bytes=%s %s" %
              (rec["segment"], rec["status"], rec["total_bytes_processed"], rec["error"][:80]))
    with open(DRYRUN_REPORT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    failed = [r for r in rows if r["status"] != "VALIDATED"]
    print("Dry run: %d/%d validated -> %s" %
          (len(rows) - len(failed), len(rows), DRYRUN_REPORT))
    if failed:
        sys.exit(2)
    print("NOTE: dry run validates syntax/permissions/bytes only. It returns NO cohort counts. "
          "Run --counts for aggregate calibration.")


AGGREGATE_REQUIRED = re.compile(r"\bCOUNT\s*\(|\bINTERSECT\b", re.I)


def counts(project):
    """Execute AGGREGATE-ONLY queries; persist numbers, never rows."""
    client, _ = client_for(project)
    files = generated("counts_*.sql")
    if not files:
        sys.exit("FAILED: no counts_*.sql; run render_sql.py first.")
    out = []
    for path in files:
        sql = open(path, "r", encoding="utf-8").read()
        if not AGGREGATE_REQUIRED.search(sql):
            sys.exit("COMPLIANCE BLOCK: %s is not an aggregate query. "
                     "counts mode only permits COUNT/INTERSECT statements." % os.path.basename(path))
        if re.search(r"\bSELECT\s+\*", sql, re.I):
            sys.exit("COMPLIANCE BLOCK: SELECT * found in %s" % os.path.basename(path))
        try:
            rows = list(client.query(sql).result())
        except Exception as exc:  # noqa: BLE001
            sys.exit("FAILED executing %s: %s: %s" %
                     (os.path.basename(path), type(exc).__name__, str(exc)[:300]))
        for row in rows:
            d = dict(row.items())
            for key, val in d.items():
                out.append({"query": os.path.basename(path), "measure": key,
                            "value": val, "verified_on": dt.date.today().isoformat()})
    with open(COHORT_SUMMARY, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)
    print("Aggregate calibration: %d numbers -> %s (NO individual-level rows exported)" %
          (len(out), COHORT_SUMMARY))
    print("Next: verify each cohort is large enough for clustering; otherwise "
          "invoke the Go/No-Go rule in PROTOCOL section 5.5.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--static-check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--billing-project", default=os.environ.get("GOOGLE_CLOUD_PROJECT", ""))
    args = ap.parse_args()
    if args.static_check or not (args.dry_run or args.counts):
        static_check()
    if args.dry_run or args.counts:
        if not args.billing_project:
            sys.exit("--billing-project is required (or set GOOGLE_CLOUD_PROJECT). "
                     "BigQuery compute is billed to your own project.")
        if args.dry_run:
            dry_run(args.billing_project)
        if args.counts:
            counts(args.billing_project)


if __name__ == "__main__":
    main()
