#!/usr/bin/env python3
"""Build submission v2.9: an expression-only pass over v2.8.

WHAT CHANGED AND WHY
--------------------
v2.8 is factually complete. Its remaining weakness is register: the prose reads
as machine-polished. Three fingerprints, all of which an editor would flag:

  1. Bold used as highlighting. v2.8 carries 129 bold spans, 87 of them on
     running argument, many on bare numerals ("**64**", "**3**", "**0**"). PLOS
     ONE body text bolds only run-in labels. One span per 67 words is a
     formatting tic, not emphasis, and it tells the reader which sentences to
     admire.
  2. The "X, not Y" antithesis: 30 occurrences plus 9 "rather than". Once it is
     precision; thirty times it is a verbal habit that flattens every argument
     into the same rhetorical shape.
  3. Aphorism paragraphs. "Prior robustness is not model robustness.",
     "Instrument coverage, not sample size, decides what these cells can mean."
     A standalone epigram opening a Results/Discussion paragraph reads as
     manufactured insight.

This pass strips emphasis bold everywhere except run-in labels (Author.,
Ethics., Fig 1., Table 2., S3 Table., the two post-hoc disclosure banners, the
2026-11-09 correction label); rewrites the passages that carry the antithesis or
the epigram; removes one duplicated disclosure (Limitations item 1 restated the
banner and the Methods block); merges the third verbatim copy of the ethics
statement into a pointer; and corrects the Data-availability claim that this copy
"differs only in this paragraph", which stopped being true as soon as a second
version diverged.

NOTHING NUMERIC MOVES
---------------------
The builder refuses to write unless:
  * every numeric token in the output already appears in v2.8 (no invented
    figure can enter through prose);
  * the ordered citation list `[n]` is unchanged (same references, same order);
  * the reference list, every table row, every heading and the Supporting
    Information block are byte-identical to v2.8;
  * every anchor matches exactly one unit;
  * the abstract is <= 300 words;
  * the contract phrases Gate D asserts on survive verbatim.

Run: python3 config/build_submission_v29.py
"""
from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUB = ROOT / "draft" / "manuscript" / "submission"
NAME = "model-dependent-colocalization-cxcl8-cis-pqtl-neutrophil-count_submission"
SRC = SUB / ("%s_v2.8.md" % NAME)
OUT = SUB / ("%s_v2.9.md" % NAME)
WIDTH = 78


def log(msg: str) -> None:
    print(msg)


def norm(s: str) -> str:
    return " ".join(s.split())


# ---------------------------------------------------------------------------
# 1. bold policy — run-in labels only
# ---------------------------------------------------------------------------
KEEP_LABEL = re.compile(
    r"^(Author|Affiliation|Correspondence|Data availability|Author contributions|"
    r"Acknowledgments|Funding|Competing interests|Registration|Ethics|"
    r"Post-hoc status|Power|CXCL8 interpretation|Multiplicity and replication|"
    r"Layer 2|Layer 3)\.$")
KEEP_INLINE = re.compile(r"^(Fig \d\.|Table \d\.|S\d Table\.|S1 Methods\.)")
KEEP_BANNER = re.compile(
    r"^(Methods disclosure|Limitations disclosure|Correction applied|"
    r"Document errata|Upstream `p_BH64` defect)")
KEEP_SPECIAL = {"within that pair"}


def _keep(span: str) -> bool:
    return bool(KEEP_LABEL.match(span) or KEEP_INLINE.match(span)
                or KEEP_BANNER.match(span) or span in KEEP_SPECIAL)


def debold(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*",
                  lambda m: m.group(0) if _keep(m.group(1)) else m.group(1),
                  text, flags=re.S)


raw = SRC.read_text(encoding="utf-8")
work = debold(raw)

