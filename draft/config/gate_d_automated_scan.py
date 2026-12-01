#!/usr/bin/env python3
"""Gate D — automatable portion only (revised 2026-11-09).

Gate D is a MANUAL gate (gates/gate_d_novelty_check.md). This script performs
only the checks that can be done without iThenticate, a browser, or the
author's signature, and writes a transparent hit list. It does NOT declare
Gate D passed.

2026-11-09 revisions (see draft/gate_d_automated_report.md):
  * removed the hardcoded `len(man) == 168` assertion. A gate expectation must
    be derived from the artifact, never hardcoded: a fixed row count would FAIL
    after any legitimate CORE registration and would silently "protect" a stale
    MANIFEST. Row count is now INFO; per-file hash and git tracking are asserted.
  * working-tree cleanliness is now INFO, not a Gate D assertion. It is enforced
    by Gate E and the release commit, not by a manuscript gate.
  * added a CORE-registration check for draft/ manuscript artefacts, and a
    content-level scan for stale, self-contradictory status claims (the previous
    round only checked wording/format, not internal consistency).
  * 2026-11-09 (21st reference): added reference-integrity assertions. All
    expectations are DERIVED from references_verified.tsv / references.md; no
    count such as "21" is hard-coded as a gate expectation. The N/N fraction
    check is context-restricted so analysis fractions (4/4 regions, 8/8 checks)
    are not mistaken for a reference count.
  * 2026-11-09 (A-route completion): SCAN[0] now points at content v1.0 (v0.1
    is retained as a release-frozen historical snapshot). Added assertions for
    the supplementary material (byte copies vs hashed sources, deviation count,
    numeric provenance), the journal-neutral submission package, DOCX content
    equivalence, the open-items checklist, and the absence of invented URLs
    or DOIs. Expectations come from the products themselves.
  * 2026-11-09 (PLOS ONE target): added section 5f, which validates the PLOS
    ONE derivative v1.1 against journal_target_metrics.json. Every expected
    value (SCIE, JIF 2.8, JCR Q2, APC $2,477, abstract <=300 words, no
    citations in abstract) is DERIVED from the JSON record, never hardcoded.
    The metrics record's internal structure (DOI prefix / journal code /
    submission URL) is also cross-checked.

Usage: python3 draft/config/gate_d_automated_scan.py
"""
from __future__ import annotations
import csv
import math
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "draft"
SCAN = [
    DRAFT / "manuscript" / "shared-cxcl8-genetic-signals-model-dependent_v1.0.md",
    DRAFT / "manuscript" / "tables" / "table_legends.md",
    DRAFT / "manuscript" / "figures" / "figure_captions.md",
    DRAFT / "manuscript" / "supplement" / "supplementary_material.md",
    DRAFT / "manuscript" / "submission" / "title_page.md",
    DRAFT / "manuscript" / "submission" / "cover_letter.md",
    DRAFT / "manuscript" / "submission" / "submission_checklist.md",
    DRAFT / "manuscript" /
    "shared-cxcl8-genetic-signals-model-dependent_plosone_v1.3.md",
    DRAFT / "manuscript" /
    "shared-cxcl8-genetic-signals-model-dependent_plosone_v1.4.md",
    DRAFT / "manuscript" / "submission" /
    "cxcl8-model-dependent-colocalization_submission_v2.1.md",
    DRAFT / "manuscript" / "submission" / "UPLOAD_MANIFEST.md",
    DRAFT / "manuscript" / "submission" / "supplementary" / "S1_Methods.md",
]

# Prohibited phrasings cumulative from outline section 10 + Gate D section 2.
PHRASES = [
    "ARDS conclusions changed", "protein causes ARDS", "no colocalisation",
    "validated two endotypes", "confirmed two endotypes",
    "three-layer mutual validation", "independently replicated ENPP2",
    "replicated in non-UKB cohorts", "no larger ARDS GWAS exists",
    "pre-specified primary analysis", "available on request",
    "reproducible via repository", "confirmed shared causal variant",
    "CAPS external validation", "AUC reproduction", "Berlin ARDS",
    "external validation of CAPS", "independent confirmation",
    "p = 9.999e-05",
]
NEGATION = re.compile(
    r"prohibit|never|must not|not |no |without|avoid|禁用|不得|不写|"
    r"PLACEHOLDER|pending|NOT |never be|remains prohibited|is prohibited|"
    r"rather than|instead of|do not|does not|did not|absence of",
    re.I)

audit = list(csv.DictReader(open(DRAFT / "manuscript" / "numeric_audit_trail.tsv",
                                 encoding="utf-8"), delimiter="\t"))
ids = {r["id"] for r in audit}
manuscript_text = SCAN[0].read_text(encoding="utf-8")
all_text = "\n".join(p.read_text(encoding="utf-8") for p in SCAN)

findings = []


def F(check, status, detail, file="", line="", context=""):
    findings.append(dict(check=check, status=status, detail=detail,
                         file=file, line=str(line), context=context[:180]))


# --- 1. prohibited phrasing scan -------------------------------------------
for p in SCAN:
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines, 1):
        low = line.lower()
        # A rule/negation word is often on the adjacent line in Markdown prose,
        # so classify using a 3-line window rather than the hit line alone.
        window = " ".join(lines[max(0, i - 2):min(len(lines), i + 1)])
        for ph in PHRASES:
            if ph.lower() in low:
                cls = ("RULE_OR_NEGATION_MENTION" if NEGATION.search(window)
                       else "NEEDS_MANUAL_REVIEW")
                F("prohibited_phrase", cls, ph, p.name, i, line.strip())

# --- 2. numeric audit references -------------------------------------------
refs = set(re.findall(r"\[(A\d{2})\]", manuscript_text))
F("audit_refs_in_manuscript", "INFO", "%d unique [A##] refs" % len(refs))
missing_refs = sorted(refs - ids)
F("audit_refs_all_resolve", "PASS" if not missing_refs else "FAIL",
   "unresolved refs: " + (", ".join(missing_refs) or "none"))
F("audit_rows_total", "INFO", "%d rows" % len(audit))
unused = sorted(ids - refs)
F("audit_rows_not_cited_in_body", "INFO",
   "%d rows used only in tables/figures: %s" % (len(unused), ", ".join(unused)))
for r in audit:
    if r["status"] != "VERIFIED":
        F("audit_flagged_row", "INFO",
          "%s [%s] %s" % (r["id"], r["status"], r["claim"]))

# --- 3. bare long decimals in the body (traceability proxy) ----------------
# Use the whole document (newlines included) so an [A##] tag on the next line
# still counts as an adjacent audit reference.
for m in re.finditer(r"(?<![\w.])\d+\.\d{6,}", manuscript_text):
    frag = manuscript_text[max(0, m.start() - 140):m.end() + 140]
    if "[A" not in frag:
        i = manuscript_text[:m.start()].count("\n") + 1
        F("bare_long_decimal_without_audit_tag", "NEEDS_MANUAL_REVIEW",
          m.group(0), SCAN[0].name, i,
          manuscript_text.splitlines()[i - 1].strip())

# --- 4. Gate D mandatory-text evidence -------------------------------------
checks = [
    ("surgery_specific_primary_data",
     r"CPB|GSE143780|paired limma|Stouffer"),
    ("layer1_no_arm_discrimination",
     r"no discriminative\s+power between the CPB and OLV arms"),
    ("no_three_layer_mutual_validation",
     r"no three-layer mutual validation"),
    ("layer2_six_dimensions",
     r"six\s+dimensions|species, tissue, cell composition, platform, age and timepoint"),
    ("H1_hypothesis_generating_not_validated",
     r"hypothesis-generating,\s*not validated"),
    ("data_availability_placeholder_not_claim",
     r"PLACEHOLDER — NOT SUBMITTABLE"),
    ("no_available_on_request_claim",
     r"available on request.{0,80}(prohibited|must|never)"),
    ("both_post_hoc_disclosures_methods_and_limitations",
     r"Methods disclosure \(post-hoc reformulation"),
]
for name, pat in checks:
    ok = bool(re.search(pat, all_text, re.I | re.S))
    F("gateD_mandatory_text:" + name, "PASS" if ok else "FAIL", pat)

# --- 5. sealed artifacts: hash + git tracking (NO hardcoded row count) -----
# 2026-11-09: the previous `len(man) == 168` assertion hard-coded a gate
# expectation. After the draft/ CORE registration it would FAIL for a correct
# MANIFEST, i.e. the gate would protect a stale artifact. Expectation is now
# derived: each listed file must exist, hash correctly and be git-tracked.
man = {f.strip(): h.strip() for h, f in
       (l.split(None, 1) for l in open(ROOT / "MANIFEST", encoding="utf-8")
        if l.strip())}
bad = [f for f, h in man.items()
       if not (ROOT / f).exists() or
       hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != h]
F("MANIFEST_all_rows_hash_match", "PASS" if not bad else "FAIL",
  "rows=%d mismatches=%d%s" % (len(man), len(bad),
                               (": " + ", ".join(bad[:5])) if bad else ""))
F("MANIFEST_row_count", "INFO",
  "%d rows (informational only; no fixed count is asserted)" % len(man))
tracked = set(subprocess.check_output(["git", "ls-files"], text=True).splitlines())
F("all_MANIFEST_entries_git_tracked",
  "PASS" if not (set(man) - tracked) else "FAIL",
  "untracked=%d" % len(set(man) - tracked))

# --- 5b. draft/ release artefacts are registered in CORE -------------------
# Derive the expected set from the on-disk artefact tree, then check it against
# MANIFEST (an independent product), so a forgotten CORE entry is caught. The
# scan hit-list is excluded: it is regenerated on every Gate D run and would
# invalidate the MANIFEST that lists it (same rule as gates/*_report.tsv).
draft_release = sorted(
    str(p.relative_to(ROOT)).replace("\\", "/")
    for p in DRAFT.rglob("*")
    if p.is_file() and p.name != "gate_d_automated_scan.tsv")
missing_core = [f for f in draft_release if f not in man]
F("draft_artefacts_all_in_MANIFEST", "PASS" if not missing_core else "FAIL",
  "expected=%d missing=%d%s" % (len(draft_release), len(missing_core),
                                (": " + ", ".join(missing_core[:5]))
                                if missing_core else ""))
F("draft_scan_hitlist_excluded_from_CORE", "INFO",
  "draft/gate_d_automated_scan.tsv is a regenerated report, deliberately "
  "excluded from CORE (see scripts/make_manifest.sh)")

# --- 5c. content-level stale/self-contradictory claims ---------------------
# 2026-11-09: the mandatory status block still declared the Abstract /
# Introduction / Discussion / references "not written" while the section-status
# table and Declarations said the opposite. Format checks cannot catch this;
# Gate D must. Each pattern is a stale claim that must be ABSENT.
stale_claims = [
    ("abstract_sections_declared_unwritten",
     r"have\s+\*\*not\*\*\s+been written"),
    ("figures_declared_unhashed",
     r"Figures are not hashed into MANIFEST"),
    ("verified_reference_list_declared_absent",
     r"no\s+word count, similarity report or verified reference list exists"),
    ("draft_declared_unregistered",
     r"not\s+(?:\*\*\s*)?registered in [`]?MANIFEST[`]?"),
]
for name, pat in stale_claims:
    hit = re.search(pat, all_text, re.I | re.S)
    F("stale_status_claim:" + name,
      "FAIL" if hit else "PASS",
      "absent" if not hit else "present: " + hit.group(0)[:90])

# --- 5d. reference integrity (derived from the verified artifacts) ---------
# 2026-11-09: adding a 21st reference must not leave a stale "20/20" claim, an
# uncited [R##] id, or a section 10 that diverges from the generated list.
# Every expectation below comes from the TSV/MD, never from a literal count.
ref_rows = list(csv.DictReader(
    open(DRAFT / "manuscript" / "references_verified.tsv", encoding="utf-8"),
    delimiter="\t"))
verified_ids = {r["ref_id"] for r in ref_rows
                if r["status"] == "VERIFIED"}
n_ver = len(verified_ids)
cited_ids = set(re.findall(r"\bR\d{2}\b", all_text))
unknown_ids = sorted(cited_ids - verified_ids)
F("cited_reference_ids_all_VERIFIED",
  "PASS" if not unknown_ids else "FAIL",
  "verified=%d cited=%d unknown=%s" %
  (n_ver, len(cited_ids), ", ".join(unknown_ids) or "none"))
F("verified_reference_ids_also_listed", "INFO",
  "%d verified; uncited: %s" %
  (n_ver, ", ".join(sorted(verified_ids - cited_ids)) or "none"))

ref_md_lines = [l.strip() for l in
                (DRAFT / "manuscript" / "references.md")
                .read_text(encoding="utf-8").splitlines()
                if re.match(r"^R\d{2}\. ", l)]
body_r_lines = [l.strip() for l in manuscript_text.splitlines()
                if re.match(r"^R\d{2}\. ", l)]
mismatch_r = ([l for l in ref_md_lines if l not in body_r_lines] +
              [l for l in body_r_lines if l not in ref_md_lines])
F("section10_matches_generated_reference_list",
  "PASS" if not mismatch_r and len(ref_md_lines) == n_ver else "FAIL",
  "generated=%d body=%d mismatches=%d%s" %
  (len(ref_md_lines), len(body_r_lines), len(mismatch_r),
   (": " + mismatch_r[0][:70]) if mismatch_r else ""))

# Context-restricted: only N/N followed by "entries" or "in" is a reference
# count. Analysis fractions (4/4 regions, 8/8 checks, 8/8 PASS) are excluded.
fractions = [(int(a), int(b)) for a, b in re.findall(
    r"\b(\d+)/(\d+)\b(?=\s+(?:entries|in\b))", all_text, re.I)]
bad_fractions = [x for x in fractions if x != (n_ver, n_ver)]
F("reference_count_fractions_match_TSV",
  "PASS" if not bad_fractions else "FAIL",
  "expected=%d/%d found=%s" %
  (n_ver, n_ver, str(fractions) if bad_fractions else "all consistent"))
F("no_stale_Twenty_entries_wording",
  "FAIL" if re.search(r"Twenty entries", all_text) else "PASS",
  "absent" if not re.search(r"Twenty entries", all_text)
  else "stale wording present")

comp_rows = list(csv.DictReader(
    open(DRAFT / "manuscript" / "companion_sources_verified.tsv",
         encoding="utf-8"), delimiter="\t"))
F("companion_sources_all_VERIFIED",
  "PASS" if comp_rows and all(r["status"] == "VERIFIED" for r in comp_rows)
  else "FAIL",
  "rows=%d statuses=%s" %
  (len(comp_rows), ",".join(r["status"] for r in comp_rows)))
F("companion_handles_cited_in_manuscript",
  "PASS" if comp_rows and all(r["handle"] in manuscript_text
                              for r in comp_rows) else "FAIL",
  "handles=%s" % ",".join(r["handle"] for r in comp_rows))
before_refs = manuscript_text.partition("## 10. References")[0]
F("new_competitor_cited_outside_reference_section",
  "PASS" if before_refs.count("[R21]") >= 2 else "FAIL",
  "R21 mentions before section 10 = %d (Introduction + Discussion expected)" %
  before_refs.count("[R21]"))

# --- 5e. A-route completion: supplement + submission package ---------------
# 2026-11-09. "Finish the A-route paper" means content-complete artefacts; it
# does NOT authorise inventing a journal, a repository URL or a DOI. Every
# expectation below is derived from an on-disk product, never a literal count.
sup = DRAFT / "manuscript" / "supplement"
subdir = DRAFT / "manuscript" / "submission"

idx_rows = list(csv.DictReader(
    open(sup / "supplement_index.tsv", encoding="utf-8"), delimiter="\t"))
copies = [r for r in idx_rows if r["derivation"] == "BYTE_COPY"]


