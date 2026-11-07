#!/usr/bin/env python3
"""Fetch CRAN *Windows binary* zips for a real coloc / susieR environment.

Context
-------
The W0 project (2026-11-06) reproduced SuSiE / coloc.susie mathematics by hand
because the R packages could not be installed at that time. A re-probe on
2026-11-07 showed CRAN mirrors ARE reachable from Python and that Rtools44 is
present, but installing from source is unnecessary: CRAN ships pre-compiled
Windows binaries for R 4.4 (ucrt), so no compiler / Rtools is required.

This script resolves exact versions from the CRAN Windows 4.4 PACKAGES index,
downloads the binary zips, and records SHA256 checksums so the environment is
reproducible and auditable. It does NOT install anything; see
config/install_coloc_susie.R.

IMPORTANT (Windows path trap)
-----------------------------
`C:/Users/Administrator/pa` is a JUNCTION to the Chinese-named project
directory. R's `.libPaths()` calls normalizePath(), which resolves the junction
back to `D:/<Chinese>/...` and then breaks package lookup entirely (installed
packages become invisible to requireNamespace). Therefore the R environment
lives in a REAL ASCII directory outside the junction; only the env *record*
(file `layer1/coloc_susie_env.tsv`) is written into the project.

Usage
-----
    python3 config/fetch_coloc_susie_bins.py --root C:/Users/Administrator/pa
    python3 config/fetch_coloc_susie_bins.py --env-dir C:/Users/Administrator/w0_rlib
"""

import argparse
import gzip
import hashlib
import os
import re
import sys
import urllib.request

# R 4.4.x Windows binaries live in bin/windows/contrib/4.4 (ucrt).
CONTRIB = "bin/windows/contrib/4.4"
MIRRORS = [
    "https://mirrors.tuna.tsinghua.edu.cn/CRAN",
    "https://mirrors.ustc.edu.cn/CRAN",
    "https://cran.r-project.org",
]

# Dependency-topological order. reshape / crayon / viridisLite / matrixStats /
# mixsqp's own deps are already installed in the base R-4.4.3 library; the R
# installer checks that and only installs what is missing.
PKGS = ["mixsqp", "reshape", "viridis", "susieR", "coloc"]


def log(msg):
    print("[fetch] " + msg, flush=True)


def fetch_index():
    last = None
    for m in MIRRORS:
        url = "%s/%s/PACKAGES.gz" % (m, CONTRIB)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "w0-env-probe"})
            raw = urllib.request.urlopen(req, timeout=30).read()
            log("index OK  %s  (%d B)" % (m, len(raw)))
            return m, gzip.decompress(raw).decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001 - try next mirror
            last = e
            log("index FAIL %s : %s" % (m, str(e)[:90]))
    raise RuntimeError("all CRAN mirrors failed: %s" % last)


def parse_versions(text):
    out = {}
    for block in text.split("\n\n"):
        pm = re.search(r"^Package:\s*(\S+)", block, re.M)
        vm = re.search(r"^Version:\s*(\S+)", block, re.M)
        if pm and vm:
            out[pm.group(1)] = vm.group(1)
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="C:/Users/Administrator/pa",
                    help="project root (only used for the default env-dir)")
    ap.add_argument("--env-dir", default="C:/Users/Administrator/w0_rlib",
                    help="REAL ASCII directory for the R environment (never a junction)")
    a = ap.parse_args()
    envdir = os.path.abspath(a.env_dir)
    outdir = os.path.join(envdir, "pkgs")
    os.makedirs(outdir, exist_ok=True)

    mirror, text = fetch_index()
    vers = parse_versions(text)
    log("susieR=%s  coloc=%s  (CRAN Windows 4.4)" %
        (vers.get("susieR", "?"), vers.get("coloc", "?")))

    lines = []
    for p in PKGS:
        v = vers.get(p)
        if not v:
            raise RuntimeError("package %s absent from CRAN index" % p)
        fn = "%s_%s.zip" % (p, v)
        dest = os.path.join(outdir, fn)
        url = "%s/%s/%s" % (mirror, CONTRIB, fn)
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            log("cached  %s (%d B)" % (fn, os.path.getsize(dest)))
        else:
            req = urllib.request.Request(url, headers={"User-Agent": "w0-env-probe"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if not data.startswith(b"PK"):
                raise RuntimeError("%s is not a zip (first bytes %r)" % (fn, data[:8]))
            with open(dest, "wb") as f:
                f.write(data)
            log("saved   %s (%d B)" % (fn, len(data)))
        lines.append("%s  %s  %s" % (sha256(dest), fn, url))

    with open(os.path.join(outdir, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    log("%d zips + SHA256SUMS written to %s" % (len(lines), outdir))
    print("\n".join(lines))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print("[fetch] FATAL: %s" % e, file=sys.stderr)
        sys.exit(1)
