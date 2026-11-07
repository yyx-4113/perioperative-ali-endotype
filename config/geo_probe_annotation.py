#!/usr/bin/env python3
# config/geo_probe_annotation.py
# ---------------------------------------------------------------------------
# Build probe -> gene-symbol maps from GEO platform annotation files.
# Kept as a separate, auditable step so the Layer-2 R script never has to
# parse GEO SOFT/annot headers (which differ between platforms).
#
# Inputs  : data/geo/GPL1261.annot.gz, GPL6246.annot.gz (GEO .annot format)
#           data/geo/GPL16570_family.soft.gz (GEO SOFT platform table, optional)
# Outputs : data/geo/probe2symbol_<platform>.tsv
#           layer2/probe_annotation_status.tsv
# ---------------------------------------------------------------------------
from __future__ import annotations

import csv
import gzip
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
GEO = ROOT / "data" / "geo"
L2 = ROOT / "layer2"
L2.mkdir(exist_ok=True, parents=True)


def clean_symbol(s: str) -> str:
    s = re.split(r"\s*///\s*", s.strip())[0].strip()
    return "" if s in ("", "---", "NA", "null") else s


def parse_annot(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        header = None
        for line in fh:
            line = line.rstrip("\r\n")
            if line.startswith("!platform_table_end"):
                break
            if line.startswith("ID\t") and header is None:
                header = line.split("\t")
                try:
                    sym_i = next(i for i, h in enumerate(header)
                                 if h.strip().lower() in ("gene symbol", "gene_symbol", "genesymbol"))
                except StopIteration:
                    return {}
                continue
            if header is None:
                continue
            parts = line.split("\t")
            if len(parts) <= sym_i:
                continue
            sym = clean_symbol(parts[sym_i])
            if sym and parts[0] not in out:
                out[parts[0]] = sym
    return out


def parse_soft(path: Path) -> dict[str, str]:
    """GEO SOFT platform table: locate !platform_table_begin/end and a symbol column."""
    out: dict[str, str] = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        in_table = False
        sym_i = None
        for line in fh:
            line = line.rstrip("\r\n")
            if line.startswith("!platform_table_begin"):
                in_table = True
                continue
            if line.startswith("!platform_table_end"):
                break
            if not in_table:
                continue
            parts = line.split("\t")
            if sym_i is None:
                cand = [i for i, h in enumerate(parts)
                        if re.search(r"gene.?symbol|gene_symbol", h, re.I)]
                if cand and any(h.strip().upper() == "ID" for h in parts):
                    sym_i = cand[0]
                continue
            if len(parts) <= sym_i:
                continue
            sym = clean_symbol(parts[sym_i])
            if sym and parts[0] not in out:
                out[parts[0]] = sym
    return out


status = []
for plat in ("GPL1261", "GPL6246", "GPL16570"):
    annot = GEO / f"{plat}.annot.gz"
    soft = GEO / f"{plat}_family.soft.gz"
    mp: dict[str, str] = {}
    src = ""
    if annot.exists():
        mp = parse_annot(annot)
        src = annot.name
    if not mp and soft.exists():
        mp = parse_soft(soft)
        src = soft.name
    if mp:
        with (GEO / f"probe2symbol_{plat}.tsv").open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n")
            w.writerow(["probe", "symbol"])
            w.writerows(sorted(mp.items()))
        status.append((plat, "OK", src, len(mp)))
    else:
        status.append((plat, "UNAVAILABLE", "", 0))

with (L2 / "probe_annotation_status.tsv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["platform", "status", "source_file", "n_probes_with_symbol"])
    w.writerows(status)

for row in status:
    print("probe annotation: %-10s %-12s %-32s %d" % row)
