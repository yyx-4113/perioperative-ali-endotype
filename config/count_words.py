#!/usr/bin/env python3
"""Measure word counts for the current submission copy with one fixed convention.

The previous word_counts.tsv was produced by a v1.0-era script whose section
anchors ("## 6 / Tables", "## 9. Drafting-round") no longer exist, so the numbers
were not reproducible from the manuscript. This script fixes the convention and
writes it into the note column, so every later version can be re-measured the
same way.

Convention: whitespace-token count (str.split) over explicit headings.
  abstract   "## Abstract"           .. "## Abbreviations"
  main       "## 1. Introduction"    .. "## 7. References"
  references "## 7. References"      .. "## Supporting Information"
  whole      the entire file

Run: python3 config/count_words.py [v2.7]
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft/manuscript/submission"
STEM = "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission_"

ver = sys.argv[1] if len(sys.argv) > 1 else "v2.7"
src = SUB / (STEM + ver + ".md")
text = src.read_text(encoding="utf-8")

abstract = text.split("## Abstract", 1)[1].split("## Abbreviations", 1)[0]
body = text.split("## 1. Introduction", 1)[1].split("## 7. References", 1)[0]
refs = text.split("## 7. References", 1)[1].split("## Supporting Information", 1)[0]

rows = [
    ("abstract", len(abstract.split())),
    ("main_text_introduction_to_limitations", len(body.split())),
    ("references_section", len(refs.split())),
    ("whole_file", len(text.split())),
]

NOTE = ("whitespace-token count from submission %s with fixed anchors "
        "(config/count_words.py); PLOS ONE sets no length limit for Research "
        "Articles and caps the abstract at 300 words" % ver)

out = SUB / "word_counts.tsv"
with open(out, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["scope", "english_word_count", "note"])
    for k, v in rows:
        w.writerow([k, v, NOTE])

for k, v in rows:
    print("%-40s %6d" % (k, v))
if rows[0][1] > 300:
    sys.exit("ABORT: abstract over 300 words (%d)" % rows[0][1])
