#!/usr/bin/env python3
"""W0 pQTL source / licence / instrument-count feasibility probe.

PURPOSE (PROTOCOL v1.1 section 8, review F2)
--------------------------------------------
The old protocol claimed 'pQTL = many instruments, high power'. That was
disproved for Sun 2018 (2995 proteins / 1927 pQTL). This script MEASURES the
instrument count of whichever modern pQTL source is actually downloaded, and
writes the authoritative W0 artifact layer1/iv_count_probe.tsv that
layer1/02_power_probe.R requires. It NEVER invents counts.

Two independent checks
----------------------
1. --check-hosts      : live HTTP reachability of every host in
                        config/pqtl_source_registry.tsv (records 200 / 403 /
                        SPA-shell, and the licence as host-verified).
2. --count-instruments: count genome-wide-significant SNPs per protein from a
                        REAL downloaded summary-statistics file. Produces
                        config/pqtl_instrument_counts.tsv and, only when all
                        required MR columns are present, layer1/iv_count_probe.tsv.

USAGE
-----
  python config/pqtl_probe.py --check-hosts
  python config/pqtl_probe.py --count-instruments \
      --source deCODE_Ferkingstad2021 \
      --file data/pqtl/deCODE/proteomics_sumstats.tsv.gz \
      --p-threshold 5e-8
  python config/pqtl_probe.py --status

COMPLIANCE
----------
* No GWAS/pQTL token is read, printed or stored.
* No MIMIC data is touched.
* If the required artifact cannot be built, the script exits non-zero and
  writes status=INCOMPLETE; a downstream power claim is then BLOCKED.
"""

import argparse
import csv
import datetime as dt
import gzip
import os
import re
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REGISTRY = os.path.join(HERE, "pqtl_source_registry.tsv")
REPORT = os.path.join(HERE, "pqtl_probe_report.tsv")
COUNTS = os.path.join(HERE, "pqtl_instrument_counts.tsv")
IV_PROBE = os.path.join(ROOT, "layer1", "iv_count_probe.tsv")

P_ALIASES = ("p", "pval", "p_value", "pvalue", "P", "PVALUE", "P-value", "p.value")
PROTEIN_ALIASES = ("protein", "protein_id", "aptamer", "aptamer_id", "target",
                   "target_id", "assay", "gene", "SOMAMER", "Protein")
BETA_ALIASES = ("beta", "BETA", "effect", "Effect", "b")
SE_ALIASES = ("se", "SE", "std_error", "StdErr", "standard_error")
EAF_ALIASES = ("eaf", "EAF", "freq", "Freq", "allele_freq", "MAF")
SNP_ALIASES = ("snp", "SNP", "rsid", "RSID", "variant", "Variant", "MarkerName")
N_ALIASES = ("n", "N", "n_total", "sample_size", "N_total")
CHR_ALIASES = ("chr", "chrom", "chromosome", "CHR", "CHROM", "#chrom")
POS_ALIASES = ("pos", "bp", "position", "POS", "BP", "base_pair_location")


def read_gene_bed(path, window):
    """Return {gene/assay: (chrom, lo, hi)} using the midpoint of the BED interval."""
    out = {}
    with open_text(path) as fh:
        for ln in fh:
            if ln.startswith("#") or ln.startswith("track"):
                continue
            f = ln.rstrip("\n").split("\t")
            if len(f) < 4:
                continue
            try:
                mid = (int(f[1]) + int(f[2])) // 2
            except ValueError:
                continue
            out[f[3]] = (str(f[0]).replace("chr", ""), mid - window, mid + window)
    return out