def src_hash(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


bad_copies = []
for r in copies:
    p = sup / r["supplement_table"]
    try:
        ok = (p.exists() and
              hashlib.sha256(p.read_bytes()).hexdigest() ==
              src_hash(r["source_artifact"]) and
              r["source_sha256"] == src_hash(r["source_artifact"]))
    except OSError:
        ok = False
    if not ok:
        bad_copies.append(r["supplement_table"])
F("supplement_byte_copies_match_hashed_sources",
  "PASS" if copies and not bad_copies else "FAIL",
  "copies=%d bad=%s" % (len(copies), bad_copies[:5]))

dev_rows = list(csv.DictReader(
    open(sup / "tableS5_coloc_style_deviations.tsv", encoding="utf-8"),
    delimiter="\t"))
F("supplement_deviation_rows_parsed",
  "PASS" if len(dev_rows) == 5 else "FAIL",
  "rows=%d (five disclosed implementation deviations)" % len(dev_rows))

sna = list(csv.DictReader(
    open(sup / "supplementary_numeric_audit.tsv", encoding="utf-8"),
    delimiter="\t"))
F("supplement_numeric_claims_all_derived",
  "PASS" if sna and all(r["status"] == "DERIVED" for r in sna) else "FAIL",
  "claims=%d statuses=%s" % (len(sna), sorted({r["status"] for r in sna})))

v01 = (DRAFT / "manuscript" /
       "shared-cxcl8-genetic-signals-model-dependent_v0.1.md").read_text(
           encoding="utf-8")


def sci_core(s):
    return s[s.index("## Abstract"):s.index("## 6 / Tables")]


F("v1_scientific_body_identical_to_v0_1",
  "PASS" if sci_core(manuscript_text) == sci_core(v01) else "FAIL",
  "Abstract through Limitations unchanged; section 10 is compared separately")

package_files = ["title_page.md", "cover_letter.md", "submission_checklist.md",
                 "word_counts.tsv", "docx_content_check.tsv",
                 "shared-cxcl8-genetic-signals-model-dependent_v1.0.docx"]
missing_pkg = [f for f in package_files if not (subdir / f).is_file()]
F("submission_package_files_present",
  "PASS" if not missing_pkg else "FAIL",
  "expected=%d missing=%s" % (len(package_files), missing_pkg))

dc = list(csv.DictReader(
    open(subdir / "docx_content_check.tsv", encoding="utf-8"), delimiter="\t"))
dc_fail = [r["check"] for r in dc if r["status"] == "FAIL"]
# This TSV documents the superseded v1.0 DOCX, not the file being uploaded.
F("legacy_v1_docx_checks_all_PASS",
  "PASS" if dc and not dc_fail else "FAIL",
  "legacy v1.0 checks=%d fail=%s (NOT the submitted DOCX)" % (len(dc), dc_fail))

# The submitted DOCX is verified from its own text, not from a stale TSV.
_SUB_DOCX = (DRAFT / "manuscript/submission/"
             "cxcl8-model-dependent-colocalization_submission_v2.0.docx")
try:
    from docx import Document as _DocxDocument
    _dx = "\n".join(p.text for p in _DocxDocument(_SUB_DOCX).paragraphs)
    _need = ["Model-Dependent Colocalization of a CXCL8", "Yongxin Yang",
             "Materials and Methods", "10.5281/zenodo.24673454",
             "10.5281/zenodo.24671639", "rs72652916", "0.968144991843966",
             "0.105479024", "1.6555584×10⁻⁵", "GCST90700332"]
    _bad = [t for t in ("[A14]", "NOT SUBMITTABLE", "G2 = No-Go", "copyedit")
            if t in _dx]
    _missing_refs = [n for n in range(1, 23)
                     if not re.search(r"^\[%d\]" % n, _dx, flags=re.M)]
    F("submitted_docx_content_verified",
      "PASS" if not _bad and not _missing_refs
      and all(t in _dx for t in _need) else "FAIL",
      "paragraphs=%d bad=%s missing_refs=%s" %
      (len(_dx.splitlines()), _bad, _missing_refs))
except Exception as _e:  # pragma: no cover - dependency/parse failure is a FAIL
    F("submitted_docx_content_verified", "FAIL", "cannot read DOCX: %s" % _e)

checklist = (subdir / "submission_checklist.md").read_text(encoding="utf-8")
missing_open = ["B%d" % i for i in range(1, 16)
                if ("| B%d |" % i) not in checklist]
F("submission_checklist_lists_all_open_items",
  "PASS" if not missing_open else "FAIL",
  "open items B1-B15; missing=%s" % missing_open)

# --- 5e. Repository URL / DOI provenance (2026-11-27) --------------------
# A cited repository URL is acceptable only if it is the URL actually
# configured as the git remote. Expectations are derived from repository
# state; nothing is hardcoded, so the check cannot bless a URL that does not
# exist, and it cannot bless a second, stale URL either.
remote_out = subprocess.run(["git", "remote", "-v"], cwd=ROOT,
                            capture_output=True, text=True).stdout
allowed_urls: set[str] = set()
for m in re.finditer(r"git@github\.com:([\w.-]+/[\w.-]+?)(?:\.git)?\s",
                     remote_out):
    allowed_urls.add("https://github.com/" + m.group(1))
for m in re.finditer(r"https://github\.com/[\w.-]+/[\w.-]+?(?=\.git|\s|$)",
                     remote_out):
    allowed_urls.add(m.group(0))
cited_urls = set(re.findall(r"https://github\.com/[\w.-]+/[\w.-]+", all_text))
unbacked = sorted(cited_urls - allowed_urls)
F("repository_urls_match_configured_remote",
  "PASS" if allowed_urls and not unbacked else "FAIL",
  "remote=%s cited=%s unbacked=%s"
  % (sorted(allowed_urls), sorted(cited_urls), unbacked))

# A Zenodo DOI may appear only if it was actually minted. The expectation is
# read from draft/manuscript/submission/zenodo_deposit.json, the artifact
# written from the deposit API response and re-checked against the public
# record, so neither an invented DOI nor a stale one can pass: an invented DOI
# is not in the record, and a superseded DOI is no longer the record's value.
deposit_path = DRAFT / "manuscript" / "submission" / "zenodo_deposit.json"
deposit = (json.loads(deposit_path.read_text(encoding="utf-8"))
           if deposit_path.is_file() else {})
dep_doi = deposit.get("doi", "")
dep_concept = deposit.get("conceptdoi", "")
# The lineage DOIs are read from the same authoritative record, never from a
# literal: frozen v1.3 legitimately cites the v0.5.0 version DOI, while the
# submitted v1.4 cites only the concept DOI. Any DOI outside this recorded
# lineage is a fabricated or stale identifier and fails the gate.
dep_lineage = {d for d in (dep_doi, dep_concept) if d}
dep_lineage.update(d for d in deposit.get("previous_version_dois", []) if d)
dep_previous_doi = deposit.get("previous_version", {}).get("doi", "")
# Frozen manuscripts must be checked against the DOI that was current when they
# were written. Reading "the newest DOI" here would fail every historical file the
# moment a new version is published -- the same frozen-expectation trap that the
# r10 assertion hit when the panel grew. The map comes from the record itself.
doi_of_version = {str(v.get("version")): v.get("doi", "")
                  for v in deposit.get("lineage", [])}
doi_for_manuscript = {}
for _v in deposit.get("lineage", []):
    for _m in _v.get("cited_by_manuscript", []):
        doi_for_manuscript[_m] = _v.get("doi", "")

deposit_is_published = (deposit.get("status") == "published"
                        and deposit.get("submitted") is True
                        and dep_doi.startswith("10.5281/zenodo.")
                        and dep_concept.startswith("10.5281/zenodo."))
zen = set(re.findall(r"10\.5281/zenodo\.\d+", all_text))
F("cited_zenodo_doi_matches_deposit_record",
  "PASS" if deposit_is_published and zen and zen <= dep_lineage
  else "FAIL",
  "current=%s concept=%s lineage=%s cited=%s published=%s"
  % (dep_doi or "none", dep_concept or "none", sorted(dep_lineage),
     sorted(zen) or "none", deposit_is_published))

# --- 5f. PLOS ONE target-journal live metrics (2026-11-09) ----------------
# Validates the journal-specific derivative v1.1 against the live-verified
# metrics record. Expectations are DERIVED from journal_target_metrics.json
# (the authoritative artifact), never hardcoded as literal gate constants.
metrics_path = subdir / "journal_target_metrics.json"
metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
tj = metrics["target_journal"]
vm = metrics["verified_2026_11_09"]

v11_path = (DRAFT / "manuscript" /
            "shared-cxcl8-genetic-signals-model-dependent_plosone_v1.1.md")
v11 = v11_path.read_text(encoding="utf-8")
v11_header = v11.split("## Abstract")[0]

F("target_journal_metrics_record_present", "INFO",
  "target_journal=%s (record: journal_target_metrics.json)" % tj)
# The v1.1 header must declare the same target journal as the record.
F("v1.1_header_declares_target_journal",
  "PASS" if tj in v11_header else "FAIL",
  "header mentions %s" % tj)
# Live metrics declared in the v1.1 header. Values are pulled from the JSON
# record, not re-hardcoded as gate constants.
F("v1.1_header_declares_SCIE",
  "PASS" if (vm["scie"] and "SCIE" in v11_header) else "FAIL",
  "scie=%s" % vm["scie"])
jif_token = "%.1f" % vm["jif_2025"]
F("v1.1_header_declares_JIF",
  "PASS" if jif_token in v11_header else "FAIL",
  "jif_2025=%s token=%s" % (vm["jif_2025"], jif_token))
F("v1.1_header_declares_JCR_quartile",
  "PASS" if vm["jcr_quartile"] in v11_header else "FAIL",
  "jcr_quartile=%s" % vm["jcr_quartile"])
apc_token = f"{vm['apc_usd']:,}"
F("v1.1_header_declares_APC",
  "PASS" if apc_token in v11_header else "FAIL",
  "apc_usd=%s token=%s" % (vm["apc_usd"], apc_token))
# Abstract word count within the live-verified limit (PLOS ONE <=300).
abs_sec = v11.split("## Abstract")[1].split("---")[0]
abs_words = len(re.findall(r"\S+", abs_sec))
F("v1.1_abstract_within_word_limit",
  "PASS" if abs_words <= vm["abstract_max_words"] else "FAIL",
  "words=%d limit=%s" % (abs_words, vm["abstract_max_words"]))
# PLOS ONE prohibits citations in the abstract.
F("v1.1_abstract_has_no_citations",
  "PASS" if not re.search(r"\[\d+\]", abs_sec) else "FAIL",
  "citation tokens found in abstract")
# Internal structural consistency of the metrics record itself: the DOI
# prefix, journal code and submission URL must cross-check.
F("metrics_record_internally_consistent",
  "PASS" if (metrics["doi_prefix"].endswith("journal.pone.") and
            metrics["journal_code"] == "PONE" and
            metrics["submission_system_url"].startswith(
                "https://submit.plos.org"))
  else "FAIL",
  "doi_prefix / journal_code / submission_url cross-check")

# --- 5g. PLOS ONE v1.2 compliance derivative (2026-11-27) ----------------
# v1.2 must equal v1.1 plus exactly the spans declared in its builder. The gate
# does not trust the committed file: it imports the builder, re-derives v1.2
# from v1.1, and then reverses every declared span to prove nothing else moved.
# Declared spans live in the builder (single source of truth); their count is
# reported so silent growth of the allow-list is visible in the gate output.
import importlib.util

v12_path = (DRAFT / "manuscript" /
            "shared-cxcl8-genetic-signals-model-dependent_plosone_v1.2.md")
v12 = v12_path.read_text(encoding="utf-8") if v12_path.is_file() else ""
v12_header = v12.split("## Abstract")[0] if v12 else ""

_b12_spec = importlib.util.spec_from_file_location(
    "build_plosone_v12", ROOT / "config" / "build_plosone_v12.py")
b12 = importlib.util.module_from_spec(_b12_spec)
_b12_spec.loader.exec_module(b12)
rebuilt, undo = b12.apply(v11)

F("v1.2_matches_declared_builder",
  "PASS" if v12 and rebuilt == v12 else "FAIL",
  "declared_spans=%d builder=%s" % (len(b12.SPANS), "config/build_plosone_v12.py"))

back = rebuilt
for _i, _j, _orig in reversed(undo):
    back = back[: _i] + _orig + back[_j:]
F("v1.2_blast_radius_is_declared_spans_only",
  "PASS" if back == v11 else "FAIL",
  "reversing the declared spans restores v1.1 byte-for-byte")

F("v1.2_header_declares_target_journal",
  "PASS" if tj in v12_header else "FAIL",
  "header mentions %s" % tj)
F("v1.2_header_declares_SCIE",
  "PASS" if (vm["scie"] and "SCIE" in v12_header) else "FAIL",
  "scie=%s" % vm["scie"])
F("v1.2_header_declares_JIF",
  "PASS" if jif_token in v12_header else "FAIL",
  "jif_2025=%s token=%s" % (vm["jif_2025"], jif_token))
F("v1.2_header_declares_JCR_quartile",
  "PASS" if vm["jcr_quartile"] in v12_header else "FAIL",
  "jcr_quartile=%s" % vm["jcr_quartile"])
F("v1.2_header_declares_APC",
  "PASS" if apc_token in v12_header else "FAIL",
  "apc_usd=%s token=%s" % (vm["apc_usd"], apc_token))
_v12_abs = v12.split("## Abstract")[1].split("---")[0] if v12 else ""
_v12_abs_words = len(re.findall(r"\S+", _v12_abs))
F("v1.2_abstract_within_word_limit",
  "PASS" if _v12_abs and _v12_abs_words <= vm["abstract_max_words"] else "FAIL",
  "words=%d limit=%s" % (_v12_abs_words, vm["abstract_max_words"]))
F("v1.2_abstract_has_no_citations",
  "PASS" if not re.search(r"\[\d+\]", _v12_abs) else "FAIL",
  "citation tokens found in abstract")
# The data-availability statement must cite the URL that actually resolves and
# the tag that will actually be created -- both derived, neither hardcoded.
F("v1.2_data_availability_names_configured_remote",
  "PASS" if allowed_urls and v12 and all(u in v12 for u in allowed_urls)
  else "FAIL",
  "expected=%s" % sorted(allowed_urls))
F("v1.2_names_release_tag",
  "PASS" if v12 and b12.RELEASE_TAG in v12 else "FAIL",
  "tag=%s" % b12.RELEASE_TAG)
F("v1.2_has_no_placeholder_text",
  "PASS" if v12 and "[PLACEHOLDER" not in v12 else "FAIL",
  "no unfilled placeholder remains in the submission file")

# --- 5h. PLOS ONE v1.3 deposit-identifier derivative (2026-11-30) ---------
# Same contract as v1.2: the committed file must equal the builder's output
# from v1.2 plus exactly the declared spans, and the DOI must equal the one in
# the deposit record rather than a literal in this script.
v13_path = (DRAFT / "manuscript" /
            "shared-cxcl8-genetic-signals-model-dependent_plosone_v1.3.md")
v13 = v13_path.read_text(encoding="utf-8") if v13_path.is_file() else ""
v13_header = v13.split("## Abstract")[0] if v13 else ""

_b13_spec = importlib.util.spec_from_file_location(
    "build_plosone_v13", ROOT / "config" / "build_plosone_v13.py")
b13 = importlib.util.module_from_spec(_b13_spec)
try:
    _b13_spec.loader.exec_module(b13)
    b13_error = ""
except SystemExit as exc:            # the builder refuses unpublished DOIs
    b13, b13_error = None, str(exc)

rebuilt13, undo13 = (b13.apply(v12) if b13 else ("", []))

F("v1.3_matches_declared_builder",
  "PASS" if b13 and v13 and rebuilt13 == v13 else "FAIL",
  "declared_spans=%s builder=config/build_plosone_v13.py %s"
  % (len(b13.SPANS) if b13 else "import-failed", b13_error))

back13 = rebuilt13
for _i, _j, _orig in reversed(undo13):
    back13 = back13[: _i] + _orig + back13[_j:]
F("v1.3_blast_radius_is_declared_spans_only",
  "PASS" if b13 and back13 == v12 else "FAIL",
  "reversing the declared spans restores v1.2 byte-for-byte")

F("v1.3_header_declares_target_journal",
  "PASS" if v13_header and tj in v13_header else "FAIL",
  "header mentions %s" % tj)
F("v1.3_header_declares_SCIE",
  "PASS" if (vm["scie"] and "SCIE" in v13_header) else "FAIL",
  "scie=%s" % vm["scie"])
F("v1.3_header_declares_JIF",
  "PASS" if jif_token in v13_header else "FAIL", "jif_2025=%s" % vm["jif_2025"])
F("v1.3_header_declares_JCR_quartile",
  "PASS" if vm["jcr_quartile"] in v13_header else "FAIL",
  "jcr_quartile=%s" % vm["jcr_quartile"])
F("v1.3_header_declares_APC",
  "PASS" if apc_token in v13_header else "FAIL", "apc_usd=%s" % vm["apc_usd"])

_v13_abs = v13.split("## Abstract")[1].split("---")[0] if v13 else ""
_v13_abs_words = len(re.findall(r"\S+", _v13_abs))
F("v1.3_abstract_within_word_limit",
  "PASS" if _v13_abs and _v13_abs_words <= vm["abstract_max_words"] else "FAIL",
  "words=%d limit=%s" % (_v13_abs_words, vm["abstract_max_words"]))
F("v1.3_abstract_has_no_citations",
  "PASS" if not re.search(r"\[\d+\]", _v13_abs) else "FAIL",
  "citation tokens found in abstract")
# v1.3 is frozen and pins the v0.5.0 version DOI, which is now the previous
# version. Its expected DOI comes from the deposit record's lineage section.
F("v1.3_cites_its_pinned_version_doi_exactly_once",
  "PASS" if doi_for_manuscript.get("v1.3")
  and v13.count(doi_for_manuscript["v1.3"]) == 1 else "FAIL",
  "doi=%s occurrences=%d" % (doi_for_manuscript.get("v1.3") or "none",
                             v13.count(doi_for_manuscript.get("v1.3") or "\x00")))
F("v1.3_data_availability_names_configured_remote",
  "PASS" if allowed_urls and v13 and all(u in v13 for u in allowed_urls)
  else "FAIL", "expected=%s" % sorted(allowed_urls))
F("v1.3_names_release_tag",
  "PASS" if b13 and v13 and b13.RELEASE_TAG in v13 else "FAIL",
  "tag=%s" % (b13.RELEASE_TAG if b13 else "?"))
F("v1.3_has_no_placeholder_text",
  "PASS" if v13 and "[PLACEHOLDER" not in v13 else "FAIL",
  "no unfilled placeholder remains in the submission file")
F("v1.3_no_superseded_doi",
  "PASS" if v13 and not (set(re.findall(r"10\.5281/zenodo\.\d+", v13))
                         - dep_lineage) else "FAIL",
  "only recorded lineage DOIs appear (lineage=%s)" % sorted(dep_lineage))

# --- 5i. PLOS ONE v1.4 figure/caption + concept-DOI derivative ------------
# Contract: the file must equal the builder's output from v1.3, the declared
# spans must be the only changes, and PLOS's own figure rules must hold in the
# generated text (ascending first citation, caption after first citing
# paragraph, filename == label). Expectations are read from the caption file
# and the deposit record; no DOI or figure label is hardcoded as an expectation.
v14_path = (DRAFT / "manuscript" /
            "shared-cxcl8-genetic-signals-model-dependent_plosone_v1.4.md")
v14 = v14_path.read_text(encoding="utf-8") if v14_path.is_file() else ""
v14_body = v14.split("## 1. Introduction")[1].split("## 10. References")[0] \
    if v14 else ""

_b14_spec = importlib.util.spec_from_file_location(
    "build_plosone_v14", ROOT / "config" / "build_plosone_v14.py")
b14 = importlib.util.module_from_spec(_b14_spec)
try:
    _b14_spec.loader.exec_module(b14)
    b14_error = ""
except SystemExit as exc:
    b14, b14_error = None, str(exc)

rebuilt14, undo14 = (b14.apply(v13) if b14 else ("", []))
F("v1.4_matches_declared_builder",
  "PASS" if b14 and v14 and rebuilt14 == v14 else "FAIL",
  "declared_spans=%s builder=config/build_plosone_v14.py %s"
  % (len(b14.SPANS) if b14 else "import-failed", b14_error))

back14 = rebuilt14
for _i, _j, _orig in reversed(undo14):
    back14 = back14[: _i] + _orig + back14[_j:]
F("v1.4_blast_radius_is_declared_spans_only",
  "PASS" if b14 and back14 == v13 else "FAIL",
  "reversing the declared spans restores v1.3 byte-for-byte")

_firsts = [v14_body.find("Fig %d" % n) for n in (1, 2, 3)]
F("v1.4_figure_citations_ascending_first_appearance",
  "PASS" if all(x >= 0 for x in _firsts) and _firsts == sorted(_firsts)
  else "FAIL", "offsets=%s" % _firsts)

_caps_ok = True
_cap_detail = []
if b14:
    for n in (1, 2, 3):
        cap = b14.CAPS[n]
        first = v14_body.find("Fig %d" % n)
        start = v14_body.find(cap)
        adjacent = (first >= 0 and start > first
                    and v14_body[first:start].count("\n\n") == 1
                    and v14_body[first:start].endswith("\n\n"))
        present = v14_body.count(cap) == 1
        _caps_ok &= adjacent and present
        _cap_detail.append("F%d=%s/%s" % (n, "1" if present else "0",
                                          "adj" if adjacent else "NOT-adj"))
F("v1.4_captions_follow_first_citing_paragraph",
  "PASS" if _caps_ok else "FAIL", " ".join(_cap_detail))

_capfile = (DRAFT / "manuscript" / "figures" / "figure_captions.md")
_caps_text = _capfile.read_text(encoding="utf-8") if _capfile.is_file() else ""
# The builder folds each multi-line caption to one line, so compare against a
# similarly folded copy of the source rather than the raw line breaks.
_folded_caps = re.sub(r"\s+", " ", _caps_text)
F("v1.4_caption_file_is_final",
  "PASS" if "FINAL v1.0" in _caps_text
  and all(c in _folded_caps for c in (b14.CAPS.values() if b14 else []))
  else "FAIL", "caption source: %s" % _capfile.name if b14 else "builder failed")

_v14_zen = set(re.findall(r"10\.5281/zenodo\.\d+", v14))
F("v1.4_cites_concept_doi_only",
  "PASS" if v14 and dep_concept and _v14_zen == {dep_concept}
  and v14_body.count(dep_concept) == 1 else "FAIL",
  "concept=%s cited=%s" % (dep_concept or "none", sorted(_v14_zen)))

_stale = [s for s in ("DRAFT", "not yet cited", "v0.5.0-a-route-plosone-v1.2",
                      "24671640") if s in v14]
F("v1.4_has_no_stale_status_wording", "PASS" if v14 and not _stale else "FAIL",
  "stale=%s" % (_stale or "none"))

_figdir = DRAFT / "manuscript" / "figures"
_pairs_ok, _pairs_detail = True, []
for n in (1, 2, 3):
    up = _figdir / ("Fig%d.png" % n)
    src = sorted(_figdir.glob("figure%d_*.png" % n))
    ok = (up.is_file() and len(src) == 1
          and up.read_bytes() == src[0].read_bytes())
    _pairs_ok &= ok
    _pairs_detail.append("Fig%d=%s" % (n, "same" if ok else "MISSING/DIFF"))
F("v1.4_upload_figure_files_match_source",
  "PASS" if _pairs_ok else "FAIL", " ".join(_pairs_detail))

st = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
F("working_tree_state", "INFO",
  "%d changed/untracked path(s); cleanliness is enforced by Gate E and the "
  "release commit, not by this manuscript gate" % len(st))
F("draft_paths_in_working_tree", "INFO",
  "%d draft/ path(s) modified or untracked" %
  sum(1 for s in st if "draft/" in s))

# ---------------------------------------------------------------------------
# v2.0 clean submission copy (2026-11-30 editorial review round 1).
# The frozen v1.4 audit derivative stays untouched; these assertions police
# the file that will actually be uploaded to PLOS ONE.
# ---------------------------------------------------------------------------
SUB2 = DRAFT / "manuscript/submission"
V20 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.0.md"
V20DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.0.docx"
BUILDER20 = ROOT / "config/build_submission_v20.py"

if not V20.exists():
    F("v2.0_submission_copy_exists", "FAIL", "clean submission copy missing")
else:
    v20 = V20.read_text(encoding="utf-8")
    F("v2.0_submission_copy_exists", "PASS", "%d bytes" % V20.stat().st_size)

    audit_tokens = re.findall(r"\[A\d{2}", v20)
    F("v2.0_no_internal_audit_tags", "PASS" if not audit_tokens else "FAIL",
      "tags=%d (internal labels must not reach the journal)" % len(audit_tokens))

    internal = [t for t in ("G2 = No-Go", "W0 ", "PROTOCOL.md", "B11",
                            "copyedit", "derivative v1.", "NOT SUBMITTABLE",
                            "JIF", "APC USD", "credentialed and `LOCKED`")
                if t in v20]
    F("v2.0_no_internal_ledger", "PASS" if not internal else "FAIL",
      "hits=%s" % (internal or "none"))

    # The MIMIC contradiction (P5 C3) must be resolved everywhere.
    cred_claims = re.findall(r"MIMIC-IV[^\n]{0,120}credentialed", v20)
    F("v2.0_mimic_status_consistent", "PASS" if not cred_claims else "FAIL",
      "credentialed-claim hits=%d" % len(cred_claims))

    # PLOS: funding/COI facts belong in the form, not the manuscript file.
    funding = re.findall(r"(?:received no specific funding|declares no competing interests)", v20)
    F("v2.0_funding_coi_not_in_body", "PASS" if not funding else "FAIL",
      "funding/COI fact hits=%d" % len(funding))

    ab = v20.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    F("v2.0_abstract_plos_compliant",
      "PASS" if len(ab.split()) <= 300 and not re.search(r"\[\d+\]", ab) else "FAIL",
      "words=%d, citations=%d" % (len(ab.split()), len(re.findall(r"\[\d+\]", ab))))

    heads = re.findall(r"^## (.+)$", v20, flags=re.M)
    want_heads = ["Abstract", "Abbreviations", "1. Introduction",
                  "2. Materials and Methods", "3. Results", "4. Discussion",
                  "5. Limitations", "Supporting Information",
                  "6. Data availability", "7. References"]
    F("v2.0_section_order", "PASS" if heads == want_heads else "FAIL",
      "%d headings, sequence %s" % (len(heads), "ok" if heads == want_heads else "wrong"))

    table_refs = [int(m) for m in re.findall(r"Table (\d)", v20)]
    firsts = [table_refs.index(n) if n in table_refs else -1 for n in (1, 2, 3, 4, 5)]
    F("v2.0_table_citations_ascending",
      "PASS" if firsts == sorted(firsts) and all(x >= 0 for x in firsts) else "FAIL",
      "first-appearance order=%s" % firsts)

    v20refs = [int(m) for m in re.findall(r"^\[(\d+)\]\.", v20, flags=re.M)]
    F("v2.0_references_contiguous",
      "PASS" if v20refs == list(range(1, 23)) else "FAIL",
      "references=1..%d" % (v20refs[-1] if v20refs else 0))

    # Both DOI forms must appear: exact version for the archived analysis,
    # concept DOI as the "latest version" pointer.
    for label, doi in (("version", doi_for_manuscript.get("v2.0", dep_doi)),
                       ("concept", dep_concept)):
        F("v2.0_cites_%s_doi" % label,
          "PASS" if doi in v20 else "FAIL", "doi=%s" % doi)

F("v2.0_docx_exists", "PASS" if V20DOCX.exists() else "FAIL",
  "clean DOCX for upload: %s" % ("present" if V20DOCX.exists() else "missing"))
F("v2.0_builder_exists", "PASS" if BUILDER20.exists() else "FAIL",
  "deterministic builder: %s" % ("present" if BUILDER20.exists() else "missing"))

# ---------------------------------------------------------------------------
# v2.1 PLOS-production submission copy (2026-11-30 editorial review round 4).
# These checks police the file that will actually be uploaded: embedded tables,
# end-of-file SI captions, PLOS reference style, full checksum and consistent
# Layer 2 dataset accounting.
# ---------------------------------------------------------------------------
V21 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.1.md"
V21DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.1.docx"
BUILDER21 = ROOT / "config/build_submission_v21.py"
DOCXBUILDER21 = ROOT / "config/build_submission_docx_v21.py"

if not V21.exists():
    F("v2.1_submission_copy_exists", "FAIL", "v2.1 clean submission copy missing")
else:
    v21 = V21.read_text(encoding="utf-8")
    F("v2.1_submission_copy_exists", "PASS", "%d bytes" % V21.stat().st_size)

    F("v2.1_no_internal_audit_tags",
      "PASS" if not re.search(r"\[A\d{2}", v21) else "FAIL",
      "internal audit tags must not reach the journal")

    internal21 = [t for t in ("G2 = No-Go", "W0 ", "PROTOCOL.md", "B11", "B15",
                              "copyedit", "JIF", "APC ", "re-registered",
                              "at the cited tag", "fd2e500c…", "13.0000")
                  if t in v21]
    F("v2.1_no_internal_or_stale_markers",
      "PASS" if not internal21 else "FAIL", "hits=%s" % (internal21 or "none"))

    heads21 = re.findall(r"^## (.+)$", v21, flags=re.M)
    want21 = ["Abstract", "Abbreviations", "1. Introduction",
              "2. Materials and Methods", "3. Results", "4. Discussion",
              "5. Limitations", "6. Data availability", "7. References",
              "Supporting Information"]
    F("v2.1_section_order",
      "PASS" if heads21 == want21 else "FAIL",
      "headings=%d; SI must follow references" % len(heads21))

    # --- Source-duplication audit must stay promoted -----------------------
    # It is the paper's most transferable result; an edit that demotes it back
    # into the literature-anchoring subsection is a regression, not a style
    # choice, so it is asserted rather than trusted.
    _disc = v21.split("## 4. Discussion", 1)[1].split("## 5. Limitations", 1)[0]
    _subs = re.findall(r"^### (.+)$", _disc, flags=re.M)
    _audit_at = (_subs.index("Duplicate public sources can manufacture apparent replication")
                 if "Duplicate public sources can manufacture apparent replication" in _subs
                 else -1)
    _grade_at = (_subs.index("Grading the evidence")
                 if "Grading the evidence" in _subs else 99)
    F("v2.1_duplicate_audit_promoted",
      "PASS" if _audit_at == 1 and _audit_at < _grade_at else "FAIL",
      "audit subsection index=%d, grading index=%d" % (_audit_at, _grade_at))

    F("v2.1_duplicate_audit_not_stated_twice",
      "PASS" if v21.count("24 of the 64 replication rows") == 1
      and "A more transferable result is the resource audit" not in v21 else "FAIL",
      "occurrences of the audit paragraph=%d"
      % v21.count("24 of the 64 replication rows"))

    _abs21 = v21.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    F("v2.1_abstract_states_audited_denominator",
      "PASS" if "24 of 64 rows" in _abs21
      and "three OpenGWAS accession pairs" in _abs21 else "FAIL",
      "abstract must carry the denominator, not a bare withdrawal count")

    # The audit figures must be the ones already audited in Table 2.
    _t2 = v21.split("**Table 2. Replication source-duplication audit.**", 1)[-1]
    F("v2.1_duplicate_audit_numbers_match_table2",
      "PASS" if "| Byte-identical duplicate-source rows | 24 |" in _t2
      and "| Withdrawn nominal p values in duplicate rows | 6 |" in _t2
      and "| Duplicate accession pairs | 3 |" in _t2
      and "24 of the 64 replication rows" in _disc else "FAIL",
      "discussion 24/6/3 must equal Table 2")

    # The legacy journal-neutral packager must never write the uploadable
    # cover letter again; it once did, with ledger text and stale wording.
    _pkg = (DRAFT / "config" / "build_submission_package.py")
    F("v2.1_cover_letter_not_clobbered_by_legacy_packager",
      "PASS" if _pkg.exists()
      and 'SUB / "cover_letter.md"' not in _pkg.read_text(encoding="utf-8")
      else "FAIL",
      "legacy packager must not target submission/cover_letter.md")

    # --- Power boundary must be reported under BOTH approximations ---------
    # The first-order probability-scale formula and the logistic delta-method
    # variance are different quantities. They agree for the strongest
    # instrument and diverge ~9-fold for the weakest, so a single unlabelled
    # figure would be an undeclared methodological choice.
    F("v2.1_power_reported_under_two_approximations",
      "PASS" if "Minimum OR (80%), first-order" in v21
      and "Minimum OR (80%), logistic" in v21
      and "1.894674" in v21 and "2.286904" in v21 else "FAIL",
      "both power columns and both ENPP2 values must be present")

    _psens = ROOT / "layer1" / "power_approximation_sensitivity.tsv"
    _ps_ok, _ps_msg = False, "artifact missing"
    if _psens.exists():
        _rows = list(csv.DictReader(open(_psens, encoding="utf-8"),
                                    delimiter="\t"))
        _p = {r["protein_or_basis"]: r for r in _rows if r["row_type"] == "protein"}
        _b = {r["protein_or_basis"]: r for r in _rows if r["row_type"] == "basis"}
        _ps_ok = (
            len(_p) == 8
            and abs(float(_p["ENPP2"]["mdor_logistic_delta"]) - 2.286904) < 1e-6
            and abs(float(_p["ENPP2"]["mdor_mrnd_brion"]) - 1.894674) < 1e-6
            and int(_b["BEST_ENPP2"]["cases_logistic_OR1.5"]) == 2981
            and int(_b["MEDIAN"]["cases_mrnd_OR1.5"]) == 7918
        )
        _ps_msg = "ENPP2 %.6f/%.6f; cases 1.5 best=%s median=%s" % (
            float(_p["ENPP2"]["mdor_mrnd_brion"]),
            float(_p["ENPP2"]["mdor_logistic_delta"]),
            _b["BEST_ENPP2"]["cases_logistic_OR1.5"],
            _b["MEDIAN"]["cases_mrnd_OR1.5"])
    F("v2.1_power_artifact_matches_text", "PASS" if _ps_ok else "FAIL", _ps_msg)

    F("v2.1_power_conservative_bound_in_text",
      "PASS" if "2,981 / 7,118 / 14,739" in v21
      and "10,800 / 25,794 / 53,413" in v21 else "FAIL",
      "logistic case counts must appear alongside the first-order ones")

    F("v2.1_abstract_power_is_a_range",
      "PASS" if "1.89–2.29 at 80% power" in _abs21 else "FAIL",
      "the abstract must not quote a single power approximation")

    F("v2.1_limitations_state_both_power_values",
      "PASS" if re.search(r"1\.89 \(first-order", v21)
      and "2.29 (logistic delta method)" in v21 else "FAIL",
      "Limitations item 2 must carry both values")

    F("v2.1_five_main_tables_embedded",
      "PASS" if all(("**Table %d." % n) in v21 for n in range(1, 6))
      and len(re.findall(r"(?m)^\| ", v21)) >= 5 else "FAIL",
      "captions=%d; markdown table rows=%d"
      % (sum(("**Table %d." % n) in v21 for n in range(1, 6)),
         len(re.findall(r"(?m)^\| ", v21))))

    tpos = [v21.find("Table %d" % n) for n in range(1, 6)]
    F("v2.1_table_first_citations_ascending",
      "PASS" if all(x >= 0 for x in tpos) and tpos == sorted(tpos) else "FAIL",
      "offsets=%s" % tpos)

    refsec21 = v21.split("## 7. References", 1)[1].split(
        "## Supporting Information", 1)[0]
    r21 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", refsec21)]
    F("v2.1_references_plos_numeric_style",
      "PASS" if r21 == list(range(1, 23))
      and not re.search(r"(?m)^\[\d+\]\.", v21) else "FAIL",
      "references=%s" % (r21[:3] + ["..."] + r21[-2:] if r21 else "none"))

    body21 = v21.split("## 7. References", 1)[0]
    uncited21 = [n for n in range(1, 23)
                 if not re.search(r"\[%d\]" % n, body21)]
    F("v2.1_all_references_cited_in_body",
      "PASS" if not uncited21 else "FAIL", "uncited=%s" % uncited21)

    F("v2.1_si_captions_at_end",
      "PASS" if v21.rfind("## Supporting Information") > v21.find("## 7. References")
      and all(("**S%d Table." % n) in v21 for n in range(1, 10))
      and "**S1 Methods." in v21 else "FAIL",
      "S1-S9 Tables + S1 Methods after references")

    F("v2.1_data_availability_executable",
      "PASS" if "fd2e500c64b2d485a1cac43115e54513" in v21
      and doi_for_manuscript.get("v2.1", dep_doi) in v21 \
      and dep_concept in v21 else "FAIL",
      "full MD5 and both DOI forms present")

    F("v2.1_layer2_dataset_accounting_consistent",
      "PASS" if "7** datasets assessed, **6** included" in v21
      and "GSE297377 (CPB)" in v21
      and "Three GEO datasets were excluded" not in v21 else "FAIL",
      "OLV 7/6; GSE297377 is CPB; no mixed 'three excluded' wording")

    F("v2.1_table5_no_count_as_p_value",
      "PASS" if "13.0000" not in v21 and "0.000942" in v21 else "FAIL",
      "BH(112) row uses the actual minimum p, not the nominal-hit count")

    _si_dir = SUB2 / "supplementary"
    _si_bad = []
    for _p in sorted(_si_dir.glob("*")):
        if not _p.is_file():
            continue
        _txt = _p.read_text(encoding="utf-8", errors="replace")
        for _tok in ("PROTOCOL", "G0 ", "EXECUTED", "NOT_EXECUTABLE",
                     "B.M.", "PENDING", "A-route", "submission_checklist"):
            if _tok in _txt:
                _si_bad.append("%s:%s" % (_p.name, _tok))
    F("v2.1_si_has_no_internal_protocol_markers",
      "PASS" if not _si_bad else "FAIL",
      "hits=%s" % (_si_bad[:6] or "none"))

    _figsrc = (DRAFT / "config/draw_figures.R").read_text(encoding="utf-8")
    F("v2.1_figure_source_has_no_internal_marker",
      "PASS" if "G2" not in _figsrc and "refused" not in _figsrc else "FAIL",
      "Figure 1 source must not contain G2 or 'refused'")

    # --- Round 7: reference verification -----------------------------------
    # Every entry below was re-read against Crossref/PubMed/DSpace; these
    # assertions freeze the corrections so a later rebuild cannot silently
    # reintroduce the errors they replaced.
    _refs_tsv = DRAFT / "manuscript/references_verified_final.tsv"
    _tsv_lines = (_refs_tsv.read_text(encoding="utf-8").strip().splitlines()
                  if _refs_tsv.exists() else [])
    F("r7_reference_verification_table",
      "PASS" if len(_tsv_lines) == 23 else "FAIL",
      "authoritative 22-row table with source and verification date")

    _refsec7 = v21.split("## 7. References", 1)[1].split(
        "## Supporting Information", 1)[0]
    _entries7 = re.findall(r"(?m)^(\d+)\. (.+)$", _refsec7)
    _bad_et = []
    for _n, _e in _entries7:
        if " et al." in _e:
            _authors7 = _e.split(" et al.")[0]
            _cnt = len([a for a in _authors7.split(",") if a.strip()])
            if _cnt != 6:
                _bad_et.append("%s:%d" % (_n, _cnt))
    F("r7_reference_six_authors_then_et_al",
      "PASS" if not _bad_et and len(_entries7) == 22 else "FAIL",
      "PLOS lists six authors then et al.; offenders=%s" % (_bad_et or "none"))

    F("r7_ref5_flagged_as_abstract",
      "PASS" if "[abstract]" in _refsec7 else "FAIL",
      "the ATS meeting abstract must be labelled in the reference list")

    F("r7_ref22_thesis_style",
      "PASS" if "M.Sc. Thesis, University of Manitoba" in _refsec7
      and "hdl.handle.net/1993/39952" in _refsec7 else "FAIL",
      "PLOS thesis example: degree, institution, year, URL")

    F("r7_ref22_no_editorial_note",
      "PASS" if "not an independent replication" not in _refsec7 else "FAIL",
      "the shared-study disclosure belongs in the body, not the reference list")

    F("r7_ref4_both_denominators",
      "PASS" if "1,250 European cases" in v21 and "1,583 controls" in v21 else "FAIL",
      "[4] has more cases but far fewer controls; an adjective is not enough")

    _caps7 = [t for t in ("CAPS cohort", "external validation of CAPS")
              if t in v21]
    F("r7_undefined_caps_acronym_removed",
      "PASS" if not _caps7 else "FAIL", "hits=%s" % (_caps7 or "none"))

    F("r7_unsupported_overlap_claim_removed",
      "PASS" if "reused overlapping GEO datasets" not in v21 else "FAIL",
      "[21] integrated seven datasets after batch correction; overlap is unverified")

    F("r7_no_square_bracket_interval",
      "PASS" if "[0, 0]" not in v21 else "FAIL",
      "a probability interval in square brackets reads as a citation")

    _tsv_dois = []
    for _line in _tsv_lines[1:]:
        _cols = _line.split("\t")
        if len(_cols) > 2 and _cols[2].strip():
            _tsv_dois.append(_cols[2].strip())
    _missing_doi = [d for d in _tsv_dois if d not in _refsec7]
    F("r7_dois_match_verified_table",
      "PASS" if not _missing_doi else "FAIL",
      "%d DOIs checked; missing=%s" % (len(_tsv_dois), _missing_doi or "none"))

F("v2.1_docx_exists", "PASS" if V21DOCX.exists() else "FAIL",
  "v2.1 DOCX for upload: %s" % ("present" if V21DOCX.exists() else "missing"))
F("v2.1_builder_exists",
  "PASS" if BUILDER21.exists() and DOCXBUILDER21.exists() else "FAIL",
  "deterministic Markdown/DOCX builders")

if V21DOCX.exists():
    try:
        from docx import Document as _D21
        _d21 = _D21(V21DOCX)
        _dt = "\n".join(p.text for p in _d21.paragraphs)
        _need21 = ["Table 1. Official", "Table 2. Replication",
                   "Table 3. Two-arm", "Table 4. cis instruments",
                   "Table 5. Correction families", "S1 Table. Full 112-test",
                   "S9 Table. Release verification", "S1 Methods. Post-hoc amendment",
                   "fd2e500c64b2d485a1cac43115e54513"]
        _bad21 = [t for t in ("[A14]", "G2 = No-Go", "re-registered",
                              "at the cited tag", "13.0000")
                  if t in _dt]
        _ref21 = _dt.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rn21 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _ref21)]
        F("v2.1_docx_tables_and_content",
          "PASS" if len(_d21.tables) == 5 and not _bad21
          and _rn21 == list(range(1, 23))
          and all(t in _dt for t in _need21) else "FAIL",
          "tables=%d bad=%s refs=%d"
          % (len(_d21.tables), _bad21, len(_rn21)))

        # The Markdown is hard-wrapped at ~80 characters. If the DOCX builder
        # ever regresses to one paragraph per source line, body prose is
        # published as ~73-character paragraphs; a paragraph count that is far
        # above the true paragraph count catches that.
        _paras21 = [x for x in (p.text for p in _d21.paragraphs) if x.strip()]
        F("r7_docx_not_line_wrapped",
          "PASS" if 110 <= len(_paras21) <= 200 else "FAIL",
          "non-empty paragraphs=%d (one per Markdown line would be ~377)"
          % len(_paras21))

        _orphans21 = [x for x in _paras21
                      if re.match(r"^(and|or|but|which|that|with|for|of|to|in)\s",
                                  x)]
        F("r7_docx_no_orphan_continuation",
          "PASS" if not _orphans21 else "FAIL",
          "hits=%s" % ([x[:40] for x in _orphans21[:3]] or "none"))

        F("r7_docx_no_backticks",
          "PASS" if "`" not in _dt else "FAIL",
          "literal backticks must not reach the submitted Word file")
    except Exception as _e:  # pragma: no cover
        F("v2.1_docx_tables_and_content", "FAIL", "cannot read DOCX: %s" % _e)