# ---------------------------------------------------------------------------
# 2. unit model — a unit is the smallest re-flowable piece
# ---------------------------------------------------------------------------
lines = work.split("\n")
units: list[tuple[int, int]] = []
i = 0
while i < len(lines):
    if lines[i].strip() == "":
        i += 1
        continue
    s = i
    if lines[i].lstrip().startswith("|"):
        while i < len(lines) and lines[i].lstrip().startswith("|"):
            i += 1
    elif lines[i].startswith("#"):
        i += 1
    elif lines[i].startswith("> "):
        while i < len(lines) and lines[i].startswith("> "):
            i += 1
    elif re.match(r"^\d+\.\s", lines[i]):
        i += 1
        while (i < len(lines) and lines[i].strip() != ""
               and not re.match(r"^\d+\.\s", lines[i])):
            i += 1
    else:
        while (i < len(lines) and lines[i].strip() != ""
               and not lines[i].startswith(("#", "> ", "|"))
               and not re.match(r"^\d+\.\s", lines[i])):
            i += 1
    units.append((s, i))

quoted = [l for l in lines if l.startswith("> ")]
kinds = []
for s, e in units:
    b = lines[s]
    kinds.append("table" if b.lstrip().startswith("|") else
                 "heading" if b.startswith("#") else
                 "quote" if b.startswith("> ") else
                 "item" if re.match(r"^\d+\.\s", b) else "prose")


def normn(s: str) -> str:
    """Normalise a unit, healing a compound hyphen that the source line-broke."""
    return norm(re.sub(r"-\n(?=\S)", "-", s))


def body_and_prefix(idx: int) -> tuple[str, str, str]:
    """(prefix, body, suffix) where prefix/suffix are re-attached on re-flow."""
    s, e = units[idx]
    raw_unit = "\n".join(lines[s:e])
    kind = kinds[idx]
    if kind == "quote":
        return "", normn(" ".join(l[2:] for l in lines[s:e])), ">>"
    if kind == "item":
        m = re.match(r"^(\d+\.)\s+", lines[s])
        return m.group(1) + " ", normn(raw_unit[len(m.group(0)):]), ""
    return "", normn(raw_unit), ""


def reflow(idx: int, body: str) -> str:
    s, e = units[idx]
    kind = kinds[idx]
    if kind == "quote":
        return "\n".join("> " + l for l in textwrap.wrap(
            body, width=WIDTH - 2, break_long_words=False,
            break_on_hyphens=False))
    if kind == "item":
        lead = re.match(r"^(\d+\.)\s+", lines[s]).group(1) + " "
        return textwrap.fill(body, width=WIDTH, initial_indent=lead,
                             subsequent_indent=" " * len(lead),
                             break_long_words=False, break_on_hyphens=False)
    return textwrap.fill(body, width=WIDTH, break_long_words=False,
                         break_on_hyphens=False)


