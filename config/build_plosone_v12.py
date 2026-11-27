"""Build the PLOS ONE v1.2 compliance derivative from v1.1 (2026-11-27).

Why this exists
---------------
v1.1 was a journal-formatting derivative: PLOS ONE rules applied, scientific
prose byte-identical to the content v1.0. Three compliance items could not be
resolved then and are resolved here:

  (e) section 8 Data availability was an explicit placeholder because the
      repository, release tag and checksums did not exist yet;
  (f) PLOS ONE's Human Participants Checklist Q3 requires the Methods to state
      the data-access window and whether authors could identify participants;
      section 4.4 stated the public/de-identified nature but not the window;
  (g) Limitations items 8 and 10 still described the pre-decision state
      ("credentialing is under review", "no target journal is selected",
      "Gate D is unsigned"), which became false once G2 = No-Go was adjudicated
      and PLOS ONE was selected.

Design rules
------------
* v1.0 and v1.1 are never modified. v1.2 is generated from v1.1.
* Edits are SPAN replacements located by two unique anchors (start inclusive,
  end exclusive). Every anchor must occur exactly once, otherwise the build
  aborts: no silent partial edits, no regex guessing at list structure.
* The script proves its own blast radius: after deleting the same spans from
  v1.1 and v1.2, the remaining text must be identical. Any edit outside the
  declared spans is a hard failure.
* Abstract, citation numbering, reference range and `[A##]` count are re-checked
  after generation.

Run: python3 config/build_plosone_v12.py
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.1.md"
OUT = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.2.md"

REPO_URL = "https://github.com/yyx-4113/perioperative-ali-endotype"
RELEASE_TAG = "v0.5.0-a-route-plosone-v1.2"

NEW_HEADER = (
    "**PLOS ONE-formatted derivative v1.2 -- 2026-11-27.** Derived from the "
    "content-complete journal-neutral v1.0 through v1.1. Scientific prose is "
    "byte-identical to v1.0 except: (a) the Abstract, rewritten as a narrative "
    "per PLOS ONE rules; (b) malformed multi-citation bracket pairs normalised "
    "to individual `[Rx]` tokens; (c) three citations (limma, clusterProfiler, "
    "Benjamini-Hochberg) added in the body where those methods are actually "
    "used; (d) reference renumbering to Vancouver / ICMJE citation-sequence. "
    "**v1.2 adds compliance declarations only** -- (e) the data-availability "
    "statement now names the real repository, release tag and MANIFEST "
    "checksums; (f) Methods 4.4 states the data-access window and the absence "
    "of identifying information, as PLOS ONE's Human Participants Checklist Q3 "
    "requires; (g) Limitations 8 and 10 status sentences are brought up to the "
    "post-No-Go, journal-selected state. **NOT submittable.** Still outstanding: "
    "Zenodo DOI (B2), author signature (B10), iThenticate (B9). See "
    "`submission_checklist.md`."
)

NEW_S44_TAIL = (
    "\n\nPublic summary statistics and de-identified GEO data were accessed for "
    "research purposes between 5 November 2026 and 9 November 2026. The author "
    "had no access to information that could identify individual participants "
    "at any point during or after data collection, and no individual-level "
    "records were obtained for any analysis reported here."
)

NEW_LIM8 = (
    "8. **Layer 3.** MIMIC-IV credentialing was refused on 17 November 2026 and "
    "no data use agreement was signed, so the pre-specified G2 = No-Go branch of "
    "the study protocol applies: Layer 3 is `LOCKED` and absent from this paper "
    "by design. There is no clinical endotype clustering, no Berlin ARDS "
    "phenotyping, no CAPS external validation and no AUC reproduction. The "
    "zero-retention rule is the reason for absence, not a quiet omission, and any "
    "future MIMIC-IV result can only enter as a post-hoc-labelled revision or a "
    "separate paper.\n"
)

NEW_LIM10 = (
    "10. **Completeness of this draft.** The data-availability statement now "
    "names the repository, the release tag and the MANIFEST checksums, but no "
    "Zenodo DOI exists yet and no iThenticate similarity report has been "
    "obtained. The automatable part of Gate D passes; its manual sign-off "
    "(similarity, competitor re-verification) is a separate step. The target "
    "journal is PLOS ONE and its format rules are applied. A verified reference "
    "list does exist (21/21 entries, section 10 and `references_verified.tsv`), "
    "but that is a metadata check, not a similarity or journal-metric check. "
    "Single author, no external funding beyond the statement in section 8."
)

NEW_S8_DATA = (
    "**Data availability.** All analysis code, derived summary statistics and "
    "audit artefacts are publicly available at `%s` under release tag `%s` "
    "(MIT licence). Every artefact is listed in `MANIFEST` with its SHA-256 "
    "checksum; `bash scripts/make_manifest.sh` regenerates that file and "
    "`Rscript gates/gate_e_repro.R` independently re-hashes every row against "
    "the git index. All inputs are public: deCODE plasma-proteome pQTL summary "
    "statistics, UK Biobank and INTERVAL plasma-proteome pQTL summary "
    "statistics, OpenGWAS/IEU GWAS summary statistics, the Guillen-Guio 2025 "
    "ARDS GWAS (GCST90700332) and public GEO transcriptome series. No "
    "individual-level or protected health data are included, and no restricted "
    "MIMIC-IV data were used." % (REPO_URL, RELEASE_TAG)
)

NEW_S8_CODE = (
    "**Code availability.** Analysis scripts, their versions and every derived "
    "artefact are in the repository above under the MIT licence, with "
    "`CITATION.cff` and the `MANIFEST` checksum list at the tagged release. "
    "Software versions: R 4.4.3, `coloc 5.2.3`, `susieR 0.14.2`, Python 3.x."
)

NEW_S8_ETHICS = (
    "**Ethics.** No human participants were recruited. Only public summary GWAS "
    "statistics and de-identified public GEO data were analysed; no institutional "
    "IRB approval was obtained or required for this re-analysis, and this is "
    "disclosed in Methods 4.4 and Limitations item 9. A completed PLOS Human "
    "Participants Research Checklist accompanies the submission. MIMIC-IV is "
    "credentialed and `LOCKED`, and no MIMIC-IV data were used."
)

# (start_anchor, end_anchor_exclusive, transform(current_span) -> replacement)
SPANS: list[tuple[str, str, str]] = [
    ("**PLOS ONE-formatted derivative v1.1",
     "\n\n> **Status update 2026-11-27", NEW_HEADER),
    ("### 4.4 Ethics and data use", "\n\n---\n\n## 5. Results", "<<APPEND44>>"),
    ("8. **Layer 3.**", "9. **Ethics.**", NEW_LIM8),
    ("10. **Completeness of this draft.**", "\n\n---\n\n## 6", NEW_LIM10),
    ("**Data availability.**", "\n\n**Code availability.**", NEW_S8_DATA),
    ("**Code availability.**", "\n\n**Ethics.**", NEW_S8_CODE),
    ("**Ethics.** Public summary", "\n\n**Author contributions.**", NEW_S8_ETHICS),
]


def locate(text: str, start: str, end: str) -> tuple[int, int]:
    if text.count(start) != 1:
        sys.exit("ABORT: start anchor %r occurs %d times (need exactly 1)"
                 % (start, text.count(start)))
    i = text.index(start)
    if text.count(end, i) < 1:
        sys.exit("ABORT: end anchor %r not found after start %r" % (end, start))
    j = text.index(end, i)
    return i, j


def apply(text: str):
    """Apply every span edit left-to-right; return (new_text, undo_list).

    undo_list holds (new_start, new_end, original_span) for each substitution,
    recorded in the coordinates of the final string. Edits always occur after
    earlier ones, so earlier ranges stay valid as the string grows or shrinks.
    """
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
        new = span + NEW_S44_TAIL if repl == "<<APPEND44>>" else repl
        undo.append((i, i + len(new), span))
        text = text[:i] + new + text[j:]
    return text, undo


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    out, undo = apply(src)
    OUT.write_text(out, encoding="utf-8")

    # ---- blast radius: undoing every declared edit must give back v1.1 ----
    back = out
    for i, j, original in reversed(undo):
        back = back[:i] + original + back[j:]
    if back != src:
        a, b = src.split("\n\n"), back.split("\n\n")
        k = next((i for i in range(min(len(a), len(b))) if a[i] != b[i]), None)
        sys.exit("ABORT: text changed outside the declared spans (first "
                 "divergent block %s)\n--- v1.1 ---\n%s\n--- back ---\n%s"
                 % (k, a[k][:400] if k is not None else "",
                    b[k][:400] if k is not None else ""))

    # ---- post-build invariants -------------------------------------------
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
    if REPO_URL not in out:
        problems.append("repository URL missing from v1.2")
    if RELEASE_TAG not in out:
        problems.append("release tag missing from v1.2")
    if problems:
        sys.exit("ABORT: " + "; ".join(problems))

    allow_hash = hashlib.sha256(
        "\n".join(sorted(s + "||" + e for s, e, _ in SPANS)).encode()
    ).hexdigest()
    print("OK: v1.2 written to", OUT.relative_to(ROOT))
    print("  spans replaced:", len(SPANS))
    print("  span allow-list sha256:", allow_hash[:16], "(entries: %d)" % len(SPANS))
    print("  abstract words:", words)
    print("  [A##] tokens:", out.count("[A"), "(v1.1:", src.count("[A"), ")")
    print("  body citations: 1..21 intact")
    print("  repo + tag embedded: yes")


if __name__ == "__main__":
    main()