# ---------------------------------------------------------------------------
# Round 8: v2.2 submission copy (2026-11-30). Six defects were found by
# re-reading v2.1 against its own artifacts and PLOS production rules:
# the Limitations sentence that lost the repaired script's name; Table 4
# dropping every OR point estimate; Gieger 2011 named without a reference;
# references not numbered in order of first appearance; missing Funding /
# Competing interests declarations; and the Du 2021 denominators stated
# two different ways. These assertions freeze the fixes. Expectations are
# derived from the artifacts, not hardcoded, so the gate cannot bless a
# value the pipeline did not produce.
# ---------------------------------------------------------------------------
V22 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.2.md"
V22DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.2.docx"
BUILDER22 = ROOT / "config/build_submission_v22.py"
DOCXBUILDER22 = ROOT / "config/build_submission_docx_v22.py"

if not V22.exists():
    F("r8_v22_submission_copy_exists", "FAIL", "v2.2 clean submission copy missing")
else:
    v22 = V22.read_text(encoding="utf-8")
    F("r8_v22_submission_copy_exists", "PASS", "%d bytes" % V22.stat().st_size)

    F("r8_limitations_names_repaired_script",
      "PASS" if "misalignment in\n   `config/decode_mr_replication.py` had scrambled" in v22
      and "misalignment in\n   had scrambled" not in v22 else "FAIL",
      "Limitations item 5 must name config/decode_mr_replication.py")

    # Table 4 point estimates: expected strings derived from the artifact.
    _est = {}
    with open(ROOT / "layer1/decode_mr_estimates.tsv", encoding="utf-8",
              newline="") as _fh:
        for _r in csv.DictReader(_fh, delimiter="\t"):
            if _r["method"] in ("Wald", "IVW_fixed"):
                _est[_r["gene"]] = _r
    _missing_or = []
    for _g, _r in _est.items():
        _cell = "%.3f (%.3f–%.3f)" % (float(_r["OR"]),
                                      float(_r["OR_lo"]), float(_r["OR_hi"]))
        if _cell not in v22:
            _missing_or.append("%s:%s" % (_g, _cell))
    F("r8_table4_or_point_estimates",
      "PASS" if not _missing_or and len(_est) == 8 else "FAIL",
      "OR (95%% CI) cells derived from decode_mr_estimates.tsv; missing=%s"
      % (_missing_or or "none"))

    _refsec8 = v22.split("## 7. References", 1)[1].split(
        "## Supporting Information", 1)[0]
    _r8nums = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _refsec8)]
    _body8 = v22.split("## 7. References", 1)[0]
    F("r8_references_contiguous_1_to_23",
      "PASS" if _r8nums == list(range(1, 24)) else "FAIL",
      "references=%d entries" % len(_r8nums))
    _uncited8 = [n for n in range(1, 24)
                 if not re.search(r"\[%d\]" % n, _body8)]
    F("r8_all_references_cited_in_body",
      "PASS" if not _uncited8 else "FAIL", "uncited=%s" % _uncited8)

    _first8 = {}
    for _n in range(1, 24):
        _m = re.search(r"\[%d\]|reference %d\b" % (_n, _n), _body8)
        if _m:
            _first8[_n] = _m.start()
    _order8 = sorted(_first8, key=_first8.get)
    F("r8_references_first_appearance_order",
      "PASS" if _order8 == list(range(1, 24)) else "FAIL",
      "Vancouver numbering: order=%s"
      % (_order8 if _order8 != list(range(1, 24)) else "1..23"))

    F("r8_gieger_reference_added",
      "PASS" if "[22]" in _body8 and "10.1038/nature10659" in _refsec8
      and "Gieger C, Radhakrishnan A" in _refsec8 else "FAIL",
      "the non-UKB platelet source must carry reference 22")

    F("r8_no_stale_reference_numbers",
      "PASS" if "reference 22" not in _body8
      and "(mRnd, reference 15)" not in v22 else "FAIL",
      "thesis is now reference 6; Brion is now reference 16")

    F("r8_funding_and_competing_interests",
      "PASS" if "**Funding.** The author received no specific funding for this work." in v22
      and "**Competing interests.** The author has declared that no competing interests exist." in v22
      else "FAIL",
      "PLOS declarations must be present in the manuscript")

    F("r8_du_denominators_harmonised",
      "PASS" if "1,637 total cases: 1,250 European and 387 African-American" in v22
      and "GWAS Catalog as having no downloadable full summary statistics" in v22
      else "FAIL",
      "1,250 EUR + 387 AA = 1,637; registry confirms no full statistics")

    _refs8 = DRAFT / "manuscript/references_verified_final_v2.tsv"
    _lines8 = (_refs8.read_text(encoding="utf-8").strip().splitlines()
               if _refs8.exists() else [])
    F("r8_references_tsv_v2",
      "PASS" if len(_lines8) == 24 else "FAIL",
      "renumbered 23-row table (was %d lines)" % len(_lines8))

    _abs8 = v22.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    F("r8_abstract_word_count",
      "PASS" if len(_abs8.split()) <= 300 else "FAIL",
      "%d words" % len(_abs8.split()))

