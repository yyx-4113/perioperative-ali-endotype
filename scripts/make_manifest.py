#!/usr/bin/env python3
"""Generate MANIFEST in the same format and order as scripts/make_manifest.sh.

Why this exists: on the author's Windows workstation each `sha256sum` call spawns
a process, so the shell version takes ~14 minutes over ~310 files. This version
parses the CORE list out of the shell script (single source of truth, no second
list to drift), hashes in-process, and issues one `git check-ignore` call for the
optional globs. Output is byte-identical to the shell script's.

Run: python3 scripts/make_manifest.py [--check]
  --check  verify the existing MANIFEST without rewriting it
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SH = ROOT / "scripts/make_manifest.sh"


def core_list() -> list[str]:
    text = SH.read_text(encoding="utf-8")
    m = re.search(r"^CORE=\(\n(.*?)^\)\n", text, re.S | re.M)
    if not m:
        sys.exit("ABORT: cannot locate the CORE array in make_manifest.sh")
    out = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line)
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_ignored(cands: list[str]) -> set[str]:
    if not cands:
        return set()
    # bytes, not text: on Windows a text-mode pipe rewrites \n to \r\n and the
    # trailing \r then makes every path fail to match a .gitignore rule
    try:
        res = subprocess.run(["git", "check-ignore", "--stdin"],
                             input=("\n".join(cands) + "\n").encode(),
                             cwd=str(ROOT), capture_output=True, timeout=120)
    except Exception:
        return set()
    return {x.strip() for x in res.stdout.decode("utf-8", "replace").splitlines()
            if x.strip()}


def main() -> int:
    entries = []
    missing = []
    for rel in core_list():
        p = ROOT / rel
        if not p.is_file():
            missing.append(rel)
            continue
        entries.append((sha256(p), rel))
    if missing:
        sys.exit("ERROR: required file missing: %s" % ", ".join(missing))

    globs = ["layer1/*.tsv", "layer1/*.npz", "layer1/official_susie_*_LD.bin",
             "layer2/*.tsv", "layer3/*.tsv", "config/mimic_itemid_map.tsv"]
    cands = []
    for g in globs:
        for p in sorted(ROOT.glob(g)):
            cands.append(str(p.relative_to(ROOT)).replace("\\", "/"))
    skip = git_ignored(cands)
    for rel in cands:
        if rel in skip:
            continue
        entries.append((sha256(ROOT / rel), rel))

    lines = ["%s  %s" % (h, f) for h, f in entries]
    target = ROOT / "MANIFEST"

    if "--check" in sys.argv:
        current = target.read_text(encoding="utf-8").splitlines()
        if current == lines:
            print("OK: MANIFEST matches (%d rows)" % len(lines))
            return 0
        diff = [x for x in lines if x not in current]
        print("FAIL: MANIFEST differs; %d rows would change" % len(diff))
        for d in diff[:10]:
            print("  +", d)
        return 1

    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("MANIFEST written: %d rows (star-free, sha256sum -c compatible)" % len(lines))

    try:
        tracked = set(subprocess.run(["git", "ls-files"], cwd=ROOT,
                                     capture_output=True, text=True,
                                     timeout=120).stdout.splitlines())
        bad = [f for _, f in entries if f not in tracked]
        print("MANIFEST git-tracking precheck: %d untracked entr(ies)" % len(bad))
        for b in bad:
            print("  WARNING: %s" % b, file=sys.stderr)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
