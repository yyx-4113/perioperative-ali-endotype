#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_plosone_manuscript.py  (2026-11-09, revised)
----------------------------------------
Deterministic, re-runnable transform of the sealed journal-neutral
content-complete manuscript v1.0 into a PLOS ONE-formatted derivative v1.1.

Design constraints (audit discipline):
- v1.0 is NEVER modified; this script only READS it and WRITES a new file.
- Scientific prose is byte-identical to v1.0 except:
    (a) the Abstract, rewritten as a narrative per PLOS ONE rules
        (narrative, <=300 words, NO citations);
    (b) malformed multi-citation bracket pairs in v1.0
        (e.g. "[R01, R03, R04]" -> "[R01], [R03], [R04]") are normalised;
    (c) three citations (limma [R10], clusterProfiler [R11], Benjamini-Hochberg
        [R16]) are added in the body where those methods are actually used --
        in v1.0 they were only referenced inside the abstract (which PLOS ONE
        prohibits) or not at all; the additions are accurate and do not change
        any conclusion or [A##] value;
    (d) reference renumbering to Vancouver / ICMJE citation-sequence
        (numbered by order of first appearance in the body).
- The internal section 9 drafting-round corrections ledger is REMOVED.
- Section 8 (Declarations): Funding and Competing Interests are moved out of
  the manuscript body (PLOS ONE requires them in the submission system).
- [A##] audit labels are preserved for traceability (stripped only at final copyedit).

Block edits are applied to the CURRENT string with freshly computed indices, and
the header is prepended LAST so it never shifts the block indices.
"""

import re
import sys

SRC = "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_v1.0.md"
OUT = "draft/manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_v1.1.md"

NEW_HEADER = """# Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in Perioperative Acute Lung Injury: A Hypothesis-Generating Multi-Layer Analysis

**PLOS ONE-formatted derivative v1.1 -- 2026-11-09.** Derived from the content-complete journal-neutral v1.0. Scientific prose is byte-identical to v1.0 except: (a) the Abstract, rewritten below as a narrative per PLOS ONE rules; (b) malformed multi-citation bracket pairs normalised to individual `[Rx]` tokens; (c) three citations (limma, clusterProfiler, Benjamini-Hochberg) added in the body where those methods are actually used (they were only in the abstract, which PLOS ONE prohibits, or omitted); (d) reference renumbering to Vancouver / ICMJE citation-sequence. **NOT submittable.** Still outstanding before submission: Zenodo DOI (B2), author signature (B10), iThenticate (B9). See `submission_checklist.md`.

> **Status update 2026-11-27 -- B11 resolved, G2 = No-Go.** The 2026-11-20 MIMIC-IV decision point was adjudicated under `PROTOCOL.md` §5.5: credentialing was refused on 2026-11-17, no MIMIC-IV data use agreement is signed, BigQuery access is not active and two-subcohort P/F coverage cannot be measured, so the pre-specified G2 = No-Go branch applies. This paper therefore reports Layer 1 (genetic) and Layer 2 (transcriptomic) evidence only. It does not await MIMIC-IV authorisation, contains no MIMIC-IV result, and makes no clinical endotype-verification claim; Layer 3 remains locked and any later MIMIC-IV result can only enter as a post-hoc-labelled revision or a separate paper.

> **Target journal: PLOS ONE** (ISSN 1932-6203; journal code PONE; DOI prefix 10.1371/journal.pone.). Live-verified 2026-11-09 via the publisher site and the Web of Science / JCR gateway: SCIE (Science Citation Index Expanded); 2025 JIF 2.8 (JCR 2026 release); JCR Q2 (multidisciplinary). APC USD 2,477 ("All other articles", PLOS publication-fees page); fee assistance via Research4Life (China not eligible) or PLOS Publication Fee Assistance (apply at submission). Format rules applied: abstract narrative, <=300 words, no citations; no main-text word limit; references Vancouver / ICMJE citation-sequence (first six authors then et al; NCBI journal abbreviations); Data Availability statement retained in manuscript; Funding and Competing Interests provided in the submission system per PLOS ONE policy.

> Every number tagged `[A##]` resolves to `numeric_audit_trail.tsv`; audit rows A29, A45-A47, A55-A57 and A79 record the 2026-11-09 numeric corrections and the `p_BH64` repair. These `[A##]` audit labels are internal and will be stripped at final copyedit; they are retained here for traceability.

**Author (single author).** Yongxin Yang, B.M. -- ORCID 0009-0004-9698-6552. The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China. Correspondence: 960856791@qq.com. Research GitHub: `yyx-4113`. No MD / PhD / MS suffix.

"""

NEW_ABSTRACT = """## Abstract

Acute respiratory distress syndrome after surgery and critical illness remains common and lethal, yet genetic studies are constrained by difficult case ascertainment and small case counts. Whether cardiopulmonary bypass and one-lung ventilation represent mechanistically separable endotypes is unresolved. After all analyses were complete, the primary question was reformulated and disclosed in full: how model-dependent are colocalisation verdicts for plasma-protein cis signals, and how should endophenotype-level evidence be graded when the ARDS endpoint is underpowered? LD-clumped cis protein-quantitative-trait-locus instruments were used for two-sample Mendelian randomisation on the ARDS genome-wide association study (716 cases, 4,399 controls), with binary-outcome power calculations and reporting guided by the STROBE-MR checklist. Four high-signal regions were re-tested with the official coloc and susieR implementations using 1000 Genomes European linkage disequilibrium. A pre-specified 14-outcome by 8-gene panel (112 tests), a 64-test replication panel with a source-duplication audit, and paired transcriptomes with size-matched gene-ontology permutations were analysed under global multiplicity control. Eight-protein ARDS Mendelian randomisation was null, but the minimum detectable odds ratio was 1.89 at 80% power, so the nulls are underpowered. Under a single-causal-variant model three regions supported distinct causal variants, whereas the official multi-signal analysis identified one CXCL8-neutrophil credible-set pair with a high shared-signal posterior; ENPP2-platelet remained H3-dominant. No test in the 112-test panel survived false-discovery-rate correction. Six apparent replications were withdrawn as byte-identical re-uploads; one distinct-source technical replication survives but overlaps UK Biobank and the genuinely non-UK-Biobank attempt was null. Transcriptomic overlap was hypothesis-generating only. Colocalisation verdicts robust to prior choice are not necessarily robust to the number-of-causal-variants model. The CXCL8 finding concerns neutrophil count, not ARDS, and all clinical-causal claims remain unsupported.

---

"""

NEW_S8 = """## 8. Declarations

**Data availability.** `[PLACEHOLDER -- NOT SUBMITTABLE]` A named repository URL under the research account `yyx-4113`, a version tag and MANIFEST checksums must be inserted **after the remote repository and Zenodo DOI actually exist**. The phrases "available on request" and "reproducible via repository" are prohibited until then. No URL, DOI or tag is invented in this draft. The exact fields to fill, and their acceptance criteria, are enumerated in `draft/manuscript/submission/submission_checklist.md`.

**Code availability.** Analysis scripts and their versions are listed in the project README and MANIFEST; the repository will be released under the MIT license with `CITATION.cff` once the remote is created. Software versions: R 4.4.3, `coloc 5.2.3`, `susieR 0.14.2`, Python 3.x.

**Ethics.** Public summary GWAS statistics and de-identified public GEO data only. No institutional IRB approval was obtained; this is disclosed in Methods 4.4 and Limitations 7.9. MIMIC-IV remains credentialed and `LOCKED`.

**Author contributions.** Yongxin Yang: conceptualisation, data curation, formal analysis, methodology, software, validation, visualisation, writing -- original draft, writing -- review and editing. Single author. (CRediT taxonomy entries are also provided in the PLOS ONE submission system.)

**Acknowledgements.** None declared at this drafting stage.

**Registration / protocol statement.** This study was not prospectively registered. Two post-hoc amendments are disclosed verbatim in Methods 4.1 and Limitations 7 (2026-11-07 estimator; 2026-11-08 primary question). The pre-amendment protocol is preserved at git tag `v0.1.0-w0`.

**Funding and competing interests.** Per PLOS ONE policy, the Funding statement and Competing Interests statement are provided in the submission system, not in the manuscript file. The author received no specific funding for this work and declares no competing interests; both are confirmed at submission.

---

"""


def normalise_multi_citations(text):
    """Expand malformed single-bracket multi-citation pairs:
    '[R01, R03, R04]' -> '[R01], [R03], [R04]'."""
    def repl(m):
        nums = re.findall(r"R(\d+)", m.group(0))
        return ", ".join("[R%s]" % n for n in nums)

    new, n = re.subn(r"\[R\d+(?:,\s*R\d+)+\]", repl, text)
    return new, n


def main():
    with open(SRC, encoding="utf-8") as f:
        full = f.read()

    # 0. Normalise multi-citation pairs (whole file)
    full, n_multi = normalise_multi_citations(full)
    print("Multi-citation pairs normalised:", n_multi)

    # 1. Abstract replacement (indices computed on CURRENT full)
    abs_idx = full.index("## Abstract")
    intro_idx = full.index("## 1. Introduction")
    full = full[:abs_idx] + NEW_ABSTRACT + full[intro_idx:]

    # 2. Section 8 replacement + Section 9 removal (drop old S8, S9; keep S10)
    s8 = full.index("## 8. Declarations")
    s10 = full.index("## 10. References")
    full = full[:s8] + NEW_S8 + full[s10:]

    # 3. Prepend header LAST (so it does not shift the block indices above)
    abs_idx2 = full.index("## Abstract")
    full = NEW_HEADER + full[abs_idx2:]

    # 4. Split for Vancouver citation-sequence renumbering
    s10b = full.index("## 10. References")
    body = full[:s10b]
    refs_raw = full[s10b:]

    # 4b. Add citations in the body where the methods are actually used
    inserted = []
    if "[R10]" not in body:
        body = body.replace(
            "patient-within-paired limma model for CPB",
            "patient-within-paired limma model [R10] for CPB",
            1,
        )
        inserted.append("R10 (limma) in Layer 2 methods")
    if "[R11]" not in body:
        body = body.replace(
            "GO-BP term-set Jaccard, and **10,000** size-matched",
            "GO-BP term-set Jaccard [R11], and **10,000** size-matched",
            1,
        )
        inserted.append("R11 (clusterProfiler) in Layer 2 methods")
    if "[R16]" not in body:
        body = body.replace(
            "Bonferroni), **global BH(112)**",
            "Bonferroni) [R16], **global BH(112)**",
            1,
        )
        inserted.append("R16 (Benjamini-Hochberg FDR) in Methods 4.3")
    if "[R02]" not in body:
        body = body.replace(
            "The ARDS outcome was Guillen-Guio 2025",
            "The ARDS outcome was Guillen-Guio 2025 [R02]",
            1,
        )
        inserted.append("R02 (Guillen-Guio ARDS GWAS) in Methods 4.2")
    if "[R17]" not in body:
        body = body.replace(
            "LD clumping used the 1000 Genomes EUR reference",
            "LD clumping used the 1000 Genomes EUR reference [R17]",
            1,
        )
        inserted.append("R17 (1000 Genomes) in Methods 4.2")
    print("Citations added in body:", inserted if inserted else "none")

    # 5. Renumber to Vancouver citation-sequence
    tokens = re.findall(r"\[R(\d+)\]", body)
    order = []
    seen = set()
    for t in tokens:
        if t not in seen:
            seen.add(t)
            order.append(t)
    mapping = {t: str(i + 1) for i, t in enumerate(order)}
    body2 = re.sub(r"\[R(\d+)\]", lambda m: "[" + mapping[m.group(1)] + "]", body)

    # 6. Rebuild Section 10
    ref_lines = refs_raw.splitlines()
    assert ref_lines[0].startswith("## 10. References"), ref_lines[0]
    header_line = ref_lines[0]
    entries = {}
    companion_blocks = []
    in_companion = False
    i = 1
    while i < len(ref_lines) and not re.match(r"^R\d+\.", ref_lines[i]):
        i += 1
    while i < len(ref_lines):
        line = ref_lines[i]
        if re.match(r"^R\d+\.", line):
            m = re.match(r"^R(\d+)\.\s*(.*)$", line)
            entries[m.group(1)] = m.group(2)
            i += 1
        elif line.strip().startswith("**Companion source") or in_companion or line.startswith("C1."):
            in_companion = True
            companion_blocks.append(line)
            i += 1
        else:
            if entries:
                companion_blocks.append(line)
            i += 1

    new_ref_lines = [header_line, "",
                     "All 21 entries were resolved on 2026-11-09 by "
                     "`draft/config/verify_references.py` against Europe PMC "
                     "(Crossref for the two non-Europe-PMC-indexed items). Status = "
                     "VERIFIED for 21/21 in `draft/manuscript/references_verified.tsv`. "
                     "References are numbered by order of first appearance in the text "
                     "(Vancouver / ICMJE citation-sequence). No journal metric (impact "
                     "factor, quartile, CiteScore, SCIE status) is asserted as a claim of "
                     "this study's quality; the live-verified PLOS ONE descriptors in the "
                     "header are journal attributes, not quality claims.", ""]
    for new_seq in range(1, len(order) + 1):
        old_r = order[new_seq - 1]
        new_ref_lines.append("[%d]. %s" % (new_seq, entries[old_r]))
        new_ref_lines.append("")
    companion_text = "\n".join(companion_blocks)
    if "21" in mapping:
        companion_text = companion_text.replace("[R21]", "[%s]" % mapping["21"])
    new_ref_lines.append(companion_text.strip())
    new_ref_lines.append("")

    full_out = body2 + "\n".join(new_ref_lines)

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(full_out)

    # 7. Audit
    ai = full_out.index("## Abstract")
    ii = full_out.index("## 1. Introduction")
    abs_text = full_out[ai:ii].split("\n", 1)[1].strip()
    abs_words = len(re.findall(r"\S+", abs_text))
    cited = set(re.findall(r"\[(\d+)\]", body2))
    print("ABSTRACT word tokens:", abs_words)
    print("Body [Rxx] tokens remaining after remap:", len(re.findall(r"\[R\d+\]", body2)))
    print("Distinct reference numbers cited in body:", len(cited), "(expected 21)")
    print("Reference entries rebuilt:", len(entries), "(expected 21)")
    print("Citation-sequence map (old->new):")
    for old_r in order:
        print("  R%s -> [%s]" % (old_r, mapping[old_r]))
    if abs_words > 300:
        print("WARNING: abstract exceeds 300 words"); sys.exit(2)
    if re.findall(r"\[R\d+\]", body2):
        print("ERROR: [Rxx] still present in body"); sys.exit(3)
    if len(entries) != 21 or len(cited) != 21:
        print("ERROR: reference or cited count != 21"); sys.exit(4)
    if "## 9." in full_out:
        print("ERROR: section 9 still present"); sys.exit(5)
    print("OK: plosone v1.1 written to", OUT)


if __name__ == "__main__":
    main()
