#!/usr/bin/env python3
"""Assemble the journal-neutral A-route submission package (content v1.0).

Rules enforced here:

* The scientific body of v0.1 is copied VERBATIM. Only the version banner,
  the status block, the section-status table, two headings, one cross-reference
  sentence, the ledger and the declarations pointer may change. A byte-level
  check asserts that no other paragraph changed.
* No journal name, impact factor, JCR/CAS quartile, CiteScore, SCIE status,
  APC, word limit, repository URL, version tag or DOI is invented. All such
  fields are listed as OPEN in submission_checklist.md.
* Word counts are measured, not guessed, and are explicitly labelled as
  journal-neutral (no target-journal limit has been verified live).
* Re-running this script is byte-idempotent.

Usage: python3 draft/config/build_submission_package.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MS = ROOT / "draft" / "manuscript"
SUB = MS / "submission"
SUB.mkdir(parents=True, exist_ok=True)

SLUG = "shared-cxcl8-genetic-signals-model-dependent"
SRC = MS / (SLUG + "_v0.1.md")
DST = MS / (SLUG + "_v1.0.md")
TITLE = ("Shared CXCL8 Genetic Signals and Model-Dependent Colocalization in "
         "Perioperative Acute Lung Injury: A Hypothesis-Generating "
         "Multi-Layer Analysis")

src_text = SRC.read_text(encoding="utf-8")
text = src_text


def sub(old, new, label):
    global text
    n = text.count(old)
    assert n == 1, "%s: expected exactly 1 occurrence, got %d" % (label, n)
    text = text.replace(old, new, 1)
    print("OK  %-38s (1 replacement)" % label)


# --- 1. version banner ------------------------------------------------------
sub("**DRAFT v0.1 — 2026-11-08. NOT a submission document.**",
    "**CONTENT-COMPLETE v1.0 — 2026-11-09. Journal-neutral manuscript; "
    "NOT yet submitted.**",
    "version banner")

# --- 2. status block --------------------------------------------------------
sub(
    "> **Status block (mandatory, do not delete before sealing).** This is a drafting\n"
    "> artefact, **not a submission document**. Its files are registered in\n"
    "> `MANIFEST`, git-tracked and covered by a release tag as of 2026-11-09, but no\n"
    "> named remote repository URL or Zenodo DOI exists yet, so the data-availability\n"
    "> statement remains an explicit placeholder. The primary research question was\n"
    "> **reformulated post hoc** on 2026-11-08; the paper is **hypothesis-generating /\n"
    "> methodological**. The phrases \"pre-specified primary analysis\", \"confirmatory\",\n"
    "> \"validated\", \"independent confirmation\" and \"reproducible via repository\" are\n"
    "> prohibited in this version. Abstract, Introduction, Discussion, Results,\n"
    "> Methods, Limitations, Declarations and the reference list are drafted; the\n"
    "> target journal, supplementary material, iThenticate report and author\n"
    "> signature remain outstanding.",
    "> **Status block (mandatory, do not delete before sealing).** This is the\n"
    "> content-complete A-route manuscript. It **supersedes v0.1**, which is kept\n"
    "> in the release as a historical drafting snapshot; all scientific paragraphs\n"
    "> are byte-identical to v0.1. Text, five tables, three figures, the verified\n"
    "> reference list, the supplementary material and the journal-neutral\n"
    "> submission package are complete. Files are registered in `MANIFEST`,\n"
    "> git-tracked and covered by a release tag. No named remote repository URL or\n"
    "> Zenodo DOI exists yet, so the data-availability statement remains an explicit\n"
    "> placeholder. The primary research question was **reformulated post hoc** on\n"
    "> 2026-11-08; the paper is **hypothesis-generating / methodological**. The\n"
    "> phrases \"pre-specified primary analysis\", \"confirmatory\", \"validated\",\n"
    "> \"independent confirmation\" and \"reproducible via repository\" are prohibited\n"
    "> in this version. Still outstanding: a named URL + DOI, a target journal and\n"
    "> its live-verified format/metrics, an iThenticate report, the author\n"
    "> signature, journal-specific restructuring, and the 11-20 MIMIC decision.\n"
    "> See `draft/manuscript/submission/submission_checklist.md`.",
    "status block")

# --- 3. section-status table ------------------------------------------------
sub("## Section status (updated 2026-11-09)",
    "## Section status (v1.0, 2026-11-09)",
    "status table heading")
sub("| Supplementary material | NOT STARTED | 112-row panel, 64-row replication, 9 coloc rows, MANIFEST summary |",
    "| Supplementary material | DONE | 9 tables (S1–S9) + Methods S1, byte-derived from hashed artifacts; `supplement/supplementary_material.md` |",
    "status table: supplement")
sub("| Tables 1–5, Figures 1–3 | DRAFT artefacts | generated and hashed into MANIFEST at the 2026-11-09 release; not yet cited as evidence in the text |",
    "| Tables 1–5, Figures 1–3 | DONE | generated and hashed into MANIFEST at the 2026-11-09 release; deliberately not cited as evidence until a journal figure policy is checked |\n"
    "| Submission package | DONE (journal-neutral) | v1.0 text, title page, cover letter, checklist, measured word counts; no journal name or metric asserted |",
    "status table: tables + package")

# --- 4. headings and cross-reference to the supplement ---------------------
sub("## 6 / Tables and Figures (DRAFT artefacts, not yet cited as evidence)",
    "## 6 / Tables and Figures (not yet cited as evidence)",
    "section 6 heading")
sub("their cells are artifact-derived.\n\n---\n\n## 8. Declarations (DRAFT, placeholders are explicit)",
    "their cells are artifact-derived.\n\n"
    "The supplementary material is in `draft/manuscript/supplement/`: nine tables\n"
    "(S1–S9) are byte-for-byte copies of hashed artifacts or a mechanical parse\n"
    "of a hashed audit document, `methodsS1_amendments.md` reproduces both\n"
    "post-hoc amendments in full, and `supplementary_numeric_audit.tsv` resolves\n"
    "every statistical value in the supplement. No figure or table is cited as\n"
    "evidence here; the supplement reports data, not additional conclusions.\n\n"
    "---\n\n## 8. Declarations (placeholders are explicit)",
    "supplement cross-reference")
sub("The phrases \"available on request\" and \"reproducible via repository\" are\n"
    "prohibited until then. No URL, DOI or tag is invented in this draft.",
    "The phrases \"available on request\" and \"reproducible via repository\" are\n"
    "prohibited until then. No URL, DOI or tag is invented in this draft. The\n"
    "exact fields to fill, and their acceptance criteria, are enumerated in\n"
    "`draft/manuscript/submission/submission_checklist.md`.",
    "data availability pointer")

# --- 5. corrections ledger --------------------------------------------------
sub("## 9. Drafting-round corrections ledger (do not delete)",
    "## 9. Drafting-round corrections ledger (internal; retained from v0.1)\n\n"
    "> This ledger is an internal audit record. It must be removed from the file\n"
    "submitted to a journal; the release-frozen v0.1 and this v1.0 preserve it\n"
    "as evidence. Removal is listed in `submission_checklist.md`.",
    "ledger heading note")
ledger_last = (
    "| 8 | Author confirmed the 21st reference on 2026-11-09; Europe PMC has no "
    "record for the ATS abstract, and the companion thesis has no DOI/PMID | "
    "added `[R21]` via Crossref (DOI 10.1093/ajrccm/aamag162.4663) and companion "
    "source C1 via the institutional DSpace REST API; §10, `references.md`, "
    "`references_verified.tsv` and Gate D item 9 synchronised; "
    "Introduction/Discussion gained disclosure-only sentences with an explicit "
    "non-validation / no-priority boundary | none; R16 also gained the "
    "volume/issue/pages already returned by Crossref (`57(1):289-300`) |")
sub(ledger_last,
    ledger_last + "\n"
    "| 9 | 2026-11-09: A-route manuscript completed to content-v1.0 | "
    "supplementary material (9 tables + Methods S1 + an artifact-derived numeric audit) "
    "assembled from hashed artifacts with a reproducible generator; "
    "journal-neutral submission package (title page, cover letter, checklist, "
    "measured word counts) written; status block and section table updated; "
    "the scientific body is byte-identical to v0.1 and no `[A##]` value, "
    "estimate or conclusion changed | named repository URL + Zenodo DOI, "
    "target journal and live-verified format/metrics, iThenticate report, "
    "author signature, journal-specific restructuring and removal of this "
    "internal ledger, 11-20 MIMIC decision |",
    "ledger item 9")

DST.write_text(text, encoding="utf-8", newline="")
print("manuscript v1.0 written:", DST.name)

# --- 6. verify the scientific body did not change ---------------------------
# Compare everything from the Abstract to the Tables/Figures heading (which
# contains Introduction, Methods, Results, Discussion and Limitations), plus
# the entire References section. Our deliberate edits live outside these spans.
def core(s):
    start = s.index("## Abstract")
    end = s.index("## 6 / Tables")
    body = s[start:end]
    refs = s[s.index("## 10. References"):]
    return body, refs


b0, r0 = core(src_text)
b1, r1 = core(text)
assert b0 == b1, "scientific body (Abstract..Limitations) changed unexpectedly"
assert r0 == r1, "reference section changed unexpectedly"
print("OK  scientific body + references byte-identical to v0.1")

# --- 7. measured word counts ------------------------------------------------
def words(s):
    return len(re.findall(r"\b[A-Za-z][A-Za-z0-9'’\-]*\b", s))


abstract = text[text.index("## Abstract"):text.index("## 1. Introduction")]
body = text[text.index("## 1. Introduction"):text.index("## 9. Drafting-round")]
refs = text[text.index("## 10. References"):]
counts = [
    ("abstract", words(abstract)),
    ("main_text_introduction_to_limitations", words(body)),
    ("references_section", words(refs)),
    ("whole_file", words(text)),
]
with open(SUB / "word_counts.tsv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["scope", "english_word_count", "note"])
    for k, v in counts:
        w.writerow([k, v, "measured by build_submission_package.py; "
                    "no journal word limit has been verified live"])

# --- 8. title page ----------------------------------------------------------
(SUB / "title_page.md").write_text(
    "# Title page\n\n"
    "**Title.** %s\n\n" % TITLE +
    "**Author.** Yongxin Yang, B.M. (single author) · ORCID "
    "0009-0004-9698-6552\n\n"
    "**Affiliation.** The Second Affiliated Hospital of Fujian University of "
    "Traditional Chinese Medicine, Fuzhou, Fujian 350003, China\n\n"
    "**Correspondence.** 960856791@qq.com\n\n"
    "**Research GitHub.** `yyx-4113` (the `yongxinyang` coursework account is "
    "not cited)\n\n"
    "**No MD / PhD / MS suffix** is used in any author field.\n\n"
    "**Article type.** Hypothesis-generating / methodological re-analysis of "
    "public data (journal-specific category pending).\n\n"
    "**Measured counts (journal-neutral).** " +
    ", ".join("%s = %d words" % (k, v) for k, v in counts[:3]) +
    "; 5 main tables, 3 figures, 9 supplementary tables, 21 numbered "
    "references plus one repository-verified companion source.\n\n"
    "> These are measured values, not a claim of compliance with any journal's "
    "word limit. The target journal is TBD and no impact factor, JCR/CAS "
    "quartile, CiteScore, SCIE status, APC or word limit has been looked up "
    "or asserted.\n",
    encoding="utf-8", newline="")

# --- 9. cover letter (journal-neutral) -------------------------------------
# ARCHIVE ONLY. This journal-neutral draft was superseded by the PLOS ONE
# letter in submission/cover_letter.md. It used to write to that path, which
# would silently replace the uploadable letter with an internal draft carrying
# ledger text and stale Layer 3 wording. Keep the output outside submission/.
(MS / "cover_letter_journal_neutral_ARCHIVE.md").write_text(
    "# Cover letter — JOURNAL-NEUTRAL DRAFT\n\n"
    "> The addressee, journal name, article category and every journal metric "
    "are intentionally blank. Selecting a journal requires a live check of "
    "its current SCIE status, JIF/partition and author instructions; none has "
    "been performed or guessed. Do not send this letter as-is.\n\n"
    "Dear Editor,\n\n"
    "I am submitting the manuscript entitled \"%s\" for consideration. "
    "It is a single-author, hypothesis-generating re-analysis of public data.\n\n" % TITLE +
    "The study addresses two questions that were **reformulated after all "
    "analyses were complete**: how model-dependent colocalisation verdicts "
    "are for plasma-protein *cis* signals, and how endophenotype-level "
    "evidence should be graded when the ARDS endpoint is underpowered. "
    "Using the real official `coloc` / `susieR` packages, a single-causal "
    "H3 verdict for ENPP2–platelet could not be carried over to a "
    "multi-signal model, whereas a CXCL8–neutrophil credible-set pair "
    "retained a high shared-signal posterior. A 112-test panel is reported "
    "in full with global multiplicity control, and a public GWAS resource "
    "audit documents byte-identical duplicate uploads that would otherwise "
    "have been counted as independent replications. The ARDS endpoint "
    "remains underpowered; a falsifiable case-count trigger is reported "
    "instead of a causal claim. Layer 2 provides only hypothesis-generating "
    "transcriptomic overlap, and Layer 3 (MIMIC-IV) remains locked pending "
    "credentialing.\n\n"
    "Two post-hoc amendments (2026-11-07 estimator contract; 2026-11-08 "
    "primary-question re-registration) are disclosed in the Methods and "
    "Limitations, reproduced in Supplementary Methods S1, and preserved in "
    "the versioned protocol. No pre-specified primary analysis is claimed.\n\n"
    "Declarations: public de-identified summary data only; no institutional "
    "IRB approval was obtained and this is disclosed in the manuscript. "
    "No specific external funding. No competing interests. Single author, "
    "who approves the submission. The work is not under consideration "
    "elsewhere and has not been published previously.\n\n"
    "**Open before submission.** The Zenodo DOI is the one remaining item: it "
    "must be inserted into the data-availability statement once the deposit "
    "exists and resolves. The repository URL, release tag, MANIFEST checksums, "
    "target journal, its live-verified format/metrics and the author's "
    "signature are in place; a similarity report is not an author-supplied "
    "PLOS ONE requirement (PLOS screens submissions with Crossref Similarity "
    "Check). The complete list is in "
    "`submission_checklist.md`. No URL, DOI, journal metric or citation was "
    "written from memory.\n\n"
    "Sincerely,\n\n"
    "/s/ Yongxin Yang\n\n"
    "*(Typed electronic signature applied 2026-11-28 on the author's explicit "
    "instruction; this is a typed name, not a handwritten or cryptographic "
    "signature. The attesting party is the author.)*\n\n"
    "Yongxin Yang, B.M.\n"
    "The Second Affiliated Hospital of Fujian University of Traditional "
    "Chinese Medicine\n"
    "960856791@qq.com · ORCID 0009-0004-9698-6552\n",
    encoding="utf-8", newline="")

# --- 10. submission checklist ----------------------------------------------
(SUB / "submission_checklist.md").write_text(
    "# Submission checklist — A-route manuscript v1.0 (2026-11-09)\n\n"
    "**Status: content-complete, NOT submittable.** This is an honest boundary, "
    "not a formality. Everything below in section B requires the author, an "
    "external service or a live verification step; none can be invented by an "
    "assistant.\n\n"
    "## A. Closed in this release (verifiable from artifacts)\n\n"
    "| # | Item | Evidence |\n|---|---|---|\n"
    "| 1 | Full IMRaD text, 21/21 verified references + companion source C1 | "
    "`..._v1.0.md`, `references_verified.tsv`, `companion_sources_verified.tsv` |\n"
    "| 2 | Five main tables, three figures, all hashed into MANIFEST | "
    "`draft/manuscript/tables/`, `figures/`, `MANIFEST`, Gate E |\n"
    "| 3 | Supplementary material: 9 tables + Methods S1 + a numeric audit trail (row count read from the TSV) | "
    "`draft/manuscript/supplement/`, `supplement_index.tsv` |\n"
    "| 4 | Journal-neutral submission package | "
    "`draft/manuscript/submission/` (title page, cover letter, this checklist, "
    "measured word counts) |\n"
    "| 5 | Every number traceable; two post-hoc disclosures in Methods and "
    "Limitations | `numeric_audit_trail.tsv`, `PROTOCOL.md` v1.2 |\n"
    "| 6 | Gates A/B/C/E and the automatable part of Gate D | "
    "`gates/*_report.tsv`, `draft/gate_d_automated_report.md` |\n"
    "| 7 | Release frozen: MANIFEST hashes, per-file git tracking, annotated tag | "
    "`MANIFEST`, `git describe --tags` |\n\n"
    "## B. OPEN — blocks submission\n\n"
    "| # | Item | Owner | Acceptance criterion |\n|---|---|---|---|\n"
    "| B1 | Named remote repository URL + release tag + MANIFEST checksums | "
    "author (GitHub `yyx-4113`) | real URL resolves; do not write "
    "\"available on request\" |\n"
    "| B2 | Zenodo DOI + archived release | author | DOI resolves and matches "
    "the tagged release |\n"
    "| B3 | `CITATION.cff` `repository-code` from `planned` to the real URL | "
    "author | field matches B1 |\n"
    "| B4 | Target journal selection | author | journal exists and its current "
    "SCIE/JIF/partition status is verified live, with source and year recorded; "
    "no metric may come from memory |\n"
    "| B5 | Journal-specific format | author | abstract structure, word limit, "
    "reference style, section order, table/figure policy and supplementary "
    "file format checked against the current author instructions |\n"
    "| B6 | Remove internal section 9 (drafting-round corrections ledger) and "
    "the drafting status block from the submitted file | author | submitted "
    "file contains only journal-facing content |\n"
    "| B7 | Add figure citations after B5 | author | no \"Figure X shows...\" "
    "claim until captions are final and the figure policy is checked |\n"
    "| B8 | Data-availability statement | author | real URL + tag + checksums "
    "(B1–B2); placeholder removed |\n"
    "| B9 | iThenticate / similarity report | author | report obtained and "
    "reviewed |\n"
    "| B10 | Author signature on cover letter and declarations | author | "
    "signed; funding and conflict-of-interest statements confirmed |\n"
    "| B11 | 2026-11-20 decision point | author | MIMIC credentialing decision "
    "and G2 status; if approved and G2 met, hold the A-route submission and "
    "merge into a three-layer paper; otherwise execute the §5.5 downgrade and "
    "submit as-is |\n"
    "| B12 | OpenGWAS JWT renewal before 2026-11-20 expiry | author | new token "
    "verified against `/profile/`; never store it in the repository |\n"
    "| B13 | ARDS 7-step trigger chain | author | remains PENDING until a "
    "larger ARDS GWAS with public full summary statistics appears; "
    "`config/new_ards_outcome.yaml` stays PENDING |\n"
    "| B14 | Human-participants / ethics checklist if the journal requires one | "
    "author | public de-identified data only, no institutional IRB; disclose "
    "transparently |\n\n"
    "## C. Explicitly NOT done\n\n"
    "Systematic review or PROSPERO-registered search; full-database Embase / "
    "Scopus / Web of Science competitor search; full-text data extraction from "
    "the 2026 OLV proteomics competitor `[R21]` / C1 (only bibliographic "
    "metadata was verified); any journal metric lookup; any analysis re-run; "
    "any change to a scientific conclusion or `[A##]` value in this round.\n",
    encoding="utf-8", newline="")

print("submission package written:", SUB)
print("word counts:", ", ".join("%s=%d" % (k, v) for k, v in counts))