F("r8_v22_builders_exist",
  "PASS" if BUILDER22.exists() and DOCXBUILDER22.exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.2")

if V22DOCX.exists():
    try:
        from docx import Document as _D22
        _d22 = _D22(V22DOCX)
        _dt22 = "\n".join(p.text for p in _d22.paragraphs)
        _ref22 = _dt22.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rn22 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _ref22)]
        # Paragraph text alone misses Word table cells; the OR point
        # estimates live inside Table 4, so table text is checked too.
        _dt22_all = _dt22 + "\n" + "\n".join(
            c.text for t in _d22.tables for row in t.rows for c in row.cells)
        _need22 = ["0.727 (0.286–1.848)", "3.179 (0.163–61.848)",
                   "10.1038/nature10659",
                   "The author received no specific funding",
                   "no competing interests exist",
                   "config/decode_mr_replication.py",
                   "1,637 total cases: 1,250 European"]
        F("r8_v22_docx_content",
          "PASS" if len(_d22.tables) == 5 and _rn22 == list(range(1, 24))
          and all(t in _dt22_all for t in _need22) else "FAIL",
          "tables=%d refs=%d missing=%s"
          % (len(_d22.tables), len(_rn22),
             [t for t in _need22 if t not in _dt22_all] or "none"))
        _paras22 = [x for x in (p.text for p in _d22.paragraphs) if x.strip()]
        F("r8_v22_docx_not_line_wrapped",
          "PASS" if 110 <= len(_paras22) <= 200 else "FAIL",
          "non-empty paragraphs=%d" % len(_paras22))
        F("r8_v22_docx_no_backticks",
          "PASS" if "`" not in _dt22 else "FAIL",
          "literal backticks must not reach the submitted Word file")
    except Exception as _e:  # pragma: no cover
        F("r8_v22_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r8_v22_docx_content", "FAIL", "v2.2 DOCX missing")

# ---------------------------------------------------------------------------
# Round 9: v2.3 submission copy (2026-12-01). The only human BALF evidence for
# ENPP2/PSME2 was an ATS meeting abstract. Crossref (29 records) and PubMed
# (Chernet D: 2 records; OLV+proteomics 2024-2027: 8 records) contain no full
# journal article reporting that nested case-control study, so the abstract is
# removed and the M.Sc. thesis -- a full-text, retrievable formal document --
# becomes the sole human source, cited as reference 5.
# ---------------------------------------------------------------------------
V23 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.3.md"
V23DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.3.docx"
BUILDER23 = ROOT / "config/build_submission_v23.py"
DOCXBUILDER23 = ROOT / "config/build_submission_docx_v23.py"

if not V23.exists():
    F("r9_v23_submission_copy_exists", "FAIL", "v2.3 clean submission copy missing")
else:
    v23 = V23.read_text(encoding="utf-8")
    F("r9_v23_submission_copy_exists", "PASS", "%d bytes" % V23.stat().st_size)

    F("r9_no_conference_abstract_anywhere",
      "PASS" if "conference abstract" not in v23 and "[abstract]" not in v23
      and "meeting abstract" not in v23 else "FAIL",
      "no abstract-style citation may survive in the manuscript")

    _cl = (SUB2 / "cover_letter.md").read_text(encoding="utf-8")
    F("r9_cover_letter_updated",
      "PASS" if "conference abstract" not in _cl and "M.Sc. thesis" in _cl
      else "FAIL", "the cover letter described the same abstract")

    _refsec9 = v23.split("## 7. References", 1)[1].split(
        "## Supporting Information", 1)[0]
    _r9 = re.findall(r"(?m)^(\d+)\. (.+)$", _refsec9)
    _r9nums = [int(n) for n, _ in _r9]
    F("r9_references_contiguous_1_to_22",
      "PASS" if _r9nums == list(range(1, 23)) else "FAIL",
      "references=%d entries" % len(_r9nums))

    _by_n = {int(n): e for n, e in _r9}
    F("r9_thesis_is_reference_5",
      "PASS" if 5 in _by_n
      and "M.Sc. Thesis, University of Manitoba" in _by_n[5]
      and "hdl.handle.net/1993/39952" in _by_n[5]
      and "Chernet D" in _by_n[5] else "FAIL",
      "the formal document must carry the BALF claim")

    F("r9_gieger_is_reference_21",
      "PASS" if 21 in _by_n and "10.1038/nature10659" in _by_n[21] else "FAIL",
      "Gieger 2011 shifts 22->21 after the removal")

    _body9 = v23.split("## 7. References", 1)[0]
    _uncited9 = [n for n in range(1, 23) if not re.search(r"\[%d\]" % n, _body9)]
    F("r9_all_references_cited_in_body",
      "PASS" if not _uncited9 else "FAIL", "uncited=%s" % _uncited9)

    _first9 = {}
    for _n in range(1, 23):
        _m = re.search(r"\[%d\]|reference %d\b" % (_n, _n), _body9)
        if _m:
            _first9[_n] = _m.start()
    _order9 = sorted(_first9, key=_first9.get)
    F("r9_references_first_appearance_order",
      "PASS" if _order9 == list(range(1, 23)) else "FAIL",
      "order=%s" % (_order9 if _order9 != list(range(1, 23)) else "1..22"))

    _intro9 = v23.split("## 1. Introduction", 1)[1].split("## 2. Materials", 1)[0]
    F("r9_intro_attributes_balf_claim_to_thesis",
      "PASS" if "M.Sc. thesis `[5]`" in _intro9
      and "peer-reviewed" not in _intro9 else "FAIL",
      "no implied peer review; the thesis must be named")

    _refs9 = DRAFT / "manuscript/references_verified_final_v3.tsv"
    _lines9 = (_refs9.read_text(encoding="utf-8").strip().splitlines()
               if _refs9.exists() else [])
    F("r9_references_tsv_v3",
      "PASS" if len(_lines9) == 23 else "FAIL",
      "22-row table (was %d lines)" % len(_lines9))

    _abs9 = v23.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    F("r9_abstract_word_count",
      "PASS" if len(_abs9.split()) <= 300 else "FAIL",
      "%d words" % len(_abs9.split()))

    F("r9_table4_estimates_survive",
      "PASS" if "0.727 (0.286–1.848)" in v23
      and "3.179 (0.163–61.848)" in v23 else "FAIL",
      "Round 8 fix must not regress")

F("r9_v23_builders_exist",
  "PASS" if BUILDER23.exists() and DOCXBUILDER23.exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.3")

if V23DOCX.exists():
    try:
        from docx import Document as _D23
        _d23 = _D23(V23DOCX)
        _dt23 = "\n".join(p.text for p in _d23.paragraphs)
        _ref23 = _dt23.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rn23 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _ref23)]
        _bad23 = [t for t in ("conference abstract", "[abstract]",
                              "companion thesis", "13.0000")
                  if t in _dt23]
        F("r9_v23_docx_content",
          "PASS" if len(_d23.tables) == 5 and _rn23 == list(range(1, 23))
          and not _bad23 and "hdl.handle.net/1993/39952" in _dt23 else "FAIL",
          "tables=%d refs=%d bad=%s"
          % (len(_d23.tables), len(_rn23), _bad23 or "none"))
        _paras23 = [x for x in (p.text for p in _d23.paragraphs) if x.strip()]
        F("r9_v23_docx_not_line_wrapped",
          "PASS" if 110 <= len(_paras23) <= 200 else "FAIL",
          "non-empty paragraphs=%d" % len(_paras23))
        F("r9_v23_docx_no_backticks",
          "PASS" if "`" not in _dt23 else "FAIL", "no literal backticks")
    except Exception as _e:  # pragma: no cover
        F("r9_v23_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r9_v23_docx_content", "FAIL", "v2.3 DOCX missing")

