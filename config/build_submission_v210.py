#!/usr/bin/env python3
"""Build submission v2.10: v2.9 plus the PLOS-required short title.

WHY THIS EXISTS
---------------
PLOS ONE requires a short title of 100 characters or fewer that states the
topic of the study, and requires it on the manuscript title page - not merely
in the submission form. Verified 2026-12-01 against
https://journals.plos.org/plosone/s/submission-guidelines :

    "Include a full title and a short title for the manuscript."
    "Short title | 100 characters | State the topic of the study"

v2.9 carried a full title and nothing else. An editor checking the title page
would have found the field absent, which is the kind of omission that comes
back as "submissions sent back to author" rather than as a review comment.

WHY A NEW VERSION RATHER THAN AN EDIT IN PLACE
----------------------------------------------
v2.9 is committed, tagged v0.9.2 and v0.9.3, listed in MANIFEST and pinned by
the r16 assertions. Editing it would leave those tags pointing at a file that
is no longer on disk - the exact record-versus-disk mismatch that Rounds 13
and 14 were spent correcting. The short title is new content, so it gets a new
version, even though it is one line.

WHAT IT REFUSES TO DO
---------------------
The builder aborts unless all of the following hold:

  * exactly one Correspondence line matches (a second match would mean the
    anchor is not unique and the insert would be ambiguous);
  * the output is the input plus exactly one line, and deleting that line
    restores the input byte for byte - so no other sentence can drift;
  * the short title is <= 100 characters (PLOS limit);
  * the short title is in sentence case below its first word, with only
    CXCL8 exempted as a gene symbol;
  * the full title is <= 250 characters (PLOS limit);
  * the ordered citation list [n] is unchanged;
  * the multiset of numeric tokens is unchanged - the short title adds a
    phenotype and a model, not a number.

Run: python3 config/build_submission_v210.py
"""
from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft" / "manuscript" / "submission"
NAME = "cxcl8-model-dependent-colocalization_submission"
SRC = SUB / ("%s_v2.9.md" % NAME)
OUT = SUB / ("%s_v2.10.md" % NAME)

SHORT = ("Model dependence of CXCL8 cis-pQTL colocalization "
         "with neutrophil count")

ANCHOR = "**Correspondence.** 960856791@qq.com\n"
INSERT = "**Short title.** %s\n" % SHORT


def die(msg: str) -> None:
    print("ABORT: %s" % msg, file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if not SRC.exists():
        die("source missing: %s" % SRC.name)
    src = SRC.read_text(encoding="utf-8")

    # --- the anchor must be unique, or the insert has no single home --------
    n_anchor = src.count(ANCHOR)
    if n_anchor != 1:
        die("anchor matched %d times, expected 1" % n_anchor)

    out = src.replace(ANCHOR, ANCHOR + INSERT, 1)

    # --- the only difference must be the one inserted line -----------------
    back = out.replace(ANCHOR + INSERT, ANCHOR, 1)
    if back != src:
        die("removing the inserted line did not restore the source")
    if len(out.split("\n")) != len(src.split("\n")) + 1:
        die("line count changed by more than one")

    # --- PLOS length rules -------------------------------------------------
    if len(SHORT) > 100:
        die("short title is %d characters, PLOS limit is 100" % len(SHORT))

    full_title = out.split("\n", 1)[0].lstrip("# ").strip()
    if len(full_title) > 250:
        die("full title is %d characters, PLOS limit is 250" % len(full_title))

    # --- sentence case: nothing below the first word is capitalised --------
    #     except the gene symbol, which is capitalised by convention
    exempt = {"CXCL8"}
    bad = [w for w in SHORT.split()[1:]
           if w[:1].isupper() and w.strip(",") not in exempt]
    if bad:
        die("not sentence case below the first word: %s" % ", ".join(bad))

    # --- nothing numeric or citational may enter or leave ------------------
    # A digit glued to a letter is part of a gene symbol (CXCL8, ENPP2), not a
    # quantity; counting those would make the guard fire on its own subject.
    num = re.compile(r"(?<![A-Za-z0-9])\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
    if collections.Counter(num.findall(out)) != collections.Counter(num.findall(src)):
        die("the multiset of numeric tokens changed")

    if re.findall(r"\[(\d+)\]", out) != re.findall(r"\[(\d+)\]", src):
        die("the ordered citation list changed")

    OUT.write_text(out, encoding="utf-8", newline="")

    print("wrote %s" % OUT.name)
    print("  short title  %d chars  %s" % (len(SHORT), SHORT))
    print("  full title   %d chars (PLOS limit 250)" % len(full_title))
    print("  words        %d -> %d  (+%d)"
          % (len(src.split()), len(out.split()),
             len(out.split()) - len(src.split())))
    print("  lines        +1, and -1 restores the source byte for byte")


if __name__ == "__main__":
    main()