# ---------------------------------------------------------------------------
# 3. edits — ("frag", anchor, replacement) or ("whole", anchor, new_body)
# ---------------------------------------------------------------------------
E: list[tuple[str, str, str]] = [
    # ---------------- Abstract (whole unit) -------------------------------
    ("whole", "acute respiratory distress syndrome (ards) after surgery",
     "Acute respiratory distress syndrome (ARDS) after surgery and critical "
     "illness remains common and lethal, but genetic studies are limited by "
     "difficult case ascertainment and small case counts. Whether "
     "cardiopulmonary bypass and one-lung ventilation are separable endotypes is "
     "unresolved. The study did not address that question and analysed no "
     "perioperative patient data; it was not prospectively registered, and its "
     "primary question was reformulated post hoc, as disclosed. The question is "
     "how far colocalisation verdicts for plasma-protein *cis* signals depend on "
     "the number of causal variants assumed, and how to grade endophenotype-level "
     "evidence when the ARDS endpoint is underpowered. LD-clumped *cis* "
     "protein-quantitative-trait-locus instruments drove two-sample Mendelian "
     "randomisation against the ARDS genome-wide association study (716 cases, "
     "4,399 controls), with binary-outcome power calculations and STROBE-MR "
     "reporting. Four outcome-selected endophenotype regions were re-tested with "
     "official coloc and susieR implementations under 1000 Genomes European "
     "LD. A pre-specified 112-test endophenotype panel, a 64-test replication "
     "panel and paired transcriptomes with size-matched gene-ontology "
     "permutations were analysed under global multiplicity control. All eight "
     "proteins were null against ARDS; at 80% power the minimum detectable odds "
     "ratio was 1.89\u20132.29 by approximation, so larger effects are "
     "excluded. Under a single-causal-variant model three regions supported "
     "distinct variants, whereas multi-signal analysis identified one "
     "outcome-selected CXCL8\u2013neutrophil credible-set pair with high shared-signal "
     "posterior; ENPP2\u2013platelet remained H3-dominant. No test in that panel "
     "survived false-discovery-rate correction. In the replication panel 24 of "
     "64 rows reused a byte-identical discovery source, so 6 nominal "
     "replications traced to three OpenGWAS accession pairs were withdrawn; one "
     "distinct-source technical replication survives, overlapping UK Biobank; in "
     "a fully independent cohort, three of eleven same-analyte targets "
     "replicated nominally, one survived correction, none survived "
     "leave-one-out. Transcriptomic overlap was hypothesis-generating only, with "
     "a degenerate null. Verdicts robust across a 27-point prior grid did not "
     "survive a model change. No clinical-causal or endotype-verification "
     "claim is supported."),

    # ---------------- Introduction ----------------------------------------
    ("frag",
     "Those are protein-level observations from a separate human cohort; they "
     "make no claim about genetic instruments or colocalisation, and we do not "
     "treat them as validation of, or as priority for, any result reported here.",
     "Those are protein-level observations from a separate human cohort; they "
     "make no claim about genetic instruments or colocalisation, and are not "
     "treated here as validation of, or priority for, any result reported "
     "below."),
    ("frag",
     "Genetic evidence could in principle separate shared from "
     "context-specific mechanisms.",
     "Genetic data offer a way to separate shared from context-specific "
     "mechanisms that protein measurements alone do not."),
    ("frag",
     "The perioperative framing identifies the biological context and an unmet "
     "clinical need; it does not imply that the two surgical endotypes were "
     "tested here. We therefore reformulated the primary question after all "
     "analyses had been completed (Materials and Methods, Disclosure of post hoc "
     "amendments; Limitations) to: (i) determine whether colocalisation verdicts "
     "are model-dependent, (ii) grade the endophenotype-level evidence without "
     "upgrading it to ARDS causality, and (iii) quantify the power boundary that "
     "any future ARDS claim must cross. This paper is explicitly "
     "hypothesis-generating and methodological; it does not claim to validate "
     "two endotypes, to replicate a causal protein effect in independent "
     "samples, or to change the ARDS conclusion.",
     "The perioperative framing identifies the biological context and an unmet "
     "clinical need; it does not imply that the two surgical endotypes were "
     "tested here. The primary question was therefore reformulated after all "
     "analyses had been completed (Materials and Methods, Disclosure of post hoc "
     "amendments; Limitations) into three parts: whether colocalisation verdicts "
     "are model-dependent; how endophenotype-level evidence should be graded "
     "without upgrading it to ARDS causality; and what power boundary any future "
     "ARDS claim must cross. The paper is hypothesis-generating and "
     "methodological, and does not validate two endotypes, replicate a causal "
     "protein effect in independent samples, or change the ARDS conclusion."),

    # ---------------- Methods ---------------------------------------------
    ("frag",
     "the correct statement is that no directly usable larger ARDS GWAS exists, "
     "not that no larger GWAS exists.",
     "the precise statement is therefore that no directly usable larger ARDS "
     "GWAS exists, although larger studies do."),
    ("whole", "only public summary gwas statistics and de-identified public geo",
     "Only public summary GWAS statistics and de-identified public GEO data were "
     "analysed, involving no recruitment, specimen collection or access to "
     "identifiable individual-level data; the study was therefore not submitted "
     "for institutional review, which the author's institution does not require "
     "for secondary analyses of public, de-identified summary-level data. The "
     "source studies obtained their own ethics approvals and informed consent. "
     "MIMIC-IV access was not obtained: the PhysioNet credentialing application "
     "was declined on 17 November 2026, no data use agreement was signed, and "
     "BigQuery access was not activated. Under a pre-specified stopping rule "
     "Layer 3 remained locked; no MIMIC-IV data were used, and its absence from "
     "this paper is a data-access limitation rather than a quiet omission."),

    # ---------------- Results: colocalisation -----------------------------
    ("whole", "order follows the evidence tiers",
     "Results are ordered by evidence tier \u2014 primary, secondary, boundary, "
     "sensitivity \u2014 and all null results are retained. Fig 1 shows the two "
     "public inputs, the executed layers and the claim boundary."),
    ("frag",
     "this is reported, not hidden.",
     "it is disclosed because it conditions the SuSiE fit."),
    ("frag",
     "Accordingly, this is one shared credible-set pair, not a confirmed shared "
     "causal variant and not a region-wide H4 verdict.",
     "This is therefore one shared credible-set pair; it is neither a confirmed "
     "shared causal variant nor a region-wide H4 verdict."),
    ("frag",
     "Thus prior-robustness under a single-causal model did not imply "
     "model-robustness:",
     "Prior-robustness under a single-causal model therefore did not guarantee "
     "model-robustness:"),
    ("whole", "layer 1 provides shared causal background only",
     "Layer 1 therefore provides shared causal background only and has no "
     "discriminative power between the CPB and OLV arms; no three-layer mutual "
     "validation is claimed."),

    # ---------------- Results: replication --------------------------------
    ("frag",
     "because GlycA and HbA1c are not the same trait this is reported as a "
     "negative control",
     "because GlycA and HbA1c are not the same trait, this is reported as a "
     "negative control"),
    ("whole", "instrument coverage, not sample size, decides",
     "What these cells can mean is limited more sharply by instrument coverage "
     "than by sample size. 6 of the 11 same-analyte cells rested on a single "
     "clumped variant, so each of those estimates is one Wald ratio with no "
     "internal consistency check, and 2 of the 3 nominal hits are in that "
     "group. The remaining 5 cells carried three to five instruments and could "
     "be tested for robustness. No cell in this panel met both criteria for a "
     "usable independent replication: an estimate that survives correction and "
     "also survives removal of any single instrument."),

    # ---------------- Results: power --------------------------------------
    ("frag",
     "These nulls are therefore underpowered, not evidence of no effect; they "
     "cannot be converted into a positive ARDS claim by changing estimators.",
     "These nulls are therefore underpowered; they do not establish that there "
     "is no effect, and no change of estimator can turn them into a positive "
     "ARDS claim."),

    # ---------------- Discussion ------------------------------------------
    ("frag",
     "Prior robustness is not model robustness.",
     "Prior robustness therefore did not survive the change of model."),
    ("frag",
     "A reviewer who sees only the single-causal-variant result",
     "A reader who saw only the single-causal-variant result"),
    ("whole", "crucially, the cxcl8 pair concerns",
     "The CXCL8 pair concerns neutrophil count, not ARDS. The same region "
     "contains H3-dominant pairs, so even this result is a mixture of shared "
     "and distinct signals. It is a statement about the genetic architecture of "
     "a blood-cell trait in a region that also carries a plasma CXCL8 pQTL; it "
     "is not evidence that CXCL8 causes ARDS, and it must not be used to "
     "upgrade the ARDS MR nulls."),
    ("frag",
     "Reporting these three levels separately \u2014 ARDS underpowered null, "
     "endophenotype nominal signals with no global FDR survival, and one "
     "technical replication with an FDR-surviving q \u2014 is the main "
     "substantive reason for the paper.",
     "The main substantive contribution of the paper is that these three levels "
     "are reported separately: an underpowered ARDS null, endophenotype nominal "
     "signals with no global FDR survival, and one technical replication with an "
     "FDR-surviving q."),
    ("frag",
     "Numeric self-consistency is not correctness:",
     "Agreement between documents is not evidence that either is correct:"),

    # ---------------- Limitations -----------------------------------------
    ("whole", "**Post-hoc status.**",
     "**Post-hoc status.** Both amendments post-date the analyses they govern "
     "(estimator 2026-11-07; primary question 2026-11-08), so the paper is "
     "hypothesis-generating and methodological. A confirmatory claim would "
     "require prospective registration on independent data."),
    ("whole", "because it used only public, de-identified summary-level data",
     "**Ethics.** No institutional review was sought for secondary analysis of "
     "public, de-identified data; the basis for that decision and the "
     "originating studies' approvals are stated in Materials and Methods and "
     "repeated under Data availability."),

    # ---------------- Data availability -----------------------------------
    ("frag",
     "The manuscript inside that archive is version 2.7; it differs from this "
     "version only in this paragraph.",
     "The manuscript inside that archive is version 2.7. This copy carries the "
     "same numbers and differs from it in this paragraph and in wording only."),
]