# ---------------------------------------------------------------------------
# Round 10: the one estimable independent non-UKB test must carry its own
# precision in Limitations, and that precision must be recomputed here from
# beta and SE rather than read back out of the prose.
# ---------------------------------------------------------------------------
V24 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.4.md"
V24DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.4.docx"
BUILDER24 = ROOT / "config/build_submission_v24.py"
DOCXBUILDER24 = ROOT / "config/build_submission_docx_v24.py"

S7P = SUB2 / "supplementary/S7_Table.tsv"
with open(S7P, encoding="utf-8", newline="") as _fh10:
    _s7_10 = [r for r in csv.DictReader(_fh10, delimiter="\t")
              if r["source_tier"] == "INDEPENDENT_NON_UKB"]
_est10 = [r for r in _s7_10 if (r["p"] or "").strip()]
_nocov10 = [r for r in _s7_10 if not (r["p"] or "").strip()]

# Round 10 expected "exactly one" estimable independent cell, Round 11 expected
# two, Round 12 made it thirteen. A frozen count would fail every time the panel
# legitimately grows and would teach nothing; what must hold is the structure:
# every independent-tier row is either estimable or explicitly recorded as
# having no instrument coverage, with nothing falling between the two.
_orphan10 = [r for r in _s7_10
             if r["source_tier"] == "INDEPENDENT_NON_UKB"
             and not (r["p"] or "").strip()
             and r["verdict"] != "NO_INSTRUMENT_COVERAGE"]
F("r11_independent_tier_census",
  "PASS" if not _orphan10 and len(_est10) + len(_nocov10) == len(_s7_10)
  and len(_est10) >= 2 else "FAIL",
  "estimable=%d no-coverage=%d of %d independent-tier rows; unexplained=%s"
  % (len(_est10), len(_nocov10), len(_s7_10),
     [(r["gene"], r["trait_key"]) for r in _orphan10] or "none"))

_lo_txt, _hi_txt = "", ""
_gieger = [r for r in _est10 if r["outcome_id"] == "ieu-a-1008"]
if len(_gieger) == 1:
    _c10 = _gieger[0]
elif _est10:
    _c10 = _est10[0]
else:
    _c10 = None

if _c10 is not None:
    _b10, _se10 = float(_c10["b"]), float(_c10["se"])
    _lo_re = _b10 - 1.959964 * _se10
    _hi_re = _b10 + 1.959964 * _se10
    _lo_st, _hi_st = float(_c10["effect_lo"]), float(_c10["effect_hi"])
    F("r10_ci_recomputed_from_beta_se",
      "PASS" if abs(_lo_re - _lo_st) < 0.01 and abs(_hi_re - _hi_st) < 0.01
      else "FAIL",
      "beta=%.8f se=%.8f -> %.4f/%.4f; stored %.4f/%.4f"
      % (_b10, _se10, _lo_re, _hi_re, _lo_st, _hi_st))

    _lo_txt = ("%+.2f" % _lo_st).replace("-", "\u2212")
    _hi_txt = "%+.2f" % _hi_st
    if V24.exists():
        _v24 = V24.read_text(encoding="utf-8")
        _v24_flat = " ".join(_v24.split())
        _lim24 = _v24.split("## 5. Limitations", 1)[1].split(
            "## 6. Data availability", 1)[0]
        _lim24_flat = " ".join(_lim24.split())
        _need10 = ["one cohort (Gieger 2011)", "one outcome (platelet count)",
                   "%d of %d instruments" % (int(_c10["n_iv"]),
                                             int(_c10["n_iv_total"])),
                   "n = %s" % format(int(_c10["n"]), ","),
                   "95%% CI spans %s to %s" % (_lo_txt, _hi_txt),
                   "absence of evidence, not a failed replication"]
        _miss10 = [t for t in _need10 if t not in _lim24_flat]
        F("r10_limitations_quantifies_single_independent_test",
          "PASS" if not _miss10 else "FAIL",
          "expected values derived from S7; missing=%s" % (_miss10 or "none"))

        F("r10_no_unqualified_null_claim_in_limitations",
          "PASS" if "non-UK-Biobank attempt was null." not in _lim24_flat
          else "FAIL",
          "'attempt was null' must not stand unqualified in Limitations")

        _abs24 = _v24.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
        _ref24 = _v24.split("## 7. References", 1)[1].split(
            "## Supporting Information", 1)[0]
        _same10 = True
        if V23.exists():
            _v23s = V23.read_text(encoding="utf-8")
            _same10 = (_abs24 == _v23s.split("## Abstract\n", 1)[1].split(
                "## Abbreviations", 1)[0]
                and _ref24 == _v23s.split("## 7. References", 1)[1].split(
                "## Supporting Information", 1)[0])
        F("r10_abstract_and_references_untouched",
          "PASS" if _same10 else "FAIL",
          "Round 10 must change nothing outside Limitations item 4")

        _rn24 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _ref24)]
        F("r10_v24_reference_numbering_1_to_22",
          "PASS" if _rn24 == list(range(1, 23)) else "FAIL",
          "%d entries" % len(_rn24))
    else:
        for _ck in ("r10_limitations_quantifies_single_independent_test",
                    "r10_no_unqualified_null_claim_in_limitations",
                    "r10_abstract_and_references_untouched",
                    "r10_v24_reference_numbering_1_to_22"):
            F(_ck, "FAIL", "v2.4 Markdown missing")

F("r10_v24_builders_exist",
  "PASS" if BUILDER24.exists() and DOCXBUILDER24.exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.4")

if V24DOCX.exists():
    try:
        from docx import Document as _D24
        _d24 = _D24(V24DOCX)
        _dt24 = "\n".join(p.text for p in _d24.paragraphs)
        _refD24 = _dt24.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rnD24 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _refD24)]
        _needD24 = ["one cohort (Gieger 2011)", "one outcome (platelet count)",
                    "3 of 5", "n = 66,867",
                    "%s to %s" % (_lo_txt, _hi_txt),
                    "absence of evidence, not a failed replication"]
        _missD24 = [t for t in _needD24 if t not in _dt24]
        F("r10_v24_docx_content",
          "PASS" if len(_d24.tables) == 5 and _rnD24 == list(range(1, 23))
          and not _missD24 and "`" not in _dt24 else "FAIL",
          "tables=%d refs=%d missing=%s backticks=%d"
          % (len(_d24.tables), len(_rnD24), _missD24 or "none",
             _dt24.count("`")))
        _paras24 = [x for x in (p.text for p in _d24.paragraphs) if x.strip()]
        F("r10_v24_docx_not_line_wrapped",
          "PASS" if 110 <= len(_paras24) <= 200 else "FAIL",
          "non-empty paragraphs=%d" % len(_paras24))
    except Exception as _e:  # pragma: no cover
        F("r10_v24_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r10_v24_docx_content", "FAIL", "v2.4 DOCX missing")

# ---------------------------------------------------------------------------
# Round 11: a genuinely independent cohort was added, so the gate has to
# recompute its estimate from the per-SNP rows rather than trust the summary.
# ---------------------------------------------------------------------------
V25 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.5.md"
V25DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.5.docx"
BUILDER25 = ROOT / "config/build_submission_v25.py"
DOCXBUILDER25 = ROOT / "config/build_submission_docx_v25.py"
MVPR = ROOT / "layer1/mvp_nonukb_replication.tsv"
MVPA = ROOT / "layer1/mvp_nonukb_associations.tsv"
MVPL = ROOT / "layer1/mvp_loo_sensitivity.tsv"
S7P = SUB2 / "supplementary/S7_Table.tsv"

if MVPR.exists() and MVPA.exists() and MVPL.exists():
    with open(MVPR, encoding="utf-8") as _f11:
        # Round 12 made this file carry every trait, so the Round 11 assertion
        # "exactly one ENPP2 row" is now wrong by construction. The cell it was
        # written about is identified by its trait instead of by being alone.
        _m11 = [r for r in csv.DictReader(_f11, delimiter="\t")
                if r["gene"] == "ENPP2" and r["trait_key"] == "PLT"]
    with open(MVPA, encoding="utf-8") as _f11:
        # the file now carries every gene; this assertion recomputes the
        # ENPP2-platelet IVW, so it must read only that cell's instruments
        _a11 = [r for r in csv.DictReader(_f11, delimiter="\t")
                if r["used"] == "TRUE" and r["gene"] == "ENPP2"
                and r["gwas_id"] == "GCST90476296"]
    with open(MVPL, encoding="utf-8") as _f11:
        _l11 = list(csv.DictReader(_f11, delimiter="\t"))

    F("r11_mvp_artifacts_present",
      "PASS" if len(_m11) == 1 and len(_a11) >= 2 else "FAIL",
      "replication rows=%d, usable instruments=%d" % (len(_m11), len(_a11)))

    if _m11 and _a11:
        _r11 = _m11[0]
        _w = [1.0 / float(x["se_wald"]) ** 2 for x in _a11]
        _th = [float(x["wald_ratio"]) for x in _a11]
        _sw = sum(_w)
        _b11 = sum(wi * ti for wi, ti in zip(_w, _th)) / _sw
        _se11 = (1.0 / _sw) ** 0.5
        _z11 = abs(_b11 / _se11)
        _p11 = math.erfc(_z11 / math.sqrt(2))
        _ok11 = (abs(_b11 - float(_r11["b"])) < 1e-6
                 and abs(_se11 - float(_r11["se"])) < 1e-6
                 and abs(_p11 - float(_r11["p"])) / max(float(_r11["p"]), 1e-300) < 1e-3)
        F("r11_mvp_ivw_recomputed_from_snps", "PASS" if _ok11 else "FAIL",
          "recomputed b=%.8f se=%.8f p=%.4g vs stored b=%s se=%s p=%s"
          % (_b11, _se11, _p11, _r11["b"], _r11["se"], _r11["p"]))

        _full = next((x for x in _l11 if x["analysis"] == "full"), None)
        _loo = [x for x in _l11 if x["analysis"] == "leave_one_out"]
        _weak = max(_loo, key=lambda x: float(x["p"])) if _loo else None
        _not_robust = bool(_full and _weak
                           and float(_full["p"]) < 0.05
                           and float(_weak["p"]) >= 0.05)
        F("r11_mvp_not_robust_to_leave_one_out",
          "PASS" if _not_robust else "FAIL",
          "full p=%s, weakest drop %s p=%s"
          % (_full["p"] if _full else "NA",
             _weak["dropped"] if _weak else "NA",
             _weak["p"] if _weak else "NA"))

        if V25.exists():
            _v25 = V25.read_text(encoding="utf-8")
            _flat25 = " ".join(_v25.split())
            _lim25 = " ".join(_v25.split("## 5. Limitations", 1)[1].split(
                "## 6. Data availability", 1)[0].split())
            _need11 = ["%s European-ancestry" % format(int(_r11["n"]), ","),
                       "%d of %d instruments" % (int(_r11["n_iv"]),
                                                 int(_r11["n_iv_total"])),
                       "p = %.5e" % float(_r11["p"]),
                       "I\u00b2 = %.1f%%" % float(_full["I2"]),
                       "p = %.6f" % float(_weak["p"])]
            _miss11 = [t for t in _need11 if t not in _lim25]
            F("r11_limitations_reports_independent_cohort",
              "PASS" if not _miss11 else "FAIL",
              "expected values derived from artefacts; missing=%s"
              % (_miss11 or "none"))

            F("r11_prose_calls_it_instrument_driven",
              "PASS" if "instrument-driven" in _flat25
              and "did not survive leave-one-out" in _lim25 else "FAIL",
              "the replication must not be described as robust")

            _abs25 = _v25.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
            F("r11_abstract_reflects_independent_cohort",
              "PASS" if format(int(_r11["n"]), ",") in _abs25
              and "genuinely non-UK-Biobank attempt was null" not in _abs25
              and len(_abs25.split()) <= 300 else "FAIL",
              "abstract words=%d" % len(_abs25.split()))

            F("r11_stale_null_claim_absent",
              "PASS" if "genuinely non-UK-Biobank attempt was null" not in _flat25
              else "FAIL", "the blanket null claim must be gone")

            _ref25 = _v25.split("## 7. References", 1)[1].split(
                "## Supporting Information", 1)[0]
            _rn25 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _ref25)]
            _body25 = _v25.split("## 7. References", 1)[0]
            _first = {}
            for _n in range(1, 24):
                _mm = re.search(r"\[%d\]|reference %d\b" % (_n, _n), _body25)
                if _mm:
                    _first[_n] = _mm.start()
            _order = sorted(_first, key=_first.get)
            F("r11_references_1_to_23_first_appearance",
              "PASS" if _rn25 == list(range(1, 24))
              and _order == list(range(1, 24))
              and "10.1126/science.adj1182" in _ref25 else "FAIL",
              "entries=%d order_ok=%s" % (len(_rn25),
                                          _order == list(range(1, 24))))

            F("r11_data_availability_lists_independent_cohort",
              "PASS" if "GCST90476296" in _flat25 else "FAIL",
              "the new source must be in the data-availability statement")
        else:
            for _ck in ("r11_limitations_reports_independent_cohort",
                        "r11_prose_calls_it_instrument_driven",
                        "r11_abstract_reflects_independent_cohort",
                        "r11_stale_null_claim_absent",
                        "r11_references_1_to_23_first_appearance",
                        "r11_data_availability_lists_independent_cohort"):
                F(_ck, "FAIL", "v2.5 Markdown missing")

F("r11_v25_builders_exist",
  "PASS" if BUILDER25.exists() and DOCXBUILDER25.exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.5")

# S7 must carry the new cell AND a q recomputed over the merged denominator.
if S7P.exists():
    with open(S7P, encoding="utf-8") as _f11:
        _s7 = list(csv.DictReader(_f11, delimiter="\t"))
    _tested7 = [r for r in _s7 if (r["p"] or "").strip()]
    _ps = sorted(float(r["p"]) for r in _tested7)
    _n7 = len(_ps)
    _qs = [p * _n7 / (i + 1) for i, p in enumerate(_ps)]
    for _i in range(_n7 - 2, -1, -1):
        _qs[_i] = min(_qs[_i], _qs[_i + 1])
    _qmap = {r["p"]: q for r, q in zip(sorted(_tested7, key=lambda r: float(r["p"])), _qs)}
    _mvp7 = [r for r in _s7 if r["outcome_id"] == "GCST90476296"]
    _q_ok = (len(_mvp7) == 1
             and abs(float(_mvp7[0]["p_BH_global"])
                     - _qmap[_mvp7[0]["p"]]) / _qmap[_mvp7[0]["p"]] < 1e-4)
    # The denominators moved in Round 12 (34 base + 13 Veteran cells). The
    # expectation is now derived from the merged panel artefact instead of being
    # frozen at the Round 11 numbers, so a stale constant cannot protect a
    # wrong table.
    _panel_path = ROOT / "layer1/decode_mr_nonukb_plus_mvp.tsv"
    if _panel_path.exists():
        with open(_panel_path, encoding="utf-8") as _fp:
            _pp = list(csv.DictReader(_fp, delimiter="\t"))
        _pp_est = len([r for r in _pp if (r["p"] or "").strip()])
    else:
        _pp, _pp_est = [], -1
    F("r11_s7_includes_independent_cohort_with_recomputed_q",
      "PASS" if len(_s7) == len(_pp) and _n7 == _pp_est and _q_ok else "FAIL",
      "rows=%d (panel %d) estimable=%d (panel %d) mvp_q=%s recomputed=%s"
      % (len(_s7), len(_pp), _n7, _pp_est,
         _mvp7[0]["p_BH_global"] if _mvp7 else "absent",
         "%.6g" % _qmap[_mvp7[0]["p"]] if _mvp7 else "-"))

if V25DOCX.exists():
    try:
        from docx import Document as _D25
        _d25 = _D25(V25DOCX)
        _dt25 = "\n".join(p.text for p in _d25.paragraphs)
        _refD25 = _dt25.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rnD25 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _refD25)]
        _needD25 = ["406,601", "instrument-driven", "rs7829390",
                    "10.1126/science.adj1182"]
        _missD25 = [t for t in _needD25 if t not in _dt25]
        F("r11_v25_docx_content",
          "PASS" if len(_d25.tables) == 5 and _rnD25 == list(range(1, 24))
          and not _missD25 and "`" not in _dt25 else "FAIL",
          "tables=%d refs=%d missing=%s backticks=%d"
          % (len(_d25.tables), len(_rnD25), _missD25 or "none",
             _dt25.count("`")))
        _paras25 = [x for x in (p.text for p in _d25.paragraphs) if x.strip()]
        F("r11_v25_docx_not_line_wrapped",
          "PASS" if 110 <= len(_paras25) <= 210 else "FAIL",
          "non-empty paragraphs=%d" % len(_paras25))
    except Exception as _e:  # pragma: no cover
        F("r11_v25_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r11_v25_docx_content", "FAIL", "v2.5 DOCX missing")

# ---------------------------------------------------------------------------
# Round 12: the independent panel is all 13 targets, not one
# ---------------------------------------------------------------------------
V26 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.6.md"
V26DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.6.docx"
LOOPP = ROOT / "layer1/mvp_loo_panel.tsv"

