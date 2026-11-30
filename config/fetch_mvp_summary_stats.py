#!/usr/bin/env python3
"""Fetch a GWAS Catalog summary-statistics file with parallel HTTP range requests.

EBI's FTP-over-HTTPS endpoint caps a single connection at roughly 230 KB/s on
this link, which puts the 583 MB MVP platelet file at ~41 minutes. The server
does honour Range requests, so the file is fetched as N contiguous chunks in
parallel and assembled in order at the right offsets, then checked against the
md5 published in the file's `-meta.yaml`.

The download is idempotent: if the target already exists at the expected size
and passes the md5, nothing is fetched.

Usage:
  python3 config/fetch_mvp_summary_stats.py \
      --url <https://.../GCST90476296.h.tsv.gz> \
      --out data/outcome/MVP_PLT_GCST90476296.h.tsv.gz \
      --md5 017d9cb9ffd59159e1a7cfe6357bcec3 --chunks 8
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "perioperative-ali-endotype/1.0 (replication fetch)"}


def head_length(url: str) -> int:
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers["Content-Length"])


def md5_file(path: str, chunk: int = 1 << 22) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--md5", required=True)
    ap.add_argument("--chunks", type=int, default=8)
    ap.add_argument("--retries", type=int, default=4)
    a = ap.parse_args()

    total = head_length(a.url)
    print("remote size = %d bytes (%.1f MB)" % (total, total / 1024 / 1024), flush=True)

    if os.path.exists(a.out) and os.path.getsize(a.out) == total:
        print("existing file has the right size, checking md5 ...", flush=True)
        if md5_file(a.out) == a.md5:
            print("OK: already downloaded and verified; nothing to do", flush=True)
            return 0
        print("md5 mismatch, re-downloading", flush=True)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "wb") as fh:
        fh.truncate(total)

    bounds = []
    step = total // a.chunks
    for i in range(a.chunks):
        lo = i * step
        hi = total - 1 if i == a.chunks - 1 else (i + 1) * step - 1
        bounds.append((lo, hi))

    done = [0] * a.chunks
    lock = threading.Lock()
    t0 = time.time()

    def fetch(idx: int) -> None:
        lo, hi = bounds[idx]
        # Windows CPython has no os.pwrite, so each chunk uses its own handle
        # and seeks. Ranges do not overlap, so no cross-thread locking of the
        # file is needed beyond the progress counter.
        with open(a.out, "r+b") as fh:
            pos = lo
            for attempt in range(1, a.retries + 1):
                try:
                    req = urllib.request.Request(
                        a.url, headers={**UA, "Range": "bytes=%d-%d" % (pos, hi)})
                    with urllib.request.urlopen(req, timeout=120) as r:
                        while True:
                            block = r.read(1 << 18)
                            if not block:
                                break
                            fh.seek(pos)
                            fh.write(block)
                            pos += len(block)
                            with lock:
                                done[idx] += len(block)
                    if pos == hi + 1:
                        return
                except Exception as exc:  # transient network error
                    print("  chunk %d attempt %d failed at %d: %s"
                          % (idx, attempt, pos, exc), flush=True)
                    time.sleep(2 * attempt)
            raise RuntimeError("chunk %d incomplete at %d/%d" % (idx, pos, hi + 1))

    with ThreadPoolExecutor(max_workers=a.chunks) as ex:
        futs = [ex.submit(fetch, i) for i in range(a.chunks)]
        while any(not f.done() for f in futs):
            time.sleep(3)
            got = sum(done) / 1024 / 1024
            rate = got * 1024 * 1024 / max(1e-6, time.time() - t0) / 1024
            print("  %.1f / %.1f MB  (%.0f KB/s)"
                  % (got, total / 1024 / 1024, rate), flush=True)
        for f in futs:
            f.result()

    got = md5_file(a.out)
    print("md5 = %s (expected %s)" % (got, a.md5), flush=True)
    if got != a.md5:
        print("FAIL: md5 mismatch", flush=True)
        return 2
    print("OK: downloaded, assembled and md5-verified in %.1f min"
          % ((time.time() - t0) / 60), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