applied = [0] * len(E)
out_units = [None] * len(units)

for idx in range(len(units)):
    prefix, body, _ = body_and_prefix(idx)
    original = body
    key = body.lower()
    for ei, (mode, anchor, repl) in enumerate(E):
        a = anchor.lower()
        if a not in key:
            continue
        if applied[ei]:
            sys.exit("ABORT: anchor matched more than one unit: %s" % anchor[:50])
        applied[ei] = 1
        body = repl if mode == "whole" else body.replace(anchor, repl, 1)
    if body != original:
        out_units[idx] = reflow(idx, body)

missed = [E[i][1] for i, v in enumerate(applied) if v == 0]
if missed:
    sys.exit("ABORT: %d anchor(s) never matched:\n  %s"
             % (len(missed), "\n  ".join(missed)))

# ---------------------------------------------------------------------------
# 4. reassemble, preserving every original separator
# ---------------------------------------------------------------------------
pieces: list[str] = []
for idx, (s, e) in enumerate(units):
    if out_units[idx] is not None:
        pieces.append(out_units[idx])
    else:
        pieces.append("\n".join(lines[s:e]))
    nxt = units[idx + 1][0] if idx + 1 < len(units) else None
    pieces.append("\n" * (nxt - e + 1) if nxt is not None
                  else ("\n" if work.endswith("\n") else ""))