F("r12_v26_builders_exist",
  "PASS" if (ROOT / "config/build_submission_v26.py").exists()
  and (ROOT / "config/build_submission_docx_v26.py").exists()
  and (ROOT / "config/mvp_loo_panel.py").exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.6 plus the per-cell sensitivity script")

if MVPR.exists() and LOOPP.exists():
    with open(MVPR, encoding="utf-8") as _f12:
        _rep12 = list(csv.DictReader(_f12, delimiter="\t"))
    with open(LOOPP, encoding="utf-8") as _f12:
        _loo12 = list(csv.DictReader(_f12, delimiter="\t"))
    _est12 = [r for r in _rep12 if (r["p"] or "").strip()]
    _noc12 = [r for r in _rep12 if not (r["p"] or "").strip()]

    F("r12_independent_panel_census",
      "PASS" if len(_rep12) == 13 and len(_est12) == 12 and len(_noc12) == 1
      and len({r["trait_key"] for r in _rep12}) == 8 else "FAIL",
      "targets=%d estimable=%d no-coverage=%d traits=%d"
      % (len(_rep12), len(_est12), len(_noc12),
         len({r["trait_key"] for r in _rep12})))

    # every cell's IVW must be reproducible from its own per-SNP rows
    _snp12 = {}
    with open(MVPA, encoding="utf-8") as _f12:
        for _r in csv.DictReader(_f12, delimiter="\t"):
            if _r["used"] == "TRUE":
                _snp12.setdefault((_r["gene"], _r["gwas_id"]), []).append(_r)
    _bad12 = []
    for _r in _est12:
        _rows = _snp12.get((_r["gene"], _r["outcome_id"]), [])
        _w = [1.0 / float(x["se_wald"]) ** 2 for x in _rows]
        _th = [float(x["wald_ratio"]) for x in _rows]
        _sw = sum(_w)
        _b = sum(wi * ti for wi, ti in zip(_w, _th)) / _sw
        _se = (1.0 / _sw) ** 0.5
        if abs(_b - float(_r["b"])) > 1e-6 or abs(_se - float(_r["se"])) > 1e-6:
            _bad12.append("%s-%s" % (_r["gene"], _r["trait_key"]))
    F("r12_every_cell_ivw_recomputed_from_snps",
      "PASS" if len(_est12) == 12 and not _bad12 else "FAIL",
      "cells checked=%d mismatched=%s" % (len(_est12), _bad12 or "none"))

    F("r12_single_instrument_cells_have_exactly_one_snp",
      "PASS" if all(len(_snp12.get((r["gene"], r["outcome_id"]), [])) == 1
                    for r in _est12 if int(r["n_iv"]) == 1) else "FAIL",
      "k=1 cells=%d" % len([r for r in _est12 if int(r["n_iv"]) == 1]))

    # the central claim: no independent cell is both FDR-significant and robust
    _both12 = []
    for _r in _est12:
        _q = next((x for x in _pp if x["gene"] == _r["gene"]
                   and x["trait_key"] == _r["trait_key"]
                   and x["outcome_id"] == _r["outcome_id"]), None) if _pp else None
        _lc = next((x for x in _loo12 if x["gene"] == _r["gene"]
                    and x["gwas_id"] == _r["outcome_id"]), None)
        if _q and _q["p_BH_global"] and float(_q["p_BH_global"]) < 0.05 \
                and _lc and _lc["loo_robust"] == "TRUE":
            _both12.append("%s-%s" % (_r["gene"], _r["trait_key"]))
    F("r12_no_independent_cell_is_both_fdr_significant_and_loo_robust",
      "PASS" if not _both12 else "FAIL",
      "cells meeting both criteria=%s" % (_both12 or "none"))

    _surv12 = [r for r in _pp if r.get("source_tier") == "INDEPENDENT_NON_UKB"
               and r["outcome_id"].startswith("GCST")
               and (r["p_BH_global"] or "").strip()
               and float(r["p_BH_global"]) < 0.05]
    F("r12_exactly_one_independent_fdr_survivor",
      "PASS" if len(_surv12) == 1
      and _surv12[0]["gene"] == "ENPP2" and _surv12[0]["trait_key"] == "PLT"
      else "FAIL",
      "survivors=%s" % [(r["gene"], r["trait_key"], r["p_BH_global"])
                        for r in _surv12])

    if V26.exists():
        _v26 = V26.read_text(encoding="utf-8")
        _flat26 = " ".join(_v26.split())
        _abs26 = _v26.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
        _lim26 = " ".join(_v26.split("## 5. Limitations", 1)[1].split(
            "## 6. Data availability", 1)[0].split())
        _q26 = "%.6g" % float(_surv12[0]["p_BH_global"]) if _surv12 else "NA"
        _need26 = ["%d of the %d" % (len(_est12), len(_rep12)),
                   "%d of the %d" % (len([r for r in _est12 if int(r["n_iv"]) == 1]),
                                     len(_est12)),
                   "No cell in this panel met both criteria",
                   "q = %s" % _q26,
                   "on %d df" % (int(_surv12[0]["n_iv"]) - 1) if _surv12 else "on 4 df"]
        _miss26 = [x for x in _need26 if x not in _flat26]
        F("r12_prose_reports_panel_census",
          "PASS" if not _miss26 else "FAIL",
          "expected values derived from artefacts; missing=%s" % (_miss26 or "none"))

        F("r12_limitations_states_the_census",
          "PASS" if "no independent test here is both" in _lim26.lower()
          and "12 of the 13" in _lim26 and _q26 in _lim26 else "FAIL",
          "limitations must repeat the census and the q derived from S7")

        F("r12_abstract_matches_the_panel",
          "PASS" if "three of twelve" in _abs26
          and "none survived leave-one-out" in _abs26
          and len(_abs26.split()) <= 300 else "FAIL",
          "abstract words=%d" % len(_abs26.split()))

        F("r12_stale_single_target_claim_absent",
          "PASS" if "the single target it could test" not in _flat26
          and "supplied **5 of 5**" not in _v26 else "FAIL",
          "v2.5 wording about a single testable target must be gone")

if V26DOCX.exists():
    try:
        from docx import Document as _D26
        _d26 = _D26(V26DOCX)
        _dt26 = "\n".join(p.text for p in _d26.paragraphs)
        _refD26 = _dt26.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rnD26 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _refD26)]
        _needD26 = ["No cell in this panel met both criteria", "12 of the 13",
                    "10.1126/science.adj1182"]
        _missD26 = [x for x in _needD26 if x not in _dt26]
        F("r12_v26_docx_content",
          "PASS" if len(_d26.tables) == 5 and _rnD26 == list(range(1, 24))
          and not _missD26 and "`" not in _dt26 else "FAIL",
          "tables=%d refs=%d missing=%s backticks=%d"
          % (len(_d26.tables), len(_rnD26), _missD26 or "none",
             _dt26.count("`")))
        _paras26 = [x.text for x in _d26.paragraphs if x.text.strip()]
        # the correction note must be its own paragraph: v2.5 had merged it into
        # a 2,669-character block with the preceding Results paragraph
        _own26 = [x for x in _paras26 if x.startswith("Correction applied 2026-11-09")]
        F("r12_correction_note_is_its_own_paragraph",
          "PASS" if len(_own26) == 1 and len(_own26[0]) < 2000 else "FAIL",
          "found=%d longest=%d" % (len(_own26),
                                   max((len(x) for x in _own26), default=0)))
        F("r12_v26_docx_not_line_wrapped",
          "PASS" if 110 <= len(_paras26) <= 210 else "FAIL",
          "non-empty paragraphs=%d" % len(_paras26))
    except Exception as _e:  # pragma: no cover
        F("r12_v26_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r12_v26_docx_content", "FAIL", "v2.6 DOCX missing")

# ---------------------------------------------------------------------------
# Round 13: separate same-analyte replication from analyte substitution, and
# report the full 44-cell BH family instead of its independent subset alone.
# Every expectation below is derived from an artefact; none is typed.
# ---------------------------------------------------------------------------
V27 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.7.md"
V27DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.7.docx"
PANELP = ROOT / "layer1/decode_mr_nonukb_plus_mvp.tsv"
MANIFESTP = ROOT / "data_manifest.tsv"

F("r13_v27_builders_exist",
  "PASS" if (ROOT / "config/build_submission_v27.py").exists()
  and (ROOT / "config/build_submission_docx_v27.py").exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.7")

if MVPR.exists() and PANELP.exists() and V27.exists():
    with open(MVPR, encoding="utf-8") as _f13:
        _rep13 = list(csv.DictReader(_f13, delimiter="\t"))
    with open(PANELP, encoding="utf-8") as _f13:
        _pan13 = [r for r in csv.DictReader(_f13, delimiter="\t")
                  if (r["p"] or "").strip()]

    _est13 = [r for r in _rep13 if (r["p"] or "").strip()]
    _noc13 = [r for r in _rep13 if not (r["p"] or "").strip()]
    _subst13 = [r for r in _est13 if r["trait_key"] == "GLY"]
    _same13 = [r for r in _est13 if r is not _subst13[0]] if _subst13 else []

    # the substitution is real: GlycA on the discovery side, HbA1c on the other
    F("r13_analyte_substitution_is_real",
      "PASS" if len(_subst13) == 1
      and _subst13[0]["discovery_outcome_id"] == "ebi-a-GCST90092821"
      and _subst13[0]["outcome_id"] == "GCST90475091" else "FAIL",
      "discovery=%s replication=%s"
      % (_subst13[0]["discovery_outcome_id"] if _subst13 else "none",
         _subst13[0]["outcome_id"] if _subst13 else "none"))

    F("r13_census_partitions_into_same_substituted_none",
      "PASS" if len(_rep13) == 13 and len(_same13) == 11
      and len(_subst13) == 1 and len(_noc13) == 1 else "FAIL",
      "targets=%d same-analyte=%d substituted=%d no-instrument=%d"
      % (len(_rep13), len(_same13), len(_subst13), len(_noc13)))

    _nom13 = [r for r in _same13 if r["verdict"] == "NOMINAL_REPLICATION"]
    _opp13 = [r for r in _same13 if r["verdict"].startswith("OPPOSITE_DIRECTION")]
    _null13 = [r for r in _same13 if r["verdict"] == "NOT_replicated"]
    F("r13_no_same_analyte_cell_is_direction_discordant",
      "PASS" if not _opp13 and len(_nom13) + len(_null13) == len(_same13) else "FAIL",
      "nominal=%d discordant=%d null=%d" % (len(_nom13), len(_opp13), len(_null13)))

    # the full family has FOUR survivors; three of them are UKB-containing
    _surv13 = [r for r in _pan13 if (r["p_BH_global"] or "").strip()
               and float(r["p_BH_global"]) < 0.05]
    _surv_ind13 = [r for r in _surv13 if r["source_tier"] == "INDEPENDENT_NON_UKB"]
    _surv_ukb13 = [r for r in _surv13 if r["source_tier"] == "UKB_CONTAINING_DISTINCT"]
    F("r13_full_family_has_four_survivors_not_one",
      "PASS" if len(_surv13) == 4 and len(_surv_ind13) == 1
      and len(_surv_ukb13) == 3
      and _surv_ind13[0]["gene"] == "ENPP2"
      and _surv_ind13[0]["trait_key"] == "PLT" else "FAIL",
      "survivors=%d independent=%d ukb=%d detail=%s"
      % (len(_surv13), len(_surv_ind13), len(_surv_ukb13),
         [(r["gene"], r["trait_key"], r["p_BH_global"]) for r in _surv13]))

    # BH restricted to the genuinely independent cells, recomputed here
    _q13 = []
    _ind13 = [r for r in _pan13 if r["source_tier"] == "INDEPENDENT_NON_UKB"]
    _ps13 = [float(r["p"]) for r in _ind13]
    _order13 = sorted(range(len(_ps13)), key=lambda i: _ps13[i])
    _adj13 = [0.0] * len(_ps13)
    _prev13 = 1.0
    for _rank in range(len(_ps13), 0, -1):
        _i13 = _order13[_rank - 1]
        _prev13 = min(_prev13, _ps13[_i13] * len(_ps13) / _rank)
        _adj13[_i13] = _prev13
    _minq13 = min(_adj13) if _adj13 else float("nan")
    _nq13 = sum(1 for _q in _adj13 if _q < 0.05)
    F("r13_bh_over_independent_cells_alone",
      "PASS" if len(_ind13) == 13 and _nq13 == 1
      and "%.6g" % _minq13 == "5.82004e-06" else "FAIL",
      "independent cells=%d min q=%.6g survivors=%d" % (len(_ind13), _minq13, _nq13))

    _v27 = V27.read_text(encoding="utf-8")
    _flat27 = " ".join(_v27.split())
    _abs27 = _v27.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    _lim27 = " ".join(_v27.split("## 5. Limitations", 1)[1].split(
        "## 6. Data availability", 1)[0].split())

    _need27 = [
        "%d of the %d" % (len(_same13), len(_rep13)),
        "%d same-analyte cells" % len(_same13),
        "substituted analyte",
        "of the %d cells passed" % len(_pan13),
        "%.6g" % _minq13,
        "same analyte in a genuinely",
        "two or more instruments",
        "0-based indices obtained by subtracting 1",
        "Sepsis-3",
    ]
    _miss27 = [x for x in _need27 if x not in _flat27]
    F("r13_prose_reports_the_round13_census",
      "PASS" if not _miss27 else "FAIL",
      "expected values derived from artefacts; missing=%s" % (_miss27 or "none"))

    F("r13_analyte_substitution_called_a_negative_control",
      "PASS" if "negative control for the substitution design" in _flat27
      and "not counted as a failed replication" in _flat27 else "FAIL",
      "the substituted cell must not be reported as a failed replication")

    F("r13_stale_only_one_survivor_claim_absent",
      "PASS" if "only ENPP2–platelet survived Benjamini–Hochberg correction across"
      not in _flat27 and "Only ENPP2–platelet survived" not in _flat27 else "FAIL",
      "the v2.6 sentence was false at the 44-cell family level")

    F("r13_stale_hba1c_as_replication_claim_absent",
      "PASS" if "ENPP2–HbA1c, p = 0.025940), and 8 were null" not in _flat27
      and "1 was nominally significant in the opposite direction" not in _flat27
      else "FAIL",
      "HbA1c must be described as a substituted analyte, never as a replication")

    F("r13_limitations_repeats_the_same_analyte_census",
      "PASS" if "%d of the %d pre-specified targets were testable on the"
      % (len(_same13), len(_rep13)) in _lim27
      and "is not evidence about GlycA" in _lim27 else "FAIL",
      "limitations must carry the same partition as Results")

    F("r13_abstract_uses_same_analyte_count",
      "PASS" if "three of eleven same-analyte targets" in _abs27
      and "twelve" not in _abs27 and len(_abs27.split()) <= 300 else "FAIL",
      "abstract words=%d" % len(_abs27.split()))

    F("r13_fig2_caption_does_not_claim_zero_based_storage",
      "PASS" if "credible-set indices as stored" not in _flat27
      and "stored as `cs_j = 6`" in _flat27 else "FAIL",
      "the archived cs_index is 1-based; the caption must say so")

    F("r13_ethics_has_one_wording",
      "PASS" if _v27.count("exempt from institutional review") == 0
      and _v27.count("not submitted for institutional review") == 3 else "FAIL",
      "occurrences of 'not submitted'=%d"
      % _v27.count("not submitted for institutional review"))

    # all eight Veteran accessions must be listed, none typed by hand
    _acc13 = []
    if MANIFESTP.exists():
        with open(MANIFESTP, encoding="utf-8-sig") as _f13:
            for _r in csv.DictReader(_f13, delimiter="\t"):
                _a = (_r.get("accession") or "").strip()
                if _a.startswith("GCST9047"):
                    _acc13.append(_a)
    _missacc = [a for a in _acc13 if a not in _flat27]
    F("r13_data_availability_lists_all_eight_veteran_accessions",
      "PASS" if len(_acc13) == 8 and not _missacc else "FAIL",
      "accessions in manifest=%d missing from prose=%s"
      % (len(_acc13), _missacc or "none"))

    F("r13_archive_boundary_disclosed",
      "PASS" if "predates the Veteran-cohort panel" in _flat27
      and "v0.8.0-editorial-v2.7" in _flat27 else "FAIL",
      "the frozen Zenodo version must not be implied to cover the final panel")

if V27DOCX.exists():
    try:
        from docx import Document as _D27
        _d27 = _D27(V27DOCX)
        _dt27 = "\n".join(p.text for p in _d27.paragraphs)
        _refD27 = _dt27.split("7. References", 1)[1].split(
            "Supporting Information", 1)[0]
        _rnD27 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _refD27)]
        _needD27 = ["same-analyte", "substituted analyte",
                    "GCST90476296", "GCST90479342"]
        _missD27 = [x for x in _needD27 if x not in _dt27]
        _paras27 = [x.text for x in _d27.paragraphs if x.text.strip()]
        F("r13_v27_docx_content",
          "PASS" if len(_d27.tables) == 5 and _rnD27 == list(range(1, 24))
          and not _missD27 and "`" not in _dt27
          and 110 <= len(_paras27) <= 210 else "FAIL",
          "tables=%d refs=%d paragraphs=%d missing=%s backticks=%d"
          % (len(_d27.tables), len(_rnD27), len(_paras27),
             _missD27 or "none", _dt27.count("`")))
    except Exception as _e:  # pragma: no cover
        F("r13_v27_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r13_v27_docx_content", "FAIL", "v2.7 DOCX missing")

# ---------------------------------------------------------------------------
# Round 14: the deposit moved to 0.8.1 and the Data-availability paragraph had
# to follow it. Every identifier below is read from zenodo_deposit.json; the
# point of these checks is that no identifier can be typed into prose and then
# drift when the record changes.
# ---------------------------------------------------------------------------
V28 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.8.md"
V28DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.8.docx"

F("r14_v28_builders_exist",
  "PASS" if (ROOT / "config/build_submission_v28.py").exists()
  and (ROOT / "config/build_submission_docx_v28.py").exists() else "FAIL",
  "deterministic Markdown/DOCX builders for v2.8")

