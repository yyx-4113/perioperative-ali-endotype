#!/usr/bin/env python3
"""Build submission v2.8: point the Data-availability paragraph at the 0.8.1 deposit.

WHAT CHANGED AND WHY
--------------------
v2.7 was written while Zenodo still held version 0.5.1, which predates the
Veteran-cohort replication panel. It therefore had to say, in bold, that the
deposited version does not contain the panel, and point the panel at a git tag
instead. That was honest but weak: a reviewer resolving the DOI would land on a
package without the last three rounds of work.

Version 0.8.1 was minted on 2026-12-01 from tag v0.8.1-zenodo-archive-v2.7, whose
.zenodo.json was first corrected to describe the Veteran panel. The deposit now
contains the panel, the merged 44-cell table, the leave-one-out tables and every
script.

Three sentences therefore change, and only those three:
  1. version 0.5.1 -> 0.8.1, with its DOI, byte count and MD5;
  2. the bold "that frozen version predates the panel" warning becomes a
     statement that 0.5.1 is superseded lineage, which is now the true relation;
  3. the tag pointer moves to the tag the DOI was actually minted from, and says
     which manuscript version is inside the archive.

DESIGN GUARD
------------
Every identifier below is read from draft/manuscript/submission/zenodo_deposit.json,
which is itself reconciled against an unauthenticated GET of
https://zenodo.org/api/records/<id>. Nothing is typed into this file. Each anchor
must match the v2.7 text exactly once, so a future edit to that paragraph fails
loudly here instead of silently leaving a stale DOI in the manuscript.

Run: python3 config/build_submission_v28.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft" / "manuscript" / "submission"
NAME = "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission"
SRC = SUB / ("%s_v2.7.md" % NAME)
OUT = SUB / ("%s_v2.8.md" % NAME)
DEP = json.loads((SUB / "zenodo_deposit.json").read_text(encoding="utf-8"))


def log(msg: str) -> None:
    print(msg)


doi = DEP["doi"]
version = DEP["version"]
nbytes = DEP["file"]["bytes"]
checksum = DEP["file"]["zenodo_checksum"].split(":", 1)[-1]
tag = DEP["tag"]
prev_doi = DEP["previous_version"]["doi"]
prev_ver = DEP["previous_version"]["version"]

if DEP["status"] != "published" or not DEP["submitted"]:
    sys.exit("ABORT: the deposit record is not published")
if not doi.startswith("10.5281/zenodo.") or not DEP["conceptdoi"].startswith(
        "10.5281/zenodo."):
    sys.exit("ABORT: deposit record has no usable DOI")
if nbytes <= 0 or len(checksum) != 32:
    sys.exit("ABORT: deposited file size/checksum look wrong")

src = SRC.read_text(encoding="utf-8")
out = src

# ---------------------------------------------------------------------------
# 1. version, DOI, byte count, checksum
# ---------------------------------------------------------------------------
A1 = ("for the Layer 1\u20132 analysis as it stood on 30 November 2026 are archived "
      "at Zenodo as version 0.5.1 (DOI `10.5281/zenodo.24673454`; archived source "
      "package, 32,021,604 bytes, MD5 `fd2e500c64b2d485a1cac43115e54513`).")
B1 = ("for the Layer 1\u20132 analysis and its Veteran-cohort replication panel are "
      "archived at Zenodo as version %s (DOI `%s`; archived source package, %s "
      "bytes, MD5 `%s`)." % (version, doi, format(nbytes, ","), checksum))
if out.count(A1) != 1:
    sys.exit("ABORT: v2.7 version/DOI anchor matched %d times" % out.count(A1))
out = out.replace(A1, B1, 1)

# ---------------------------------------------------------------------------
# 2. the superseded-version sentence
# ---------------------------------------------------------------------------
A2 = ("**That frozen version predates the Veteran-cohort panel and does not "
      "contain it.** ")
B2 = ("Version %s (DOI `%s`), cited in earlier drafts, predates that panel and is "
      "superseded. " % (prev_ver, prev_doi))
if out.count(A2) != 1:
    sys.exit("ABORT: v2.7 superseded-version anchor matched %d times" % out.count(A2))
out = out.replace(A2, B2, 1)

# ---------------------------------------------------------------------------
# 3. tag pointer
# ---------------------------------------------------------------------------
OLD_TAG = "v0.8.0-editorial-v2.7"
A3 = ("at tag `%s` (`https://github.com/yyx-4113/perioperative-ali-endotype/tree/"
      "%s`, MIT licence); that tag is the exact code state that produced every "
      "number in this manuscript." % (OLD_TAG, OLD_TAG))
B3 = ("at tag `%s` (`https://github.com/yyx-4113/perioperative-ali-endotype/tree/"
      "%s`, MIT licence), which is the exact code state that produced every number "
      "in this manuscript. The manuscript inside that archive is version 2.7; it "
      "differs from this version only in this paragraph." % (tag, tag))
if out.count(A3) != 1:
    sys.exit("ABORT: v2.7 tag anchor matched %d times" % out.count(A3))
out = out.replace(A3, B3, 1)

# ---------------------------------------------------------------------------
# 4. post-conditions: the new identifiers are present, the old claims are gone
# ---------------------------------------------------------------------------
flat = " ".join(out.split())
must = [doi, DEP["conceptdoi"], version, format(nbytes, ","), checksum, tag,
        "Version %s" % prev_ver]
missing = [m for m in must if m not in flat]
if missing:
    sys.exit("ABORT: new identifiers missing after build: %s" % missing)

forbidden = [
    "That frozen version predates the Veteran-cohort panel",
    "as it stood on 30 November 2026",
    "32,021,604",
    "fd2e500c64b2d485a1cac43115e54513",
    OLD_TAG,
]
still = [f for f in forbidden if f in flat]
if still:
    sys.exit("ABORT: v2.7 claim survived the build: %s" % still)

if out.count(doi) != 1:
    sys.exit("ABORT: version DOI appears %d times" % out.count(doi))

# the abstract must not have moved: this round changes no result
a27 = src.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
a28 = out.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
if a27 != a28:
    sys.exit("ABORT: abstract changed, but this round changes no result")
if len(a28.split()) > 300:
    sys.exit("ABORT: abstract is %d words" % len(a28.split()))

OUT.write_text(out, encoding="utf-8", newline="")
log("wrote %s" % OUT.name)
log("    deposit %s v%s -> %s (%s bytes, md5 %s)"
    % (DEP["deposition_id"], version, doi, format(nbytes, ","), checksum))
log("    supersedes %s v%s" % (prev_doi, prev_ver))
log("    archive tag = %s" % tag)
log("    abstract unchanged at %d words" % len(a28.split()))
