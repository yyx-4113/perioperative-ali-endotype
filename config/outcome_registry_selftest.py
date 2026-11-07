#!/usr/bin/env python3
# config/outcome_registry_selftest.py
# ---------------------------------------------------------------------------
# Verifies the re-analysis switchboard that the 7-step SOP relies on. Four
# properties are checked WITHOUT touching the real project config:
#   1. PENDING trigger -> the ACTIVE 716-case GWAS is resolved and agrees with
#      data_ids/ards_gwas_primary.
#   2. READY trigger -> the NEW GWAS wins (path + ncase/ncontrol overridden).
#   3. READY trigger pointing at a MISSING file -> hard error, NEVER a silent
#      fallback to the old GWAS.
#   4. PENDING trigger with a DRIFTED central_config -> hard error (the two
#      registry entries can never silently disagree).
#
# USAGE: python3 config/outcome_registry_selftest.py --root <ROOT>
# ---------------------------------------------------------------------------
import argparse
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outcome_registry import get_outcome

OK = []


def check(name, cond, detail=""):
    if not cond:
        raise AssertionError("FAIL: %s %s" % (name, detail))
    OK.append(name)
    print("  PASS  %s %s" % (name, detail))


def make_root(tmp, cc_text, trig_text, make_gwas=True):
    os.makedirs(os.path.join(tmp, "config"))
    os.makedirs(os.path.join(tmp, "data", "outcome"))
    open(os.path.join(tmp, "config", "central_config.yaml"), "w",
         encoding="utf-8").write(cc_text)
    open(os.path.join(tmp, "config", "new_ards_outcome.yaml"), "w",
         encoding="utf-8").write(trig_text)
    gwas = os.path.join(tmp, "data", "outcome", "NEW_GWAS.tsv")
    if make_gwas:
        with open(gwas, "w", encoding="utf-8") as f:
            f.write("\t".join(["rsid", "effect_allele", "other_allele",
                               "beta", "standard_error", "p_value",
                               "effect_allele_frequency"]) + "\n")
            f.write("rs123\tA\tG\t0.01\t0.02\t0.5\t0.3\n")
    return gwas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    a = ap.parse_args()
    root = a.root

    print("=== outcome_registry selftest ===")
    o = get_outcome(root)
    check("PENDING_resolves_active_gwas",
          o["id"] == "GCST90700332" and o["ncase"] == 716
          and o["ncontrol"] == 4399 and o["trigger_status"] == "PENDING",
          "%s %d/%d" % (o["id"], o["ncase"], o["ncontrol"]))
    check("PENDING_path_exists", os.path.exists(o["path"]), o["path"])

    cc = open(os.path.join(root, "config", "central_config.yaml"),
              encoding="utf-8").read()
    trig_pending = ("status: PENDING\npath:\nncase:\nncontrol:\n"
                    "build: GRCh38\ngwas_id:\n")
    trig_ready = ("status: READY\npath: data/outcome/NEW_GWAS.tsv\n"
                  "ncase: 5000\nncontrol: 30000\nbuild: GRCh38\n"
                  "gwas_id: TEST_NEW_GWAS\ncitation: selftest\n")

    with tempfile.TemporaryDirectory() as t:
        gwas = make_root(t, cc, trig_ready)
        o2 = get_outcome(t)
        check("READY_overrides_active",
              o2["ncase"] == 5000 and o2["ncontrol"] == 30000
              and o2["id"] == "TEST_NEW_GWAS"
              and os.path.normpath(o2["path"]) == os.path.normpath(gwas),
              "%s %d/%d" % (o2["id"], o2["ncase"], o2["ncontrol"]))

    with tempfile.TemporaryDirectory() as t:
        gwas = make_root(t, cc, trig_ready)
        os.remove(gwas)
        try:
            get_outcome(t)
            raise AssertionError("FAIL: READY+missing file silently succeeded")
        except FileNotFoundError:
            OK.append("READY_missing_is_hard_error")
            print("  PASS  READY_missing_is_hard_error (no silent fallback)")

    with tempfile.TemporaryDirectory() as t:
        broken = cc.replace("    ncase: 716", "    ncase: 999", 1)
        make_root(t, broken, trig_pending, make_gwas=False)
        try:
            get_outcome(t)
            raise AssertionError("FAIL: drifted central_config silently succeeded")
        except ValueError:
            OK.append("PENDING_config_drift_is_hard_error")
            print("  PASS  PENDING_config_drift_is_hard_error")

    print("=== %d/5 checks PASS ===" % len(OK))
    if len(OK) != 5:
        raise AssertionError("selftest count mismatch: %d" % len(OK))


if __name__ == "__main__":
    main()
