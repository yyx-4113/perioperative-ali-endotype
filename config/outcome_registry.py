#!/usr/bin/env python3
# config/outcome_registry.py
# ---------------------------------------------------------------------------
# Single source of truth for the ARDS outcome GWAS consumed by the W0 chain.
#
# Why this exists (2026-11-06 code audit finding):
#   config/decode_harmonise.py and config/decode_coloc_region.py hardcoded
#   data/outcome/GCST90700332.h.tsv.gz, while
#   layer1/decode_ards_reanalysis_readiness.tsv claimed that "all scripts read
#   the outcome path from config/central_config.yaml". That claim was FALSE.
#   This module makes it TRUE: every consumer resolves the outcome through
#   get_outcome(), so a larger GWAS can be swapped in by editing ONE config
#   block -- no script edits, exactly as the re-analysis SOP promises.
#
# Resolution order:
#   1. config/new_ards_outcome.yaml with status: READY  -> use that GWAS.
#      A READY trigger with a missing path / missing ncase is a HARD ERROR,
#      never a silent fallback to the old 716-case GWAS.
#   2. otherwise -> data_ids/active_ards_outcome in config/central_config.yaml.
#
# No PyYAML dependency (not installed in this sandbox): we parse only the flat
# `key: value` subset of YAML used by these two blocks, with indentation-aware
# block scoping. Everything is validated before returning.
#
# USAGE (library):
#   from outcome_registry import get_outcome
#   OUTCOME = get_outcome(ROOT)["path"]
# USAGE (verify):
#   python3 config/outcome_registry.py --root <ROOT>
# ---------------------------------------------------------------------------
import argparse
import json
import os
import sys


def _clean(v):
    v = v.strip()
    if not v:
        return ""
    if len(v) >= 2 and v[0] in "\"'" and v[-1] == v[0]:
        return v[1:-1]
    return v.split("#", 1)[0].strip()


def _split(line):
    if ":" not in line:
        return None
    k, v = line.split(":", 1)
    return k.strip(), _clean(v)


def _read_lines(path):
    if not os.path.exists(path):
        raise FileNotFoundError("outcome_registry: required config missing: " + path)
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def _flat(path):
    """Top-level, zero-indent `key: value` pairs only."""
    out = {}
    for raw in _read_lines(path):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        if raw[:1].isspace():
            continue
        kv = _split(s)
        if kv:
            out[kv[0]] = kv[1]
    return out


def _block(path, name):
    """Keys nested under the first top-level-or-deeper key called `name`."""
    out, in_block, base = {}, False, None
    for raw in _read_lines(path):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        kv = _split(s)
        if not kv:
            continue
        k, v = kv
        if not in_block:
            if k == name:
                in_block, base = True, indent
            continue
        if indent <= base:
            break
        out[k] = v
    if not in_block:
        raise KeyError("outcome_registry: block '%s' not found in %s" % (name, path))
    return out


def _as_int(d, key):
    v = d.get(key, "")
    try:
        return int(float(v))
    except (TypeError, ValueError):
        raise ValueError("outcome_registry: %s must be numeric, got %r" % (key, v))


def get_outcome(root=None, strict=True):
    """Return dict(path, ncase, ncontrol, build, id, source, trigger_status)."""
    if root is None:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    root = os.path.abspath(root)
    trig_path = os.path.join(root, "config", "new_ards_outcome.yaml")
    cc_path = os.path.join(root, "config", "central_config.yaml")

    trig = _flat(trig_path)
    status = trig.get("status", "PENDING").upper()
    if status == "READY":
        o = dict(
            path=trig.get("path", ""),
            ncase=_as_int(trig, "ncase"),
            ncontrol=_as_int(trig, "ncontrol"),
            build=trig.get("build", ""),
            id=trig.get("gwas_id", ""),
            citation=trig.get("citation", ""),
            source="config/new_ards_outcome.yaml (status=READY)",
        )
    else:
        b = _block(cc_path, "active_ards_outcome")
        o = dict(
            path=b.get("path", ""),
            ncase=_as_int(b, "ncase"),
            ncontrol=_as_int(b, "ncontrol"),
            build=b.get("build", ""),
            id=b.get("id", ""),
            citation=b.get("citation", ""),
            source="config/central_config.yaml:data_ids/active_ards_outcome "
                   "(trigger status=%s)" % status,
        )
        # Cross-check the two registry entries so they cannot silently drift.
        prim = _block(cc_path, "ards_gwas_primary")
        for mine, theirs in (("ncase", "discovery_cases"),
                             ("ncontrol", "discovery_controls"),
                             ("id", "id")):
            if str(o[mine]) != _clean(prim.get(theirs, "")):
                raise ValueError(
                    "outcome_registry: active_ards_outcome.%s=%r disagrees with "
                    "ards_gwas_primary.%s=%r -- fix central_config.yaml"
                    % (mine, o[mine], theirs, prim.get(theirs, "")))

    o["trigger_status"] = status
    if not o["path"]:
        raise ValueError("outcome_registry: empty outcome path; refusing to guess.")
    if not os.path.isabs(o["path"]):
        o["path"] = os.path.normpath(os.path.join(root, o["path"]))
    if o["ncase"] <= 0 or o["ncontrol"] <= 0:
        raise ValueError("outcome_registry: ncase/ncontrol must both be positive.")
    if strict and not os.path.exists(o["path"]):
        raise FileNotFoundError(
            "outcome_registry: configured outcome file does not exist: " + o["path"])
    return o


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    ap.add_argument("--no-strict", action="store_true")
    a = ap.parse_args()
    try:
        print(json.dumps(get_outcome(a.root, strict=not a.no_strict),
                         indent=2, ensure_ascii=False))
    except Exception as e:
        sys.stderr.write("outcome_registry FAILED: %s\n" % e)
        sys.exit(2)
