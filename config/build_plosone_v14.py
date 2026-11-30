"""Build PLOS ONE v1.4 (figure callouts + concept DOI) from v1.3 (2026-11-30).

Why this exists
---------------
B7 was the last open submission item. The figures had been generated from the
sealed artefacts but the body contained no "Fig N" citation, and the caption
file was still labelled DRAFT. PLOS ONE requires (verified live from the
Submission Guidelines and Figures pages on 2026-11-30):

* figures are cited in the manuscript in ascending numeric order at first
  appearance;
* captions are inserted in the manuscript immediately after the paragraph in
  which the figure is first cited, with label "Fig N" and a <=15-word title;
* figure files are uploaded separately and their names match the label;
* captions are not embedded in the figure files or in a separate document.

At the same time the version-pinned Zenodo DOI in section 8 is replaced by the
concept DOI, so the Data Availability statement cannot go stale when a new
version of the archived package is minted. Both changes are declaration /
presentation changes: no estimate, threshold, region, test, reference or
audit-labelled value is touched.

Design rules (identical to build_plosone_v12.py / v13.py)
---------------------------------------------------------
* v1.0-v1.3 are never modified; v1.4 is generated from v1.3.
* Edits are SPAN replacements located by two unique anchors. A token instead
  of a literal replacement means "append text to the located span".
* The build proves its own blast radius: undoing the declared spans from v1.4
  must restore v1.3 byte-for-byte.
* Captions are read from the final caption file, not retyped here, so the
  manuscript and that file cannot drift. The DOI is read from the authoritative
  deposit record and must be published.

Run: python3 config/build_plosone_v14.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.3.md"
OUT = ROOT / "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.4.md"
DEPOSIT = ROOT / "draft/manuscript/submission/zenodo_deposit.json"
CAPTIONS = ROOT / "draft/manuscript/figures/figure_captions.md"

dep = json.loads(DEPOSIT.read_text(encoding="utf-8"))
if dep.get("status") != "published" or not dep.get("submitted"):
    sys.exit("ABORT: deposit record is not published; a DOI may not be cited")
CONCEPT_DOI = dep["conceptdoi"]
if not CONCEPT_DOI.startswith("10.5281/zenodo."):
    sys.exit("ABORT: no concept DOI in the deposit record")

cap_src = CAPTIONS.read_text(encoding="utf-8")
if "FINAL v1.0" not in cap_src:
    sys.exit("ABORT: caption file is not marked FINAL")


def caption(n: int) -> str:
    """Return the nth caption as a single folded line, straight from the file."""
    m = re.search(r"\*\*Fig %d\.[^\n]*(?:\n(?!\n)[^\n]*)*" % n, cap_src)
    if not m:
        sys.exit("ABORT: caption for Fig %d not found" % n)
    return re.sub(r"\s+", " ", m.group(0)).strip()


CAPS = {n: caption(n) for n in (1, 2, 3)}
for n, cap in CAPS.items():
    title = cap.split("**")[1]
    words = len(title.split())
    if words > 15:
        sys.exit("ABORT: Fig %d title has %d words (>15)" % (n, words))

NEW_HEADER = (
    "**PLOS ONE-formatted derivative v1.4 -- 2026-11-30.** Derived from v1.3. "
    "**v1.4 completes the presentation layer** -- (j) all three figures are "
    "cited in ascending order at first appearance in the Results, each "
    "caption immediately following the first citing paragraph in PLOS format "
    "`Fig N` with a <=15-word title, and upload-named `Fig1.png`-`Fig3.png` "
    "copies were added alongside the artefact-named PNGs; (k) the Data "
    "Availability statement now cites the Zenodo concept DOI rather than a "
    "version DOI, so it resolves to the newest archived version instead of "
    "pinning the paper to a superseded snapshot; (l) the status sentences "
    "reflect both changes. The abstract, citation numbering, reference list "
    "and every audit-labelled value remain byte-identical to v1.3. The automatable "
    "gates pass; competitor-status re-verification remains a manual sign-off. "
    "Audit labels in section 5 were not altered."
)

INTRO_FIG1 = (
    " Fig 1 shows the two public inputs, the executed layers and the claim "
    "boundary.\n\n" + CAPS[1] + "\n"
)

FIG2_TAIL = (
    " Fig 2 shows the official PP.H3 and PP.H4 values for all 18 evaluable "
    "credible-set pairs in this region.\n\n" + CAPS[2] + "\n"
)

FIG3_TAIL = (
    " Fig 3 shows the primary estimate and the three executed sensitivities "
    "on the same scale.\n\n" + CAPS[3] + "\n"
)

NEW_S6 = """## 6. Tables and figures

