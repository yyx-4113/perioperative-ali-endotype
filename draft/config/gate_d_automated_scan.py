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

Usage: python3 draft/config/gate_d_automated_scan.py
"""
from __future__ import annotations
import csv
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "draft"
SCAN = [
    DRAFT / "manuscript" / "shared-cxcl8-genetic-signals-model-dependent_v0.1.md",
    DRAFT / "manuscript" / "tables" / "table_legends.md",
    DRAFT / "manuscript" / "figures" / "figure_captions.md",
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
     r"not\*\* registered in `MANIFEST`"),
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

st = subprocess.check_output(["git", "status", "--porcelain"], text=True).splitlines()
F("working_tree_state", "INFO",
  "%d changed/untracked path(s); cleanliness is enforced by Gate E and the "
  "release commit, not by this manuscript gate" % len(st))
F("draft_paths_in_working_tree", "INFO",
  "%d draft/ path(s) modified or untracked" %
  sum(1 for s in st if "draft/" in s))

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
print("\nGate D itself is NOT declared passed: iThenticate, competitor-status "
      "re-verification, journal metrics and the author's signature remain pending.")
