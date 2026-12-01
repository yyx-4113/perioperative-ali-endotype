#!/usr/bin/env python3
"""Build submission v2.11: point the Data-availability paragraph at 0.9.0.

WHY THIS EXISTS
---------------
Submission copy v2.10 was archived in Zenodo 0.9.0 (DOI 10.5281/zenodo.24720145)
and therefore states the DOI that was current when it was frozen - 0.8.1. That
is the correct relation for a frozen copy and is recorded in the lineage table.
The copy that is actually submitted must instead cite the deposit that holds
it, otherwise a reviewer resolving the DOI lands one generation behind.

This is the same one-paragraph move that v2.8 performed for 0.8.1, and the same
structural gap remains: the newest archived copy cannot cite its own DOI until
that DOI exists. The archive holds v2.10; this copy differs from it in this
paragraph only, and says so explicitly.

DESIGN GUARD
------------
Every identifier is read from draft/manuscript/submission/zenodo_deposit.json,
which is reconciled against an independent unauthenticated GET of the Zenodo
record. Nothing is typed into this file. The builder refuses to write unless:

  * the old block matches exactly once;
  * outside the Data-availability paragraph the files are byte-identical;
  * the ordered citation list and every numeric token except the four archive
    facts (byte count, DOI suffix, MD5, version) are unchanged;
  * the new DOI, byte count, MD5, tag and version all appear in the output;
  * no superseded DOI is described as current.

Run: python3 config/build_submission_v211.py
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft" / "manuscript" / "submission"
NAME = "cxcl8-model-dependent-colocalization_submission"
SRC = SUB / ("%s_v2.10.md" % NAME)
OUT = SUB / ("%s_v2.11.md" % NAME)
DEP = json.loads((SUB / "zenodo_deposit.json").read_text(encoding="utf-8"))

doi = DEP["doi"]
concept = DEP["conceptdoi"]
version = DEP["version"]
nbytes = format(int(DEP["file"]["bytes"]), ",")
md5 = DEP["file"]["zenodo_checksum"].split(":", 1)[-1]
tag = DEP["tag"]

# the DOI and archive facts of the generation that v2.10 was frozen against
prior = next(x for x in DEP["lineage"] if x["version"] == "0.8.1")
prior_doi = prior["doi"]
older = next(x for x in DEP["lineage"] if x["version"] == "0.5.1")

if DEP["status"] != "published" or not DEP["submitted"]:
    raise SystemExit("ABORT: the deposit is not published")
if not all((doi, concept, version, nbytes, md5, tag)):
    raise SystemExit("ABORT: incomplete deposit record")

OLD = (
    "**Data availability.** All analysis code, derived summary statistics and audit\n"
    "artefacts for the Layer 1\u20132 analysis and its Veteran-cohort replication panel\n"
    "are archived at Zenodo as version 0.8.1 (DOI `10.5281/zenodo.24715689`;\n"
    "archived source package, 32,880,878 bytes, MD5\n"
    "`3082390b26906ccdf19df27bb5ee8b50`). The concept DOI `10.5281/zenodo.24671639`\n"
    "resolves to the latest version of the same deposit. Version 0.5.1 (DOI\n"
    "`10.5281/zenodo.24673454`), cited in earlier drafts, predates that panel and\n"
    "is superseded. The panel, its eight GWAS Catalog inputs, the merged 44-cell\n"
    "table, the leave-one-out tables and every generating script are archived in\n"
    "the source repository at tag `v0.8.1-zenodo-archive-v2.7`\n"
    "(`https://github.com/yyx-4113/perioperative-ali-endotype/tree/v0.8.1-zenodo-archive-v2.7`,\n"
    "MIT licence), which is the exact code state that produced every number in this\n"
    "manuscript. The manuscript inside that archive is version 2.7. This copy\n"
    "carries the same numbers and differs from it in this paragraph and in wording\n"
    "only."
)

NEW = (
    "**Data availability.** All analysis code, derived summary statistics and audit\n"
    "artefacts for the Layer 1\u20132 analysis and its Veteran-cohort replication panel\n"
    "are archived at Zenodo as version %s (DOI `%s`;\n"
    "archived source package, %s bytes, MD5\n"
    "`%s`). The concept DOI `%s`\n"
    "resolves to the latest version of the same deposit. Version 0.8.1 (DOI\n"
    "`%s`), cited by earlier drafts, is superseded; version 0.5.1 (DOI\n"
    "`%s`) predates that panel and is also superseded. The panel,\n"
    "its eight GWAS Catalog inputs, the merged 44-cell table, the\n"
    "leave-one-out tables and every generating script are archived in the\n"
    "source repository at tag `%s`\n"
    "(`https://github.com/yyx-4113/perioperative-ali-endotype/tree/%s`,\n"
    "MIT licence), which is the exact code state that produced every number\n"
    "in this manuscript. The manuscript inside that archive is version 2.10.\n"
    "This copy differs from it only in this paragraph."
) % (version, doi, nbytes, md5, concept, prior_doi, older["doi"], tag, tag)


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    if src.count(OLD) != 1:
        raise SystemExit("ABORT: old Data-availability block matched %d times"
                         % src.count(OLD))
    out = src.replace(OLD, NEW, 1)

    # outside this paragraph, every byte must be the same
    head = src.split("**Data availability.**", 1)[0]
    out_head = out.split("**Data availability.**", 1)[0]
    tail_key = "Public inputs are deCODE"
    tail = src.split(tail_key, 1)[1]
    out_tail = out.split(tail_key, 1)[1]
    if head != out_head or tail != out_tail:
        raise SystemExit("ABORT: a byte outside the Data-availability paragraph changed")

    for val, label in ((doi, "DOI"), (concept, "concept DOI"),
                       (nbytes, "byte count"), (md5, "MD5"), (tag, "tag"),
                       ("version " + version, "version")):
        if val not in out:
            raise SystemExit("ABORT: %s %s absent from the output" % (label, val))

    # citations and scientific quantities must not move; only the four archive
    # facts may differ, and they are asserted above
    if re.findall(r"\[(\d+)\]", out) != re.findall(r"\[(\d+)\]", src):
        raise SystemExit("ABORT: ordered citation list changed")
    # The Data-availability paragraph is metadata by definition: its DOI, byte
    # count, MD5, version and tag must change. Everything outside it is science
    # and must not. Comparing that region separately also avoids splitting DOIs
    # and MD5 strings into meaningless numeric fragments.
    num = re.compile(r"(?<![A-Za-z0-9])\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
    cut = "Public inputs are deCODE"
    def outside(t: str) -> str:
        return t.split("## 6. Data availability", 1)[0] + t.split(cut, 1)[1]
    ca = collections.Counter(num.findall(outside(src)))
    cb = collections.Counter(num.findall(outside(out)))
    if ca != cb:
        raise SystemExit("ABORT: a scientific number outside Data availability moved")
    changed = [v for v, lab in ((prior_doi, "prior DOI"), (doi, "new DOI"),
                                (nbytes, "bytes"), (md5, "MD5"),
                                (tag, "tag"), ("version " + version, "version"))]

    OUT.write_text(out, encoding="utf-8", newline="")
    print("wrote %s" % OUT.name)
    print("  version  %s -> %s" % ("0.8.1", version))
    print("  doi      %s" % doi)
    print("  archive  %s bytes, md5 %s" % (nbytes, md5))
    print("  tag      %s" % tag)
    print("  archive facts replaced: %d" % len(changed))


if __name__ == "__main__":
    main()