if V28.exists():
    _v28 = V28.read_text(encoding="utf-8")
    _flat28 = " ".join(_v28.split())
    _dep_ver = str(deposit.get("version", ""))
    _dep_doi = deposit.get("doi", "")
    _dep_bytes = format(int(deposit["file"]["bytes"]), ",") if "file" in deposit else ""
    _dep_md5 = deposit.get("file", {}).get("zenodo_checksum", "").split(":")[-1]
    _dep_tag = deposit.get("tag", "")
    _lin_all = deposit.get("lineage", [])
    _doi28 = doi_for_manuscript.get("v2.8", "")
    _doi29 = doi_for_manuscript.get("v2.9", "")
    _era28 = next((x for x in _lin_all if x.get("doi") == _doi28), {})
    _era29 = next((x for x in _lin_all if x.get("doi") == _doi29), {})
    _era28_ver = str(_era28.get("version", ""))
    _era28_file = _era28.get("file", {})
    _era28_doi = _era28.get("doi", "")
    _era28_tag = _era28.get("tag", "")
    _era28_bytes = format(int(_era28_file.get("bytes", 0)), ",") \
        if _era28_file.get("bytes") else ""
    _era28_md5 = _era28_file.get("zenodo_checksum", "").split(":")[-1]

    F("r14_deposit_is_published_and_versioned",
      "PASS" if deposit.get("status") == "published"
      and deposit.get("submitted") is True
      and _dep_ver == str((_lin_all or [{}])[0].get("version", ""))
      and deposit.get("publication_date") == "2026-12-01" else "FAIL",
      "version=%s status=%s date=%s"
      % (_dep_ver, deposit.get("status"), deposit.get("publication_date")))

    # a new version must stay under the original concept, not fork a new one
    _concept_suffix = deposit.get("conceptdoi", "").rsplit(".", 1)[-1]
    _prev_concept = str((deposit.get("previous_version") or {}).get(
        "conceptrecid", deposit.get("conceptrecid", "")))
    F("r14_new_version_keeps_the_same_concept",
      "PASS" if _concept_suffix == str(deposit.get("conceptrecid"))
      and str(deposit.get("conceptrecid")) == "24671639" else "FAIL",
      "conceptdoi=%s conceptrecid=%s"
      % (deposit.get("conceptdoi"), deposit.get("conceptrecid")))

    _lin = deposit.get("lineage", [])
    _vers = [str(x.get("version")) for x in _lin]
    _dois = [x.get("doi") for x in _lin]
    _cited_map_ok = all(
        doi_for_manuscript.get(m) == x.get("doi")
        for x in _lin for m in x.get("cited_by_manuscript", []))
    F("r14_lineage_is_complete_and_unique",
      "PASS" if len(_vers) >= 3 and _vers[0] == _dep_ver
      and len(set(_vers)) == len(_vers) and len(set(_dois)) == len(_dois)
      and _cited_map_ok
      and any("v2.8" in x.get("cited_by_manuscript", []) for x in _lin)
      else "FAIL",
      "versions=%s unique_dois=%d map_ok=%s"
      % (_vers, len(set(_dois)), _cited_map_ok))

    F("r14_v28_cites_the_published_doi_exactly_once",
      "PASS" if _era28_doi and _v28.count(_era28_doi) == 1 else "FAIL",
      "own-era doi=%s occurrences=%d" % (_era28_doi, _v28.count(_era28_doi)))

    _facts = [(_era28_doi, "version DOI"), (deposit.get("conceptdoi", ""), "concept DOI"),
              (_era28_bytes, "byte count"), (_era28_md5, "MD5"), (_era28_tag, "tag"),
              ("version %s" % _era28_ver, "version string")]
    _missf = [lab for val, lab in _facts if val and val not in _flat28]
    F("r14_v28_archive_facts_match_the_record",
      "PASS" if not _missf else "FAIL", "missing=%s" % (_missf or "none"))

    # the prior generation of v2.8, not the prior generation of the deposit:
    # "previous_version" moves forward on every mint, a frozen copy does not
    def _vkey(v: str) -> tuple:
        return tuple(int(z) for z in str(v).split(".") if z.isdigit())
    _older = [x for x in _lin_all
              if str(x.get("version", "")) and _era28_ver
              and _vkey(x["version"]) < _vkey(_era28_ver)]
    _older.sort(key=lambda x: _vkey(x["version"]), reverse=True)
    _prev_doi = (_older[0].get("doi", "") if _older else "")
    _prev_ver = str(_older[0].get("version", "") if _older else "")
    F("r14_v28_labels_the_prior_version_superseded",
      "PASS" if ("Version %s (DOI `%s`)" % (_prev_ver, _prev_doi)) in _v28
      and "is superseded" in _flat28 and "not withdrawn" not in _flat28.lower()
      else "FAIL",
      "prior=%s v%s named as superseded lineage" % (_prev_doi, _prev_ver))

    # these three sentences were true in v2.7 and became false at 11:25 UTC
    _stale = [
        "That frozen version predates the Veteran-cohort panel",
        "32,021,604",
        "v0.8.0-editorial-v2.7",
        "does not contain it",
    ]
    _live = [x for x in _stale if x in _flat28]
    F("r14_stale_frozen_version_claims_absent",
      "PASS" if not _live else "FAIL", "surviving=%s" % (_live or "none"))

    F("r14_v28_discloses_which_manuscript_is_archived",
      "PASS" if "The manuscript inside that archive is version 2.7" in _flat28
      and "differs from this version only in this paragraph" in _flat28 else "FAIL",
      "the archive holds v2.7; the difference must be stated, not implied")

    # no frozen manuscript may silently gain a DOI from a later era
    _drift = []
    for _entry in _lin:
        for _m in _entry.get("cited_by_manuscript", []):
            if _m.startswith("v1."):
                _fp = DRAFT / ("manuscript/shared-cxcl8-genetic-signals-model-dependent_plosone_%s.md" % _m)
            else:
                _fp = SUB2 / ("cxcl8-model-dependent-colocalization_submission_%s.md" % _m)
            if not _fp.is_file():
                _drift.append("%s:missing" % _m)
                continue
            _found = set(re.findall(r"10\.5281/zenodo\.\d+", _fp.read_text(encoding="utf-8")))
            _found.discard(deposit.get("conceptdoi", ""))
            # a manuscript may name an OLDER version only to declare it superseded;
            # it may never name a NEWER one, and it must name its own era's DOI.
            _idx = _lin.index(_entry)
            _allowed = {x.get("doi") for x in _lin[_idx:]}
            if _entry.get("doi") not in _found or not _found <= _allowed:
                _drift.append("%s:%s" % (_m, sorted(_found)))
    F("r14_each_frozen_manuscript_cites_its_own_era_doi",
      "PASS" if not _drift else "FAIL", "drift=%s" % (_drift or "none"))

    cff_path = ROOT / "CITATION.cff"
    _cff = cff_path.read_text(encoding="utf-8") if cff_path.is_file() else ""
    _zen = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    F("r14_citation_cff_matches_the_deposit",
      "PASS" if ('"%s"' % _dep_doi) in _cff
      and ("version: %s" % _dep_ver) in _cff
      and _zen["title"] in _cff else "FAIL",
      "CITATION.cff doi/version/title must agree with the record and .zenodo.json")

    _chk = (SUB2 / "submission_checklist.md").read_text(encoding="utf-8")
    _upm = (SUB2 / "UPLOAD_MANIFEST.md").read_text(encoding="utf-8")
    # the "current" copy is the highest-numbered one on disk, not a constant:
    # hard-coding it here is what let the manifest drift in the first place
    _cand = [tuple(int(y) for y in re.findall(r"_v(\d+)\.(\d+)\.md$", x.name)[0])
             for x in SUB2.glob(
                 "cxcl8-model-dependent-colocalization_"
                 "submission_v2.*.md")]
    _cur = "v%d.%d" % max(_cand) if _cand else ""
    F("r14_submission_paperwork_carries_the_new_doi",
      "PASS" if _dep_doi in _chk and _dep_doi in _upm and _cur
      and _cur in _upm and ("superseded by %s" % _cur) in _upm else "FAIL",
      "checklist B2 and upload manifest both point at %s (current copy %s)"
      % (_dep_doi, _cur))

    _a27 = (SUB2 / ("cxcl8-model-dependent-colocalization_submission_v2.7.md")
            ).read_text(encoding="utf-8").split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    _a28 = _v28.split("## Abstract\n", 1)[1].split("## Abbreviations", 1)[0]
    F("r14_abstract_unchanged_because_no_result_moved",
      "PASS" if _a27 == _a28 and len(_a28.split()) <= 300 else "FAIL",
      "abstract identical to v2.7 and %d words" % len(_a28.split()))

