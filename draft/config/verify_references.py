#!/usr/bin/env python3
"""Verify every manuscript citation against Europe PMC (no citation from memory).

DRAFT 2026-11-09. Queries the Europe PMC REST API by PMID, DOI or exact title
and writes ONLY fields returned by that API into
draft/manuscript/references_verified.tsv. A row whose query returns no hit is
written with status NOT_VERIFIED and MUST NOT be cited in the manuscript.

Usage: python3 draft/config/verify_references.py
"""
from __future__ import annotations
import csv
import json
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "draft" / "manuscript" / "references_verified.tsv"
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

# (ref_id, query type, query value, why this citation is used)
QUERIES = [
    ("R01", "EXT_ID", "34857953", "deCODE plasma pQTL source (Ferkingstad 2021)"),
    ("R02", "EXT_ID", "41033104", "ARDS outcome GWAS GCST90700332 (Guillen-Guio 2025)"),
    ("R03", "EXT_ID", "29875488", "Sun 2018 plasma proteome / OpenGWAS prot-a"),
    ("R04", "DOI", "10.1038/s41586-023-06592-6", "UKB-PPP pQTL source (Sun 2023)"),
    ("R05", "EXT_ID", "34032881", "Du 2021 larger ARDS GWAS, no public full stats"),
    ("R06", "EXT_ID", "24830394", "coloc.abf Bayesian colocalisation (Giambartolomei 2014)"),
    ("R07", "DOI", "10.1111/rssb.12388", "SuSiE variable selection / fine mapping (Wang 2020)"),
    ("R08", "DOI", "10.1093/ije/dyt179", "mRnd binary-outcome power (Brion 2013)"),
    ("R09", "DOI", "10.7554/eLife.34408", "MR-Base / TwoSampleMR (Hemani 2018)"),
    ("R10", "DOI", "10.1093/nar/gkv007", "limma (Ritchie 2015)"),
    ("R11", "DOI", "10.1016/j.xinn.2021.100141", "clusterProfiler 4.0 (Wu 2021)"),
    ("R12", "DOI", "10.1001/jama.2012.5669", "Berlin ARDS definition (Ranieri 2012)"),
    ("R13", "DOI", "10.1001/jama.2016.0291", "LUNG SAFE epidemiology (Bellani 2016)"),
    ("R14", "DOI", "10.1016/j.cell.2017.05.038", "omnigenic / complex-trait architecture (Boyle 2017)"),
    ("R15", "DOI", "10.1001/jama.2021.18236", "STROBE-MR reporting guidance (Skrivankova 2021)"),
    ("R16", "CROSSREF", "10.1111/j.2517-6161.1995.tb02031.x", "Benjamini-Hochberg FDR (1995); statistics journal, absent from Europe PMC"),
    ("R17", "DOI", "10.1038/nature15393", "1000 Genomes phase 3 reference panel (Auton 2015)"),
    ("R18", "DOI", "10.1093/nar/gkac1010", "GWAS Catalog knowledgebase (Sollis 2023)"),
    ("R19", "DOI", "10.7759/cureus.112627", "Liu 2026 VILI hub-gene competitor (Gate D); full title verified"),
    ("R20", "EXT_ID", "37528797", "CAPS predictive model (Wang/Yao 2023)"),
]