out = "".join(pieces)

# ---------------------------------------------------------------------------
# 5. post-conditions
# ---------------------------------------------------------------------------
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
old_nums = set(NUM.findall(raw))
invented = sorted({n for n in NUM.findall(out) if n not in old_nums})
if invented:
    sys.exit("ABORT: numeric tokens absent from v2.8: %s" % invented)

if re.findall(r"\[(\d+)\]", raw) != re.findall(r"\[(\d+)\]", out):
    sys.exit("ABORT: citation sequence changed")

for a, b in (("## 7. References", "## Supporting Information"),
             ("## Supporting Information", None)):
    so = raw.split(a, 1)[1] if b is None else raw.split(a, 1)[1].split(b, 1)[0]
    sn = out.split(a, 1)[1] if b is None else out.split(a, 1)[1].split(b, 1)[0]
    if so != sn:
        sys.exit("ABORT: section '%s' changed" % a)
old_rows = re.findall(r"^\|.*$", raw, flags=re.M)
new_rows = re.findall(r"^\|.*$", out, flags=re.M)
if old_rows != new_rows:
    sys.exit("ABORT: table rows changed")
for h in re.findall(r"^#+ .*$", raw, flags=re.M):
    if h not in out:
        sys.exit("ABORT: heading changed or lost: %s" % h)

ab = out.split("## Abstract\n", 1)[1].split("\n## Abbreviations", 1)[0]
if len(ab.split()) > 300:
    sys.exit("ABORT: abstract is %d words" % len(ab.split()))

flat = norm(out)
for must in ("no discriminative power between the CPB and OLV arms",
             "no three-layer mutual validation",
             "hypothesis-generating, not validated",
             "No cell in this panel met both criteria",
             "Methods disclosure (post-hoc reformulation",
             "Limitations disclosure (post-hoc reformulation",
             "The manuscript inside that archive is version 2.7",
             "total cases: 1,250 European and 387 African-American"):
    if norm(must) not in flat:
        sys.exit("ABORT: contract phrase lost: %s" % must)

OUT.write_text(out, encoding="utf-8", newline="")

# ---------------------------------------------------------------------------
# 6. report
# ---------------------------------------------------------------------------
fo, fn = norm(raw), norm(out)
log("wrote %s" % OUT.name)
log("    words       %d -> %d  (%+d)" % (len(fo.split()), len(fn.split()),
                                          len(fn.split()) - len(fo.split())))
log("    abstract    %d words" % len(ab.split()))
log("    bold spans  %d -> %d" % (len(re.findall(r"\*\*(.+?)\*\*", raw, re.S)),
                                  len(re.findall(r"\*\*(.+?)\*\*", out, re.S))))
log("    ', not '    %d -> %d" % (fo.count(", not "), fn.count(", not ")))
log("    units       %d, rewritten %d" % (len(units), sum(1 for x in out_units if x)))