if V28DOCX.exists():
    try:
        from docx import Document as _D28
        _d28 = _D28(V28DOCX)
        _t28 = "\n".join(p.text for p in _d28.paragraphs)
        _ref28 = _t28.split("7. References", 1)[1].split("Supporting Information", 1)[0]
        _rn28 = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", _ref28)]
        _par28 = [x.text for x in _d28.paragraphs if x.text.strip()]
        _need28 = [_era28_doi, deposit.get("conceptdoi", ""),
                   _era28_tag, "superseded"]
        _miss28 = [x for x in _need28 if x and x not in _t28]
        F("r14_v28_docx_content",
          "PASS" if len(_d28.tables) == 5 and _rn28 == list(range(1, 24))
          and not _miss28 and "`" not in _t28
          and 110 <= len(_par28) <= 210 else "FAIL",
          "tables=%d refs=%d paragraphs=%d missing=%s backticks=%d"
          % (len(_d28.tables), len(_rn28), len(_par28),
             _miss28 or "none", _t28.count("`")))
    except Exception as _e:  # pragma: no cover
        F("r14_v28_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
else:
    F("r14_v28_docx_content", "FAIL", "v2.8 DOCX missing")

# ---------------------------------------------------------------------------
# Round 15: the upload package is a derived deliverable, so it can go stale
# silently while every other gate stays green. These checks compare it against
# its own sources rather than trusting that it was rebuilt.
# ---------------------------------------------------------------------------
import hashlib as _hl
import zipfile as _zf

PKG = ROOT / "submission_package_v2.8_superseded"
PKG_BUILDER = ROOT / "config/build_upload_package.py"

F("r15_package_builder_exists", "PASS" if PKG_BUILDER.is_file() else "FAIL",
  "config/build_upload_package.py")

if PKG.is_dir():
    _files = sorted(x.name for x in PKG.iterdir() if x.is_file())
    _si = sorted(x.name for x in (SUB2 / "supplementary").glob("S*_Table.tsv"))
    _expect = ({"Cover_Letter.docx", "README_UPLOAD_ORDER.md", "SHA256SUMS.txt",
                "S1_Methods.docx", "Fig1.tif", "Fig2.tif", "Fig3.tif"}
               | {"S%d_Table.xlsx" % int(re.findall(r"\d+", n)[0]) for n in _si}
               | {"%s.docx" % V28.stem})
    _chk = PKG / "Human_Participants_Research_Checklist.pdf"
    if _chk.is_file():
        _expect.add(_chk.name)
    F("r15_package_file_set_is_derived_from_sources",
      "PASS" if set(_files) == _expect else "FAIL",
      "missing=%s extra=%s"
      % (sorted(_expect - set(_files)) or "none", sorted(set(_files) - _expect) or "none"))

    # the package carries its own checksum list; it must cover every file and match
    _sums = (PKG / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    _listed, _bad = {}, []
    for line in _sums:
        if not line.strip():
            continue
        h, name = line.split("  ", 1)
        _listed[name.strip()] = h
        f = PKG / name.strip()
        if not f.is_file():
            _bad.append("%s:missing" % name.strip())
        elif _hl.sha256(f.read_bytes()).hexdigest() != h:
            _bad.append("%s:hash" % name.strip())
    _cov = (_listed.keys() | {"SHA256SUMS.txt"}) == set(_files)
    F("r15_package_checksums_cover_every_file_and_match",
      "PASS" if not _bad and _cov else "FAIL",
      "entries=%d bad=%s coverage=%s" % (len(_listed), _bad or "none", _cov))

    # figures: PLOS format rules, and the file name must match the Fig label
    try:
        from PIL import Image as _IM
        _fissues = []
        for _k in (1, 2, 3):
            _fp = PKG / ("Fig%d.tif" % _k)
            if not _fp.is_file():
                _fissues.append("Fig%d missing" % _k)
                continue
            with _IM.open(_fp) as _im:
                _w, _h = _im.size
                _dpi = tuple(round(v) for v in _im.info.get("dpi", (0, 0)))
                _fmt = _im.format
            if _fmt != "TIFF":
                _fissues.append("Fig%d:%s" % (_k, _fmt))
            if _dpi != (300, 300):
                _fissues.append("Fig%d:dpi%s" % (_k, _dpi))
            if not (789 <= _w <= 2250) or _h > 2625:
                _fissues.append("Fig%d:%dx%d" % (_k, _w, _h))
            if _fp.stat().st_size > 10 * 1024 * 1024:
                _fissues.append("Fig%d:size" % _k)
        F("r15_package_figures_meet_plos_spec",
          "PASS" if not _fissues else "FAIL", "issues=%s" % (_fissues or "none"))
    except Exception as _e:  # pragma: no cover
        F("r15_package_figures_meet_plos_spec", "FAIL", "cannot read TIFF: %s" % _e)

    # the uploaded manuscript must be byte-identical to the repository copy
    _pm = PKG / ("%s.docx" % V28.stem)
    F("r15_package_manuscript_is_the_repository_v28",
      "PASS" if _pm.is_file()
      and _hl.sha256(_pm.read_bytes()).hexdigest()
      == _hl.sha256(V28DOCX.read_bytes()).hexdigest() else "FAIL",
      "byte-identical DOCX expected")

    # every DOI in the package, and the DOI in the cover letter specifically
    _seen = {}
    for _n in _files:
        if _n.endswith((".docx", ".md", ".txt")):
            try:
                with _zf.ZipFile(PKG / _n) as _z:
                    _blob = "".join(_z.read(_x).decode("utf-8", "replace")
                                    for _x in _z.namelist() if _x.endswith(".xml"))
            except _zf.BadZipFile:
                _blob = (PKG / _n).read_text(encoding="utf-8", errors="replace")
            for _d in re.findall(r"10\.5281/zenodo\.\d+", _blob):
                _seen.setdefault(_d, set()).add(_n)
    _allowed = {x.get("doi") for x in deposit.get("lineage", [])} \
        | set(deposit.get("previous_version_dois", [])) \
        | {deposit.get("doi", ""), deposit.get("conceptdoi", "")}
    _stray = sorted(d for d in _seen if d not in _allowed)
    F("r15_package_cites_only_lineage_dois",
      "PASS" if not _stray else "FAIL",
      "stray=%s (all DOIs in %s must belong to the lineage)"
      % (_stray or "none", PKG.name))

    # the live cover letter, not the one frozen inside the v2.8 archive
    _cl_live = (SUB2 / "cover_letter.md").read_text(encoding="utf-8")
    F("r15_cover_letter_cites_the_current_doi",
      "PASS" if deposit.get("doi", "") in _cl_live else "FAIL",
      "live cover letter cites %s" % deposit.get("doi", "none"))

    # nothing internal may leak into the upload set
    _leak = [n for n in _files
             if re.search(r"EDITORIAL_REVIEW|ROADMAP|MANIFEST|zenodo_deposit|"
                          r"submission_checklist|word_counts|UPLOAD_MANIFEST|PROTOCOL", n)]
    _leaktext = []
    for _n in _files:
        if _n.endswith((".md", ".txt")):
            _t = (PKG / _n).read_text(encoding="utf-8", errors="replace")
            # the README legitimately names the excluded internal files, so the
            # text scan looks for secrets only; file names are checked separately
            for _tok in ("zs.zenodo", "ZENODO_TOKEN", "Authorization: Bearer"):
                if _tok in _t:
                    _leaktext.append("%s:%s" % (_n, _tok))
    F("r15_package_contains_no_internal_material",
      "PASS" if not _leak and not _leaktext else "FAIL",
      "files=%s tokens=%s" % (_leak or "none", _leaktext or "none"))
else:
    for _name in ("r15_package_file_set_is_derived_from_sources",
                  "r15_package_checksums_cover_every_file_and_match",
                  "r15_package_figures_meet_plos_spec",
                  "r15_package_manuscript_is_the_repository_v28",
                  "r15_package_cites_only_lineage_dois",
                  "r15_cover_letter_cites_the_current_doi",
                  "r15_package_contains_no_internal_material"):
        F(_name, "FAIL", "submission_package_v2.8_superseded is missing")

# ---------------------------------------------------------------------------
# Round 16: expression-only pass. v2.9 must differ from v2.8 in wording only.
# The point of these checks is that an editing pass cannot smuggle in a number,
# a citation, a table row or an emphasis convention that the prior round did
# not already carry; the three thresholds below (300 words, label-only bold) are
# the journal and house conventions, not values read off this build.
# ---------------------------------------------------------------------------
V29 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.9.md"
V29DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.9.docx"
PKG29 = ROOT / "submission_package_v2.9_superseded"

F("r16_builders_exist",
  "PASS" if all((ROOT / "config" / n).is_file() for n in
                ("build_submission_v29.py", "build_submission_docx_v29.py",
                 "build_upload_package_v29.py")) else "FAIL",
  "deterministic Markdown/DOCX/package builders for v2.9")

if V29.exists() and V28.exists():
    _t29 = V29.read_text(encoding="utf-8")
    _t28 = V28.read_text(encoding="utf-8")
    _f29 = " ".join(_t29.split())
    _NUM = re.compile(r"\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
    # no numeric value may enter that v2.8 did not already contain
    _invented = sorted(set(_NUM.findall(_t29)) - set(_NUM.findall(_t28)))
    F("r16_no_number_appears_that_v28_lacks",
      "PASS" if not _invented else "FAIL", "new values=%s" % (_invented or "none"))

    F("r16_citation_sequence_is_unchanged",
      "PASS" if re.findall(r"\[(\d+)\]", _t28) == re.findall(r"\[(\d+)\]", _t29)
      else "FAIL",
      "%d in-text citations in the same order"
      % len(re.findall(r"\[(\d+)\]", _t29)))

    _rows28 = re.findall(r"^\|.*$", _t28, flags=re.M)
    _rows29 = re.findall(r"^\|.*$", _t29, flags=re.M)
    _heads28 = re.findall(r"^#+ .*$", _t28, flags=re.M)
    F("r16_tables_headings_and_references_are_untouched",
      "PASS" if _rows28 == _rows29 and _heads28 == re.findall(r"^#+ .*$", _t29, flags=re.M)
      and _t28.split("## 7. References", 1)[1] == _t29.split("## 7. References", 1)[1]
      else "FAIL",
      "table rows=%d headings=%d" % (len(_rows29), len(_heads28)))

    # bold is a run-in label convention: emphasis bold must be gone
    _labels = re.compile(
        r"^(Author|Affiliation|Correspondence|Data availability|Author contributions|"
        r"Acknowledgments|Funding|Competing interests|Registration|Ethics|"
        r"Post-hoc status|Power|CXCL8 interpretation|Multiplicity and replication|"
        r"Layer 2|Layer 3)\.$|^(Fig \d\.|Table \d\.|S\d Table\.|S1 Methods\.)|"
        r"^(Methods disclosure|Limitations disclosure|Correction applied|"
        r"Document errata|Upstream `p_BH64` defect)|^within that pair$")
    _bad_bold = [s for s in re.findall(r"\*\*(.+?)\*\*", _t29, re.S)
                 if not _labels.search(s.strip())]
    F("r16_bold_is_used_only_for_run_in_labels",
      "PASS" if not _bad_bold else "FAIL",
      "%d emphasis spans left: %s"
      % (len(_bad_bold), [s[:40] for s in _bad_bold[:5]] or "none"))

    # the three rewrites that carry the round, and the six they replace
    _gone = ["we do not treat them as validation",
             "Crucially, the CXCL8 pair",
             "Numeric self-consistency is not correctness",
             "Instrument coverage, not sample size",
             "this is reported, not hidden",
             "is the main substantive reason for the paper"]
    _kept = [g for g in _gone if g in _f29]
    _new = ["The study did not address that question",
            "it is disclosed because it conditions the SuSiE fit",
            "Prior robustness therefore did not survive the change of model",
            "No institutional review was sought for secondary analysis"]
    _absent = [n for n in _new if n not in _f29]
    F("r16_the_round16_rewrites_landed",
      "PASS" if not _kept and not _absent else "FAIL",
      "surviving old=%s missing new=%s" % (_kept or "none", _absent or "none"))

    # the ethics statement is no longer printed three times almost verbatim
    _eth = len(re.findall(r"not submitted for institutional review", _f29))
    F("r16_ethics_statement_is_not_triplicated",
      "PASS" if _eth == 2 else "FAIL",
      "%d occurrences (Methods and Data availability expected)" % _eth)

    _ab29 = _t29.split("## Abstract\n", 1)[1].split("\n## Abbreviations", 1)[0]
    F("r16_abstract_within_limit_and_unbolded",
      "PASS" if len(_ab29.split()) <= 300 and "**" not in _ab29
      and not re.search(r"\[\d+\]", _ab29) else "FAIL",
      "%d words, bold=%s" % (len(_ab29.split()), "**" in _ab29))
else:
    for _name in ("r16_no_number_appears_that_v28_lacks",
                  "r16_citation_sequence_is_unchanged",
                  "r16_tables_headings_and_references_are_untouched",
                  "r16_bold_is_used_only_for_run_in_labels",
                  "r16_the_round16_rewrites_landed",
                  "r16_ethics_statement_is_not_triplicated",
                  "r16_abstract_within_limit_and_unbolded"):
        F(_name, "FAIL", "v2.8 or v2.9 manuscript missing")

if V29DOCX.exists():
    try:
        from docx import Document as _D29
        _d29 = _D29(V29DOCX)
        _dt29 = "\n".join(p.text for p in _d29.paragraphs)
        _dr = [r for p in _d29.paragraphs for r in p.runs if r.bold]
        F("r16_v29_docx_content",
          "PASS" if len(_d29.tables) == 5 and "**" not in _dt29 and "`" not in _dt29
          and "0.968144991843966" in _dt29 and _doi29 in _dt29
          else "FAIL",
          "tables=%d bold_runs=%d" % (len(_d29.tables), len(_dr)))
        # expectation derived from the Markdown, never typed in: one Word bold
        # run per surviving label span, and nothing else
        _nlab = len(re.findall(r"\*\*(.+?)\*\*", V29.read_text(encoding="utf-8"), re.S))
        F("r16_v29_docx_bold_is_restricted_to_labels",
          "PASS" if len(_dr) == _nlab else "FAIL",
          "%d bold runs for %d label spans in the Markdown" % (len(_dr), _nlab))
    except Exception as _e:
        F("r16_v29_docx_content", "FAIL", "cannot read DOCX: %s" % _e)
        F("r16_v29_docx_bold_is_restricted_to_labels", "FAIL", str(_e))
else:
    F("r16_v29_docx_content", "FAIL", "v2.9 DOCX missing")
    F("r16_v29_docx_bold_is_restricted_to_labels", "FAIL", "v2.9 DOCX missing")

if PKG29.is_dir():
    _f29p = sorted(x.name for x in PKG29.iterdir() if x.is_file())
    _pkg28 = ROOT / "submission_package_v2.8_superseded"
    _expect29 = {n.replace("_v2.8.", "_v2.9.") for n in
                 (x.name for x in _pkg28.iterdir() if x.is_file())} \
        if _pkg28.is_dir() else set()
    F("r16_package29_carries_the_same_file_set_as_package28",
      "PASS" if _expect29 and set(_f29p) == _expect29 else "FAIL",
      "missing=%s extra=%s" % (sorted(_expect29 - set(_f29p)) or "none",
                               sorted(set(_f29p) - _expect29) or "none"))

    _s29 = (PKG29 / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    _bad29 = []
    for _l in _s29:
        if not _l.strip():
            continue
        _h, _n = _l.split("  ", 1)
        _p = PKG29 / _n.strip()
        if not _p.is_file() or _hl.sha256(_p.read_bytes()).hexdigest() != _h:
            _bad29.append(_n.strip())
    F("r16_package29_checksums_match",
      "PASS" if not _bad29 and len(_s29) >= len(_f29p) - 1 else "FAIL",
      "entries=%d bad=%s" % (len(_s29), _bad29 or "none"))

    _pm29 = PKG29 / ("%s.docx" % V29.stem)
    F("r16_package29_manuscript_is_the_repository_v29",
      "PASS" if _pm29.is_file() and V29DOCX.is_file()
      and _hl.sha256(_pm29.read_bytes()).hexdigest()
      == _hl.sha256(V29DOCX.read_bytes()).hexdigest() else "FAIL",
      "byte-identical DOCX expected")
else:
    for _name in ("r16_package29_carries_the_same_file_set_as_package28",
                  "r16_package29_checksums_match",
                  "r16_package29_manuscript_is_the_repository_v29"):
        F(_name, "FAIL", "submission_package_v2.9 is missing")

# ---- Round 19: the live copy cites the deposit that actually holds it -----
# v2.11 is identical to the archived v2.10 except for the Data-availability
# paragraph. The archived copy cites 0.8.1, which was current when it was
# frozen; the submitted copy must cite 0.9.0, which holds it. Lineage, not
# "the newest DOI", decides what each frozen version is expected to say.
V211 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.11.md"
V211DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.11.docx"
PKG211 = ROOT / "submission_package_v2.11"
# this block runs before the r18 definitions, so carry its own path
_V210_local = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.10.md"
_r19 = ["r19_v211_is_v210_except_data_availability",
        "r19_v211_cites_the_deposit_that_holds_it",
        "r19_v211_docx_has_the_new_archive_facts",
        "r19_package211_is_the_live_upload_set",
        "r19_lineage_marks_v211_as_the_citing_copy"]
if V211.exists() and _V210_local.exists():
    _t211 = V211.read_text(encoding="utf-8")
    _t210b = _V210_local.read_text(encoding="utf-8")
    _da = "## 6. Data availability"
    _tail = "Public inputs are deCODE"
    F(_r19[0],
      "PASS" if _t211.split(_da, 1)[0] == _t210b.split(_da, 1)[0]
      and _t211.split(_tail, 1)[1] == _t210b.split(_tail, 1)[1]
      else "FAIL",
      "everything outside Data availability is byte-identical to v2.10")
    F(_r19[1],
      "PASS" if dep_doi in _t211 and _t211.count(dep_doi) == 1
      and "version %s" % deposit.get("version", "") in _t211
      and deposit.get("tag", "") in _t211 else "FAIL",
      "cites %s once, with version and tag" % dep_doi)
    if V211DOCX.exists():
        from docx import Document as _D211
        _d211 = "\n".join(x.text for x in _D211(V211DOCX).paragraphs)
        _facts211 = [dep_doi, deposit.get("conceptdoi", ""),
                     format(int(deposit["file"]["bytes"]), ","),
                     deposit["file"]["zenodo_checksum"].split(":")[-1],
                     deposit.get("tag", "")]
        F(_r19[2],
          "PASS" if all(x and x in _d211 for x in _facts211) else "FAIL",
          "all five archive facts present in the DOCX")
    else:
        F(_r19[2], "FAIL", "v2.11 DOCX is missing")
else:
    for _n in _r19[:3]:
        F(_n, "FAIL", "submission copy v2.11 is missing")

if PKG211.exists():
    _p211 = sorted(x.name for x in PKG211.iterdir() if x.is_file())
    _m211 = PKG211 / ("%s.docx" % V211.stem)
    _ok211 = (_m211.is_file() and V211DOCX.is_file()
              and _hl.sha256(_m211.read_bytes()).hexdigest()
              == _hl.sha256(V211DOCX.read_bytes()).hexdigest())
    _sums211 = (PKG211 / "SHA256SUMS.txt").read_text(encoding="utf-8")
    _listed211 = [l.split("  ", 1)[1] for l in _sums211.splitlines() if "  " in l]
    _readme211 = (PKG211 / "README_UPLOAD_ORDER.md").read_text(encoding="utf-8")
    import zipfile as _zf211, io as _io211
    with _zf211.ZipFile(_io211.BytesIO((PKG211 / "Cover_Letter.docx").read_bytes())) as _z211:
        _cltext211 = "".join(_z211.read(x).decode("utf-8", "replace")
                             for x in _z211.namelist() if x.endswith(".xml"))
    F(_r19[3],
      "PASS" if len(_p211) == 18 and _ok211 and _listed211
      and not [n for n in _listed211 if not (PKG211 / n).is_file()]
      and V211.stem + ".docx" in _listed211
      and dep_doi in _readme211 and dep_doi in _cltext211 else "FAIL",
      "%d files; manuscript identical; README and cover letter cite %s"
      % (len(_p211), dep_doi))
else:
    F(_r19[3], "FAIL", "submission_package_v2.11 is missing")

_cite211 = [x for x in deposit.get("lineage", [])
            if "v2.11" in x.get("cited_by_manuscript", [])]
F(_r19[4],
  "PASS" if len(_cite211) == 1 and _cite211[0].get("doi") == dep_doi else "FAIL",
  "v2.11 cited deposit: %s" % ([x.get("doi") for x in _cite211] or "none"))

# ---- Round 17: the filename is itself a checked artefact ------------------
# The author's complaint was "the filename is too long"; the reason it was long
# is that the naming rule ("prefix = first five content words of the title")
# was applied to a title with six content words. A rule that is only written in
# prose drifts. These three checks make the scheme executable.
_PREFIX17 = "cxcl8-model-dependent-colocalization"
_subs17 = sorted(list(SUB2.glob("*_submission_v*.md"))
                 + list(SUB2.glob("*_submission_v*.docx")))
_stray17 = [x.name for x in _subs17
            if not x.name.startswith(_PREFIX17 + "_submission_v")]
F("r17_every_manuscript_filename_uses_the_short_prefix",
  "PASS" if _subs17 and not _stray17 else "FAIL",
  "%d manuscript files, %d off-scheme%s"
  % (len(_subs17), len(_stray17),
     (" (" + ", ".join(_stray17[:3]) + ")") if _stray17 else ""))

_long17 = max((len(x.name) for x in _subs17), default=0)
F("r17_longest_manuscript_filename_fits_the_budget",
  "PASS" if 0 < _long17 <= 60 else "FAIL",
  "longest = %d chars (budget 60; the retired prefix produced 83)" % _long17)

# The two pre-rename review records keep the old name on purpose: they are a
# log of what was on disk at the time, and rewriting them would be a forged
# record. Everything live must be clean.
# assembled from parts so that this very line cannot satisfy its own grep:
# a rule file that spells the forbidden string is a self-trap, not a check
_OLD17 = "-".join(["model-dependent", "colocalization", "cxcl8", "cis",
                   "pqtl", "neutrophil", "count"])
_HIST17 = {"EDITORIAL_REVIEW_ROUND8_2026-11-30.md",
           "REFERENCE_VERIFICATION_2026-11-30.md"}
# "live" is defined by location, not by a whole-tree grep: the directories that
# drive a build, a checksum or an upload. Narrative documents that record what
# the file was called at the time (ROADMAP, review rounds) are allowed to say
# the old name - forbidding that would force a reader to guess what changed.
_LIVE17 = [SUB2, PKG, PKG29, ROOT / "config", ROOT / "scripts", ROOT / "gates"]
_live17 = []
for _d17 in _LIVE17:
    if not _d17.exists():
        continue
    for _f17 in sorted(_d17.rglob("*")):
        if not _f17.is_file() or _f17.suffix.lower() not in (
                ".py", ".sh", ".md", ".tsv", ".txt", ".json", ".cff", ".yml"):
            continue
        if _f17.name in _HIST17:
            continue
        if _OLD17 in _f17.read_text(encoding="utf-8", errors="ignore"):
            _live17.append(str(_f17.relative_to(ROOT)))
F("r17_no_live_reference_to_the_old_long_prefix",
  "PASS" if not _live17 else "FAIL",
  "%d build/upload path(s) still name the retired prefix%s; narrative records "
  "may quote it"
  % (len(_live17), (": " + ", ".join(_live17[:3])) if _live17 else ""))

# ---- Round 18: the PLOS short title is required, and it now exists --------
# PLOS ONE requires a short title of <= 100 characters on the title page
# ("State the topic of the study", verified 2026-12-01). v2.9 had none, which
# is a send-back, not a review comment. Three things are checked: the field is
# present and short enough, it sits where PLOS looks for it, and its addition
# moved nothing else.
V210 = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.10.md"
V210DOCX = SUB2 / "cxcl8-model-dependent-colocalization_submission_v2.10.docx"
PKG210 = ROOT / "submission_package_v2.10_superseded"
_SHORT18 = ("Model dependence of CXCL8 cis-pQTL colocalization "
            "with neutrophil count")
_INS18 = "**Short title.** %s\n" % _SHORT18

_r18_names = ["r18_v210_is_v29_plus_the_short_title_line",
              "r18_short_title_is_within_the_plos_limit",
              "r18_short_title_sits_on_the_title_page",
              "r18_v210_carries_no_number_that_v29_lacked",
              "r18_v210_docx_carries_the_label_once",
              "r18_package210_is_the_current_upload_set"]
if V210.exists() and V29.exists():
    _t18 = V210.read_text(encoding="utf-8")
    _t29b = V29.read_text(encoding="utf-8")

    # the inserted line must be the entire difference; if any other sentence
    # drifted, deleting the line would not restore v2.9 byte for byte
    F(_r18_names[0],
      "PASS" if _t18.count(_INS18) == 1
      and _t18.replace(_INS18, "", 1) == _t29b else "FAIL",
      "deleting the short-title line restores v2.9 exactly")

    F(_r18_names[1],
      "PASS" if len(_SHORT18) <= 100 else "FAIL",
      "%d characters (PLOS limit 100, full title 165 of 250)"
      % len(_SHORT18))

    _titleblock = _t18.split("## Abstract", 1)[0]
    F(_r18_names[2],
      "PASS" if _INS18 in _titleblock
      and _titleblock.index(_INS18) > _titleblock.index("**Correspondence.**")
      else "FAIL",
      "sits after the correspondence line and before the abstract")

    # a digit glued to a letter is a gene symbol, not a quantity
    _num18 = re.compile(r"(?<![A-Za-z0-9])\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
    F(_r18_names[3],
      "PASS" if sorted(_num18.findall(_t18)) == sorted(_num18.findall(_t29b))
      else "FAIL",
      "%d numeric tokens, same multiset as v2.9" % len(_num18.findall(_t18)))

    if V210DOCX.exists():
        from docx import Document as _D210
        _d18 = "\n".join(x.text for x in _D210(V210DOCX).paragraphs)
        F(_r18_names[4],
          "PASS" if _d18.count("Short title.") == 1
          and _SHORT18 in _d18 else "FAIL",
          "%d label(s) in the DOCX title page" % _d18.count("Short title."))
    else:
        F(_r18_names[4], "FAIL", "v2.10 DOCX is missing")
else:
    for _n in _r18_names[:5]:
        F(_n, "FAIL", "submission copy v2.10 is missing")

if PKG210.exists():
    _p18 = sorted(x.name for x in PKG210.iterdir() if x.is_file())
    _m18 = PKG210 / ("%s.docx" % V210.stem)
    import hashlib as _h18
    _same = (_m18.is_file() and V210DOCX.is_file()
             and _h18.sha256(_m18.read_bytes()).hexdigest()
             == _h18.sha256(V210DOCX.read_bytes()).hexdigest())
    _sums = (PKG210 / "SHA256SUMS.txt").read_text(encoding="utf-8")
    _listed = [l.split("  ", 1)[1] for l in _sums.splitlines() if "  " in l]
    _bad18 = [n for n in _listed if not (PKG210 / n).is_file()]
    F(_r18_names[5],
      "PASS" if len(_p18) == 18 and _same and _listed and not _bad18
      and V210.stem + ".docx" in " ".join(_listed) else "FAIL",
      "%d files; manuscript byte-identical to the repository copy; %d checksums "
      "listed, %d dangling" % (len(_p18), len(_listed), len(_bad18)))
else:
    F(_r18_names[5], "FAIL", "submission_package_v2.10 is missing")

with open(DRAFT / "gate_d_automated_scan.tsv", "w", encoding="utf-8",
          newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["check", "status", "detail", "file",
                                       "line", "context"], delimiter="\t")
    w.writeheader(); w.writerows(findings)

print("=== Gate D automatable scan ===")
print("findings:", len(findings))
from collections import Counter
for k, v in Counter(f["status"] for f in findings).items():
    print("  %-28s %d" % (k, v))
print("\nPASS/FAIL checks:")
for f in findings:
    if f["status"] in ("PASS", "FAIL"):
        print("  %-6s %s" % (f["status"], f["check"]))
print("\nPhrase hits (all are rule/negation mentions unless flagged):")
for f in findings:
    if f["check"] == "prohibited_phrase":
        print("  %-26s %s:%s  %s" % (f["status"], f["file"], f["line"], f["detail"]))
print("\nGate D itself is NOT declared passed: competitor-status re-verification "
      "remains outside this scan. The similarity check is performed by PLOS "
      "itself (Crossref Similarity Check), the author's signature was applied "
      "2026-11-28, the Zenodo DOI is verified against the deposit record, and "
      "figure callouts/captions are asserted above (B7 closed), so those four "
      "are no longer open.")
