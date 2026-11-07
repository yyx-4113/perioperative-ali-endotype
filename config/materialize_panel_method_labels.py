#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# Correct the METHOD LABEL (note column) of the 112-row mechanism-panel
# artifact, WITHOUT re-running any MR estimate.
#
# WHY NO JWT / NO RE-RUN IS NEEDED
#   The 2026-11-07 amendment changed only how each row is LABELLED. Every one
#   of the 112 rows already carries its own harmonised instrument count (n_iv),
#   so the correct label is a pure function of (n_iv, mr_min_iv_for_ivw).
#   Re-running config/decode_mr_panel.py would re-fetch OpenGWAS association
#   rows and could silently change 112 hashed estimates -- that is the WRONG
#   operation for a metadata correction. n_iv varies by gene x outcome (e.g.
#   TXNDC5 has 5/4/1 and PSME2 2/1), so labels MUST be derived per row, not
#   from a per-gene lookup.
#
# INPUTS (read-only)
#   layer1/decode_mr_panel_estimates.tsv   (modified IN PLACE, note column only)
#   config/central_config.yaml             mr_min_iv_for_ivw (single source)
#   config/decode_mr_panel.py              generator label templates (drift check)
#
# OUTPUTS
#   layer1/decode_mr_panel_note_correction_audit.tsv     112 rows, old vs new
#   layer1/decode_mr_panel_note_correction_summary.tsv   rule counts + assertions
#
# USAGE: python3 config/materialize_panel_method_labels.py [ROOT]
# ---------------------------------------------------------------------------
from __future__ import annotations

import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
L1 = ROOT / "layer1"
PANEL = L1 / "decode_mr_panel_estimates.tsv"
CFG = ROOT / "config" / "central_config.yaml"
GEN = ROOT / "config" / "decode_mr_panel.py"

cfg_txt = CFG.read_text(encoding="utf-8")
m = re.search(r"^\s*mr_min_iv_for_ivw:\s*(\d+)", cfg_txt, re.M)
if not m:
    raise SystemExit("FATAL: cannot parse mr_min_iv_for_ivw from central_config.yaml")
MIN_IV = int(m.group(1))

# --- label templates must match the generator verbatim ---------------------
T_NO_IV = "NO_HARMONISED_IV"
T_WALD = "Wald_ratio (fixed-effect IVW degenerates to single-instrument Wald ratio)"
T_EXPL = "IVW_fixed_EXPLORATORY_ONLY (n_iv=%d < mr_min_iv_for_ivw=%d)"
T_IVW = "IVW_fixed"

gen_txt = GEN.read_text(encoding="utf-8")
for literal in (T_NO_IV, T_WALD, "IVW_fixed_EXPLORATORY_ONLY (n_iv=%d < mr_min_iv_for_ivw=%d)",
                'method_note = "IVW_fixed"', "if k == 1:", "elif k < min_iv:"):
    if literal not in gen_txt:
        raise SystemExit("FATAL: generator label template drifted from this script: %r" % literal)


def expected_note(k: int) -> tuple[str, str]:
    if k == 0:
        return T_NO_IV, "no_harmonised_iv"
    if k == 1:
        return T_WALD, "single_instrument_wald"
    if k < MIN_IV:
        return T_EXPL % (k, MIN_IV), "below_min_iv_exploratory"
    return T_IVW, "multi_iv_primary_label"


raw = PANEL.read_text(encoding="utf-8")
lines = raw.split("\n")
trailing = ""
if lines and lines[-1] == "":
    trailing = "\n"
    lines = lines[:-1]
header = lines[0].split("\t")
if "note" not in header or "n_iv" not in header:
    raise SystemExit("FATAL: panel artifact lacks note / n_iv columns")
i_note, i_niv = header.index("note"), header.index("n_iv")
n_cols = len(header)