Five tables were materialised from artifacts into `draft/manuscript/tables/`;
their legends are in `table_legends.md`. They are cited in ascending order in
the Results (Tables 1-5). Three figures are cited in ascending order in section
5 as Fig 1, Fig 2 and Fig 3; each caption follows the first paragraph that
cites it, and the figure files are uploaded separately as `Fig1.png`,
`Fig2.png` and `Fig3.png`. These are byte-identical copies of the descriptive
artefact-named PNGs in `draft/manuscript/figures/`; all six are hashed into
`MANIFEST`. Figure 3 deliberately does not draw a null density: the 10,000-
permutation null distribution was not retained, only its median, 95% interval
and permutation count.

The supplementary material is in `draft/manuscript/supplement/`: nine tables
(S1-S9) are byte-for-byte copies of hashed artifacts or a mechanical parse of
a hashed audit document, `methodsS1_amendments.md` reproduces both post-hoc
amendments in full, and `supplementary_numeric_audit.tsv` resolves every
statistical value in the supplement. Tables and figures are cited as evidence
in the Results only at the tier stated there; the supplement reports data, not
additional conclusions."""

NEW_LIM10 = (
    "10. **Completeness of this draft.** The data-availability statement names "
    "the repository, the release tag, the MANIFEST checksums and the Zenodo "
    "concept DOI of the archived package, and that deposit is published and "
    "resolvable. The author's signature was applied to the submission letter "
    "on 2026-11-28. No author-supplied similarity report is included, because "
    "PLOS screens submitted content itself with Crossref Similarity Check; a "
    "report is not a submission requirement here. The automatable part of Gate "
    "D passes and its manual sign-off (competitor re-verification) is a "
    "separate step. The target journal is PLOS ONE and its format rules are "
    "applied, including figure citations in ascending order with captions in "
    "the manuscript and separately uploaded figure files. A verified reference "
    "list does exist (21/21 entries, section 10 and `references_verified.tsv`), "
    "but that is a metadata check, not a similarity check. Single author, no "
    "external funding beyond the statement in section 8."
)

# The whole Data Availability paragraph is replaced, not appended to: v1.3
# pinned release tag v0.5.0 and a version DOI, both of which become stale as
# soon as a new version is archived. The stable identifier is the concept DOI;
# the exact tag/version/file of the current deposit live in the deposit record.
NEW_S8 = (
    "**Data availability.** All analysis code, derived summary statistics and "
    "audit artefacts are publicly available at "
    "`https://github.com/yyx-4113/perioperative-ali-endotype` (MIT licence). "
    "The release tag and version corresponding to this manuscript are recorded "
    "in `submission/zenodo_deposit.json` and in the Zenodo record, rather than "
    "pinned in the manuscript text. Every artefact is listed in `MANIFEST` "
    "with its SHA-256 checksum; `bash scripts/make_manifest.sh` regenerates "
    "that file and `Rscript gates/gate_e_repro.R` independently re-hashes every "
    "row against the git index. All inputs are public: deCODE plasma-proteome "
    "pQTL summary statistics, UK Biobank and INTERVAL plasma-proteome pQTL "
    "summary statistics, OpenGWAS/IEU GWAS summary statistics, the "
    "Guillen-Guio 2025 ARDS GWAS (GCST90700332) and public GEO transcriptome "
    "series. No individual-level or protected health data are included, and no "
    "restricted MIMIC-IV data were used. The analysis package is deposited on "
    "Zenodo under concept DOI `%s`, which resolves to the most recent "
    "versioned record; the version DOI, publication date, archive filename, "
    "byte count and checksum of each version are recorded in the public Zenodo "
    "record and in `submission/zenodo_deposit.json`. The concept DOI is cited "
    "so that this statement does not go stale when a new tagged version is "
    "archived." % CONCEPT_DOI
)

# (start anchor, end anchor exclusive, replacement | append token)
SPANS: list[tuple[str, str, str]] = [
    ("**PLOS ONE-formatted derivative v1.3",
     "\n\n> **Status update 2026-11-27", NEW_HEADER),
    ("Order follows the re-registered evidence tiers",
     "\n### 5.1 Primary:", "<<INTRO_FIG1>>"),
    ("Official `coloc.susie` decomposed",
     "\n\nFor **ENPP2", "<<FIG2_TAIL>>"),
    ("CPB arm: GSE143780",
     "\n\nThree sensitivities were executed", "<<FIG3_TAIL>>"),
    ("## 6 / Tables and Figures", "\n\n---\n\n## 8. Declarations", NEW_S6),
    ("10. **Completeness of this draft.**", "\n\n---\n\n## 6", NEW_LIM10),
    ("**Data availability.** All analysis code",
     "\n\n**Code availability.**", NEW_S8),
]
APPEND = {"<<INTRO_FIG1>>": INTRO_FIG1,
          "<<FIG2_TAIL>>": FIG2_TAIL,
          "<<FIG3_TAIL>>": FIG3_TAIL}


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
        new = span + APPEND[repl] if repl in APPEND else repl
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
        sys.exit("ABORT: text changed outside declared spans (block %s)\n"
                 "--- v1.3 ---\n%s\n--- back ---\n%s"
                 % (k, a[k][:400] if k is not None else "",
                    b[k][:400] if k is not None else ""))

    problems = []
    if src.count("[A") != out.count("[A"):
        problems.append("[A##] count changed %d -> %d"
                        % (src.count("[A"), out.count("[A")))
    if re.search(r"\[R\d+\]", out):
        problems.append("residual [Rxx] token")
    for label in ("## Abstract",):
        a = src.split(label)[1].split("---")[0]
        b = out.split(label)[1].split("---")[0]
        if a != b:
            problems.append("abstract changed")
    body = out.split("## 1. Introduction")[1].split("## 10. References")[0]
    cites = sorted({int(x) for x in re.findall(r"\[(\d+)\]", body)})
    if cites != list(range(1, 22)):
        problems.append("body citations not 1..21: %s" % cites)
    body = out.split("## 1. Introduction")[1].split("## 10. References")[0]
    firsts = [body.find("Fig %d" % n) for n in (1, 2, 3)]
    if not all(x > 0 for x in firsts) or firsts != sorted(firsts):
        problems.append("figure citations not in ascending first appearance: %s" % firsts)
    for n, cap in CAPS.items():
        if out.count(cap) != 1:
            problems.append("Fig %d caption occurs %d times" % (n, out.count(cap)))
    zen = set(re.findall(r"10\.5281/zenodo\.\d+", out))
    if zen != {CONCEPT_DOI}:
        problems.append("Zenodo DOIs in body must be the concept DOI only: %s" % sorted(zen))
    if "v0.5.0-a-route-plosone-v1.2" in out or "24671640" in out:
        problems.append("stale version-pinned DOI or release tag remains")
    if "DRAFT" in out or "not yet cited" in out:
        problems.append("stale DRAFT / not-yet-cited wording remains")
    if problems:
        sys.exit("ABORT: " + "; ".join(problems))

    allow = hashlib.sha256(
        "\n".join(sorted(s + "||" + e for s, e, _ in SPANS)).encode()
    ).hexdigest()
    print("OK: v1.4 written to", OUT.relative_to(ROOT))
    print("  spans replaced:", len(SPANS))
    print("  span allow-list sha256:", allow[:16])
    print("  concept DOI:", CONCEPT_DOI)
    print("  [A##] tokens:", out.count("[A"), "(v1.3:", src.count("[A"), ")")
    print("  abstract words:", len(re.findall(r"\S+", out.split("## Abstract")[1].split("---")[0])))
    print("  figure first-appearance offsets:", firsts)
    print("  body citations: 1..21 intact")


if __name__ == "__main__":
    main()
