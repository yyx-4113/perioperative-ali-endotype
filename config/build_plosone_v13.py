"""Build the PLOS ONE v1.3 deposit-identifier derivative from v1.2 (2026-11-30).

Why this exists
---------------
v1.2 was frozen on 2026-11-27 with three items still open: the Zenodo DOI, the
author's signature and an iThenticate report. All three have since been
resolved, and leaving v1.2's status sentences in place would put statements in
the submitted file that are no longer true:

  (h) the deposit now exists -- DOI 10.5281/zenodo.24671640, published
      2026-11-30 and independently verified against the public Zenodo record
      -- so section 8 may and must cite it;
  (i) the signature was applied on 2026-11-28, and a similarity report turned
      out not to be an author-supplied PLOS ONE requirement at all (PLOS
      screens submissions itself with Crossref Similarity Check), so the
      "still outstanding" lists in the header and in Limitations item 10 are
      stale in both directions.

Design rules (identical to build_plosone_v12.py)
------------------------------------------------
* v1.0, v1.1 and v1.2 are never modified. v1.3 is generated from v1.2.
* Edits are SPAN replacements located by two unique anchors (start inclusive,
  end exclusive). Every anchor must occur exactly once, or the build aborts.
* The script proves its own blast radius: deleting the same spans from v1.2
  and v1.3 must leave identical text. Any edit outside the declared spans is
  a hard failure.
* The DOI is never invented: it is read from
  draft/manuscript/submission/zenodo_deposit.json, the artifact written from
  the deposit API response, and the build refuses to run if that record is not
  published.
* Abstract, citation numbering, reference range, `[A##]` count and word count
  are re-checked after generation.

Run: python3 config/build_plosone_v13.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.2.md"
OUT = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.3.md"
DEPOSIT = ROOT / "draft/manuscript/submission/zenodo_deposit.json"

REPO_URL = "https://github.com/yyx-4113/perioperative-ali-endotype"
RELEASE_TAG = "v0.5.0-a-route-plosone-v1.2"

dep = json.loads(DEPOSIT.read_text(encoding="utf-8"))
if dep.get("status") != "published" or not dep.get("submitted"):
    sys.exit("ABORT: the deposit record is not published (status=%r submitted=%r); "
             "a DOI may not be cited before it exists"
             % (dep.get("status"), dep.get("submitted")))
# v1.3 is frozen and pins the v0.5.0 version DOI. The authoritative record has
# since moved on twice (0.5.1, then 0.8.1), so "previous_version" no longer means
# what it meant when this builder was written. The pinned snapshot is therefore
# looked up by VERSION in the record's lineage table; reading either the current
# version or the most recent predecessor would make the historical file fail its
# own builder check.
def _lineage(ver):
    for entry in dep.get("lineage", []):
        if str(entry.get("version")) == ver:
            return entry
    return None


pinned = _lineage("0.5.0")
if not pinned or not pinned.get("file"):
    sys.exit("ABORT: the deposit record has no lineage entry for 0.5.0; v1.3 "
             "cannot be rebuilt against the DOI it actually cites")
DOI = pinned["doi"]
CONCEPT_DOI = dep["conceptdoi"]
RECORD_URL = pinned["record_url"]
FILE_BYTES = pinned["file"]["bytes"]
FILE_MD5 = pinned["file"]["zenodo_checksum"]
FILE_KEY = pinned["file"]["key"]
PUBLISHED = pinned["publication_date"]

NEW_HEADER = (
    "**PLOS ONE-formatted derivative v1.3 -- 2026-11-30.** Derived from the "
    "content-complete journal-neutral v1.0 through v1.1 and the v1.2 "
    "compliance derivative. **v1.3 changes declarations only** -- (h) section 8 "
    "now carries the Zenodo DOI and record URL of the archived release, written "
    "only after that deposit was published and independently verified against "
    "the public record; (i) the header and Limitations item 10 status sentences "
    "are brought up to the post-deposit state: the author's signature was "
    "applied to the submission letter on 2026-11-28, and no author-supplied "
    "similarity report is included because PLOS screens submitted content "
    "itself with Crossref Similarity Check (iThenticate). Nothing else changed: "
    "the abstract, scientific prose, citation numbering, reference list and "
    "every audit-labelled value are byte-identical to v1.2. **Not yet submittable: one "
    "open item remains** -- figure callouts in the body (B7), which wait on the "
    "final figure captions. See `submission_checklist.md`."
)

NEW_LIM10 = (
    "10. **Completeness of this draft.** The data-availability statement names "
    "the repository, the release tag, the MANIFEST checksums and the Zenodo DOI "
    "of the archived release, and that deposit is published and resolvable. The "
    "author's signature was applied to the submission letter on 2026-11-28. No "
    "author-supplied similarity report is included, because PLOS screens "
    "submitted content itself with Crossref Similarity Check; a report is not a "
    "submission requirement here. The automatable part of Gate D passes and its "
    "manual sign-off (competitor re-verification) is a separate step. The target "
    "journal is PLOS ONE and its format rules are applied. A verified reference "
    "list does exist (21/21 entries, section 10 and `references_verified.tsv`), "
    "but that is a metadata check, not a similarity check. Figure callouts in "
    "the body are still being added (open item B7). Single author, no external "
    "funding beyond the statement in section 8."
)

APPEND_S8 = (
    " The archived release is deposited on Zenodo under DOI `%s` (concept DOI "
    "`%s`), status published on %s. The deposit file `%s` (%s bytes, md5 `%s`) "
    "is the tagged source archive, so the DOI resolves to exactly the code and "
    "derived artefacts that the release tag names."
    % (DOI, CONCEPT_DOI, PUBLISHED, FILE_KEY, format(FILE_BYTES, ","),
       FILE_MD5.replace("md5:", ""))
)

# (start_anchor, end_anchor_exclusive, replacement | transform token)
SPANS: list[tuple[str, str, str]] = [
    ("**PLOS ONE-formatted derivative v1.2",
     "\n\n> **Status update 2026-11-27", NEW_HEADER),
    ("10. **Completeness of this draft.**", "\n\n---\n\n## 6", NEW_LIM10),
    ("**Data availability.**", "\n\n**Code availability.**", "<<APPEND_DOI>>"),
]


def apply(text: str):
    undo: list[tuple[int, int, str]] = []
    for start, end, repl in SPANS:
        if text.count(start) != 1:
            sys.exit("ABORT: start anchor %r occurs %d times (need exactly 1)"
                     % (start, text.count(start)))
        i = text.index(start)
        if text.count(end, i) < 1:
            sys.exit("ABORT: end anchor %r not found after start %r" % (end, start))
        j = text.index(end, i)
        span = text[i:j]
        new = span + APPEND_S8 if repl == "<<APPEND_DOI>>" else repl
        undo.append((i, i + len(new), span))
        text = text[:i] + new + text[j:]
    return text, undo


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    out, undo = apply(src)
    OUT.write_text(out, encoding="utf-8")

    back = out
    for i, j, original in reversed(undo):
        back = back[:i] + original + back[j:]
    if back != src:
        a, b = src.split("\n\n"), back.split("\n\n")
        k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), None)
        sys.exit("ABORT: text changed outside the declared spans (first "
                 "divergent block %s)\n--- v1.2 ---\n%s\n--- back ---\n%s"
                 % (k, a[k][:400] if k is not None else "",
                    b[k][:400] if k is not None else ""))

    problems = []
    if src.count("[A") != out.count("[A"):
        problems.append("[A##] token count changed %d -> %d"
                        % (src.count("[A"), out.count("[A")))
    if re.search(r"\[R\d+\]", out):
        problems.append("residual [Rxx] token")
    abs_src = src.split("## Abstract")[1].split("---")[0]
    abs_out = out.split("## Abstract")[1].split("---")[0]
    if abs_src != abs_out:
        problems.append("abstract changed")
    words = len(re.findall(r"\S+", abs_out))
    if words > 300:
        problems.append("abstract %d words > 300" % words)
    body = out.split("## 1. Introduction")[1].split("## 10. References")[0]
    cites = sorted({int(x) for x in re.findall(r"\[(\d+)\]", body)})
    if cites != list(range(1, 22)):
        problems.append("body citations not 1..21: %s" % cites)
    if out.count(DOI) != 1:
        problems.append("DOI %s occurs %d times (expected exactly 1)"
                        % (DOI, out.count(DOI)))
    if REPO_URL not in out or RELEASE_TAG not in out:
        problems.append("repository URL or release tag missing")
    stray = set(re.findall(r"10\.5281/zenodo\.\d+", out)) - {DOI, CONCEPT_DOI}
    if stray:
        problems.append("Zenodo DOIs outside the deposit record: %s" % sorted(stray))
    if problems:
        sys.exit("ABORT: " + "; ".join(problems))

    allow_hash = hashlib.sha256(
        "\n".join(sorted(s + "||" + e for s, e, _ in SPANS)).encode()
    ).hexdigest()
    body_words = len(re.findall(r"\S+", out.split("## 1. Introduction")[1]))
    print("OK: v1.3 written to", OUT.relative_to(ROOT))
    print("  spans replaced:", len(SPANS))
    print("  span allow-list sha256:", allow_hash[:16], "(entries: %d)" % len(SPANS))
    print("  doi:", DOI, "| concept:", CONCEPT_DOI, "| status:", dep["status"])
    print("  abstract words:", words)
    print("  [A##] tokens:", out.count("[A"), "(v1.2:", src.count("[A"), ")")
    print("  body citations: 1..21 intact")
    print("  body word count (post-section-1):", body_words)


if __name__ == "__main__":
    main()