def read_registry():
    with open(REGISTRY, "r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def check_hosts(rows):
    out = []
    for r in rows:
        # host_url is a human-readable field; extract only real http(s) URLs.
        for url in re.findall(r"https?://[^\s;()<>\"']+", r["host_url"]):
            url = url.strip().rstrip(".,")
            status, kind, excerpt = -1, "ERROR", ""
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    body = resp.read(600).decode("utf-8", "replace")
                    status = resp.status
                    kind = ("SPA_SHELL (JS app, no file at this URL)"
                            if "<div id=\"root\"></div>" in body else "HTML_OK")
                    excerpt = body[:90].replace("\n", " ")
            except urllib.error.HTTPError as e:
                status, kind = e.code, "HTTP_ERROR"
            except Exception as e:  # noqa: BLE001
                kind = type(e).__name__
                excerpt = str(e)[:90]
            out.append({
                "source_id": r["source_id"],
                "url": url,
                "http_status": status,
                "reachability": kind,
                "license": r["license"],
                "access_requirement": r["access_requirement"][:160],
                "verified_on": dt.date.today().isoformat(),
                "response_excerpt": excerpt,
            })
    with open(REPORT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)
    print("Host probe: %d URLs -> %s" % (len(out), REPORT))
    for o in out:
        print("  %-32s %-5s %-40s %s" %
              (o["source_id"][:32], o["http_status"], o["reachability"][:40], o["url"][:70]))
    print("NOTE: HTTP 200 on a /form/ URL is a JS app shell, NOT a downloadable file.")


def open_text(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, "r", encoding="utf-8", errors="replace")


def pick(headers, aliases):
    for a in aliases:
        if a in headers:
            return a
    return None


def count_instruments(args):
    if not os.path.exists(args.file):
        sys.exit("FAILED: summary-statistics file not found: %s\n"
                 "Download it from the host listed in pqtl_source_registry.tsv first. "
                 "No instrument count will be invented." % args.file)
    with open_text(args.file) as fh:
        reader = csv.DictReader((ln for ln in fh if not ln.startswith("##")),
                               delimiter="\t" if args.file.endswith((".tsv", ".tsv.gz")) else ",")
        cols = reader.fieldnames or []
        pcol = pick(cols, P_ALIASES)
        prot = pick(cols, PROTEIN_ALIASES)
        if not pcol or not prot:
            sys.exit("FAILED: need a p-value column %s and a protein column %s; found %s" %
                     (P_ALIASES, PROTEIN_ALIASES, cols[:20]))
        genes = read_gene_bed(args.gene_bed, args.cis_window) if args.gene_bed else {}
        chr_c, pos_c = pick(cols, CHR_ALIASES), pick(cols, POS_ALIASES)
        cis_applied = bool(genes and chr_c and pos_c)
        counts, counts_cis, total, bad_p = {}, {}, 0, 0
        for row in reader:
            total += 1
            try:
                p = float(row[pcol])
            except (TypeError, ValueError):
                bad_p += 1
                continue
            if p < args.p_threshold:
                key = row[prot]
                counts[key] = counts.get(key, 0) + 1
                if cis_applied:
                    try:
                        chrom = str(row[chr_c]).replace("chr", "")
                        pos = int(float(row[pos_c]))
                    except (TypeError, ValueError):
                        continue
                    window = genes.get(key)
                    if window and chrom == window[0] and window[1] <= pos <= window[2]:
                        counts_cis[key] = counts_cis.get(key, 0) + 1
    if not counts:
        sys.exit("FAILED: no variant passed p < %g in %d rows. Check column mapping / build." %
                 (args.p_threshold, total))
    proteins = sorted(counts)
    cis_note = ("YES (+/- %d bp around BED-interval midpoint; %d genes in BED)" %
                (args.cis_window, len(genes))) if cis_applied else \
               "NO (supply --gene-bed AND chr/pos columns for cis-only counts)"
    with open(COUNTS, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["source_id", "protein", "n_significant_snp",
                    "n_cis_significant_snp", "p_threshold", "cis_window_applied",
                    "total_rows_scanned", "unparseable_p_rows", "verified_on"])
        for k in proteins:
            w.writerow([args.source, k, counts[k],
                        counts_cis.get(k, 0) if cis_applied else "NA",
                        args.p_threshold, cis_note,
                        total, bad_p, dt.date.today().isoformat()])
    n_ge3 = sum(1 for v in counts.values() if v >= 3)
    print("Instrument probe: %d rows -> %d proteins with >=1 significant SNP; "
          "%d with >=3 (IVW-eligible); %d unparseable p-values" %
          (total, len(counts), n_ge3, bad_p))
    print("cis window: %s" % cis_note)
    print("Counts artifact -> %s" % COUNTS)

    # Only build the power-probe input when ALL real MR columns are present.
    have = {k: pick(cols, v) for k, v in {
        "beta_exposure": BETA_ALIASES, "se_exposure": SE_ALIASES,
        "eaf": EAF_ALIASES, "snp": SNP_ALIASES, "n_exposure": N_ALIASES}.items()}
    missing = [k for k, v in have.items() if v is None]
    if missing or not args.outcome_harmonised:
        blockers = missing + ([] if args.outcome_harmonised else
                              ["beta_outcome/se_outcome (harmonised outcome file)"])
        print("W0 STATUS: INCOMPLETE. Missing for iv_count_probe.tsv: %s" %
              ", ".join(blockers))
        print("  -> layer1/02_power_probe.R will STOP. Do NOT claim a power number.")
        with open(os.path.join(HERE, "pqtl_probe_status.txt"), "w", encoding="utf-8") as fh:
            fh.write("W0 STATUS: INCOMPLETE (%s)\nBlockers: %s\n" %
                     (dt.date.today().isoformat(), ", ".join(blockers)))
        return 1
    return build_iv_probe(args, have, prot, pcol)


def build_iv_probe(args, have, prot, pcol):
    """Join significant exposure instruments to the harmonised outcome table."""
    delim = "\t" if args.file.endswith((".tsv", ".tsv.gz")) else ","
    with open_text(args.file) as fh:
        reader = csv.DictReader((ln for ln in fh if not ln.startswith("##")), delimiter=delim)
        exp = {}
        for row in reader:
            try:
                if float(row[pcol]) >= args.p_threshold:
                    continue
            except (TypeError, ValueError):
                continue
            exp[str(row[have["snp"]])] = (
                row[prot], row[have["beta_exposure"]], row[have["se_exposure"]],
                row[have["eaf"]], row[have["n_exposure"]])
    od = "\t" if args.outcome_harmonised.endswith((".tsv", ".tsv.gz")) else ","
    with open_text(args.outcome_harmonised) as fh:
        ord_reader = csv.DictReader(fh, delimiter=od)
        ocols = ord_reader.fieldnames or []
        snp_o = pick(ocols, SNP_ALIASES)
        beta_o = pick(ocols, ("beta_outcome", "beta.outcome", "beta_y", "b_outcome"))
        se_o = pick(ocols, ("se_outcome", "se.outcome", "se_y", "se_beta_outcome"))
        if not (snp_o and beta_o and se_o):
            sys.exit("FAILED: harmonised outcome table must contain snp + beta_outcome + "
                     "se_outcome; found %s" % ocols[:20])
        matched = []
        for row in ord_reader:
            hit = exp.get(str(row[snp_o]))
            if hit:
                matched.append([hit[0], row[snp_o], hit[1], hit[2], hit[3], hit[4],
                                row[beta_o], row[se_o]])
    if not matched:
        sys.exit("FAILED: 0 exposure instruments matched the outcome table on SNP id. "
                 "Check rsid format / genome build. iv_count_probe.tsv NOT written.")
    os.makedirs(os.path.dirname(IV_PROBE), exist_ok=True)
    with open(IV_PROBE, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["protein", "snp", "beta_exposure", "se_exposure", "eaf",
                    "n_exposure", "beta_outcome", "se_outcome"])
        w.writerows(matched)
    print("W0 STATUS: COMPLETE. %d harmonised instrument rows -> %s" %
          (len(matched), IV_PROBE))
    print("Next: Rscript layer1/02_power_probe.R  (reports minimum detectable OR, "
          "regardless of direction or significance)")
    return 0


def status():
    rows = read_registry()
    print("pQTL source registry: %d entries" % len(rows))
    for r in rows:
        print("  %-30s %-22s %s" %
              (r["source_id"][:30], r["gate_a_status"], r["instrument_count_status"][:60]))
    print("Host probe artifact : %s" % ("present" if os.path.exists(REPORT) else "MISSING"))
    print("Instrument artifact : %s" % ("present" if os.path.exists(COUNTS) else "MISSING"))
    print("W0 power input      : %s" % ("present" if os.path.exists(IV_PROBE) else "MISSING (power probe will STOP)"))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check-hosts", action="store_true")
    ap.add_argument("--count-instruments", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--source", default="UNSPECIFIED")
    ap.add_argument("--file", default="")
    ap.add_argument("--p-threshold", type=float, default=5e-8)
    ap.add_argument("--gene-bed", default=None,
                    help="4-column BED (chrom, start, end, gene/assay id) for cis-only counting")
    ap.add_argument("--cis-window", type=int, default=1000000,
                    help="cis window in bp around the BED-interval midpoint (default 1,000,000)")
    ap.add_argument("--outcome-harmonised", default=None,
                    help="path to exposure/outcome harmonised table supplying beta_outcome + se_outcome; "
                         "required before layer1/iv_count_probe.tsv can be built")
    args = ap.parse_args()
    rows = read_registry()
    if args.check_hosts:
        check_hosts(rows)
    if args.count_instruments:
        if not args.file:
            sys.exit("--count-instruments requires --file <downloaded pQTL summary stats>")
        sys.exit(count_instruments(args))
    if args.status or not (args.check_hosts or args.count_instruments):
        status()


if __name__ == "__main__":
    main()