def fetch_crossref(doi):
    """Crossref fallback for non-biomedical journals absent from Europe PMC."""
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(
        url, headers={"User-Agent": "W0-reference-check/1.0 (mailto:960856791@qq.com)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        m = json.load(r)["message"]
    authors = "; ".join(
        (a.get("family", "") + " " + a.get("given", "")).strip()
        for a in m.get("author", [])[:8])
    year = (m.get("published", {}).get("date-parts") or [[None]])[0][0]
    hit = dict(title=(m.get("title") or [""])[0], authorString=authors,
               journalTitle=(m.get("container-title") or [""])[0],
               pubYear=year, doi=m.get("DOI", ""), pmid="", pmcid="")
    return {"resultList": {"result": [hit]}}


def fetch(qtype, value):
    if qtype == "CROSSREF":
        return fetch_crossref(value)
    q = {"EXT_ID": "EXT_ID:%s" % value,
         "DOI": 'DOI:"%s"' % value}.get(qtype)
    if q is None:
        return None
    url = API + "?" + urllib.parse.urlencode(
        {"query": q, "format": "json", "pageSize": "3", "resultType": "core"})
    req = urllib.request.Request(url, headers={"User-Agent": "W0-reference-check/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    rows = []
    for rid, qtype, value, why in QUERIES:
        rec = dict(ref_id=rid, query_type=qtype, query=value, purpose=why,
                   status="", pmid="", doi="", title="", authors="",
                   journal="", year="", volume="", pages="", pmcid="",
                   checked=date.today().isoformat())
        try:
            d = fetch(qtype, value)
            hits = d.get("resultList", {}).get("result", []) if d else []
            if hits:
                # Prefer an exact match on PMID/DOI when several hits are returned.
                hit = hits[0]
                for h in hits:
                    if qtype == "EXT_ID" and h.get("pmid") == value:
                        hit = h; break
                    if qtype == "DOI" and (h.get("doi") or "").lower() == value.lower():
                        hit = h; break
                ji = hit.get("journalInfo") or {}
                j = ji.get("journal") or {}
                rec.update(status="VERIFIED", pmid=hit.get("pmid", ""),
                           doi=hit.get("doi", ""), title=hit.get("title", ""),
                           authors=hit.get("authorString", ""),
                           journal=(hit.get("journalTitle") or
                                    j.get("medlineAbbreviation") or
                                    j.get("title") or ""),
                           year=str(hit.get("pubYear", "")),
                           volume=str(ji.get("volume", "")),
                           pages=str(hit.get("pageInfo", "")),
                           pmcid=hit.get("pmcid", ""))
            else:
                rec["status"] = "NOT_VERIFIED"
        except Exception as e:
            rec["status"] = "QUERY_ERROR:" + type(e).__name__
        rows.append(rec)
        print("%s  %-16s %-28s %s" % (
            rid, rec["status"][:16], (rec["pmid"] or rec["doi"])[:28],
            rec["title"][:70]))

    rows.sort(key=lambda r: r["ref_id"])
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter="\t",
                           lineterminator="\n")
        w.writeheader(); w.writerows(rows)

    # Human-readable list, generated from the SAME verified rows (no hand-typed
    # citation). Only rows with status VERIFIED may be cited.
    MD = ROOT / "draft" / "manuscript" / "references.md"
    lines = [
        "# Verified reference list (DRAFT, generated from references_verified.tsv)",
        "",
        "Every entry was retrieved from the Europe PMC REST API (Crossref for the",
        "non-biomedical statistics journal R16) on %s. No citation is written" %
        date.today().isoformat(),
        "from memory. Regenerate both files with `python3 draft/config/verify_references.py`.",
        "Only entries with `status = VERIFIED` in the TSV may be cited.",
        "",
    ]
    for x in rows:
        if x["status"] != "VERIFIED":
            continue
        au = [a.strip().rstrip(".") for a in
              x["authors"].replace(";", ",").split(",") if a.strip()]
        names = ", ".join(au[:3]) + (", et al" if len(au) > 3 else "")
        j = x["journal"] or "[journal not returned by API]"
        vol = ";" + x["volume"] if x["volume"] else ""
        pg = ":" + x["pages"] if x["pages"] else ""
        pmid = " PMID: %s." % x["pmid"] if x["pmid"] else ""
        lines.append("%s. %s. %s. %s. %s%s%s. doi:%s.%s" %
                     (x["ref_id"], names, x["title"].rstrip("."), j,
                      x["year"], vol, pg, x["doi"], pmid))
    MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\nwrote %d rows -> %s" % (len(rows), OUT))
    print("wrote formatted list ->", MD)
    print("VERIFIED =", sum(r["status"] == "VERIFIED" for r in rows),
          "| NOT_VERIFIED / ERROR =",
          sum(r["status"] != "VERIFIED" for r in rows))


if __name__ == "__main__":
    main()