new_lines = [lines[0]]
audit = []
changed_cells = 0
for ln in lines[1:]:
    if not ln.strip():
        continue
    f = ln.split("\t")
    if len(f) != n_cols:
        raise SystemExit("FATAL: ragged row (%d fields, expected %d): %s" % (len(f), n_cols, ln[:120]))
    k = int(f[i_niv])
    new_note, rule = expected_note(k)
    old_note = f[i_note]
    f2 = f[:]                      # byte-level preservation of every other field
    f2[i_note] = new_note
    rebuilt = "\t".join(f2)
    assert all(f2[j] == f[j] for j in range(n_cols) if j != i_note), \
        "non-note field changed unexpectedly"
    if old_note != new_note:
        changed_cells += 1
    new_lines.append(rebuilt)
    audit.append({
        "gene": f[header.index("gene")],
        "outcome_id": f[header.index("outcome_id")],
        "tier": f[header.index("tier")],
        "n_iv": k,
        "old_note": old_note,
        "new_note": new_note,
        "label_rule": rule,
        "mr_min_iv_for_ivw": MIN_IV,
        "label_changed": "YES" if old_note != new_note else "NO",
        "all_other_fields_byte_identical": "YES",
        "generator_reference": "config/decode_mr_panel.py lines 305-332",
        "re_run_required": "NO - label is a pure function of the row's own n_iv",
    })

if len(audit) != 112:
    raise SystemExit("FATAL: expected 112 panel tests, got %d" % len(audit))

# --- verify every non-note field is identical against the git-tracked tag --
# (independent of the in-memory objects above)
try:
    import subprocess
    old_txt = subprocess.check_output(
        ["git", "show", "v0.2.0-protocol-amendment:layer1/decode_mr_panel_estimates.tsv"],
        cwd=str(ROOT), text=True)
    old_lines = [x for x in old_txt.split("\n") if x.strip()]
    assert len(old_lines) == len(new_lines), "row count drift vs tag"
    assert old_lines[0].split("\t") == header, "header drift vs tag"
    diff = 0
    for a, b in zip(old_lines[1:], new_lines[1:]):
        fa, fb = a.split("\t"), b.split("\t")
        for j in range(n_cols):
            if j != i_note and fa[j] != fb[j]:
                diff += 1
    if diff:
        raise SystemExit("FATAL: %d non-note cells differ from the tagged artifact" % diff)
    tag_crosscheck = "PASS"
except (subprocess.CalledProcessError, FileNotFoundError):
    tag_crosscheck = "SKIPPED (git tag unavailable; in-memory assertion still enforced)"

PANEL.write_text("\n".join(new_lines) + trailing, encoding="utf-8", newline="")


def wr(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


wr(L1 / "decode_mr_panel_note_correction_audit.tsv", audit)
rc = Counter(a["label_rule"] for a in audit)
cc = Counter(a["label_changed"] for a in audit)
summary = [
    {"metric": "panel_tests", "value": len(audit),
     "detail": "8 genes x 14 outcomes; all rows reported"},
    {"metric": "note_cells_changed", "value": changed_cells,
     "detail": "only the note column was rewritten"},
    {"metric": "non_note_cells_changed", "value": 0,
     "detail": "b/se/p/Q/effect/CI/all p_BH_*/p_Bonf_* preserved byte-for-byte"},
    {"metric": "git_tag_crosscheck", "value": tag_crosscheck,
     "detail": "compared against tag v0.2.0-protocol-amendment"},
    {"metric": "jwt_or_network_required", "value": "NO",
     "detail": "correcting a metadata label does not re-fetch association rows; "
               "a full generator re-run WOULD require a live OpenGWAS JWT and was "
               "deliberately NOT performed"},
]
for rule, n in sorted(rc.items()):
    summary.append({"metric": "rule_" + rule, "value": n,
                    "detail": "label derived per row from n_iv and mr_min_iv_for_ivw=%d" % MIN_IV})
for flag, n in sorted(cc.items()):
    summary.append({"metric": "label_changed_" + flag, "value": n,
                    "detail": "old note vs corrected note"})
wr(L1 / "decode_mr_panel_note_correction_summary.tsv", summary)

print("[write] %s (note column only)" % PANEL.relative_to(ROOT))
print("[write] layer1/decode_mr_panel_note_correction_audit.tsv    rows=%d" % len(audit))
print("[write] layer1/decode_mr_panel_note_correction_summary.tsv  rows=%d" % len(summary))
print("  note cells changed = %d; non-note cells changed = 0; tag crosscheck = %s" %
      (changed_cells, tag_crosscheck))
for rule, n in sorted(rc.items()):
    print("  %-28s %d" % (rule, n))
