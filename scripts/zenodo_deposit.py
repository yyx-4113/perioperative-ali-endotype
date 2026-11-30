#!/usr/bin/env python3
"""Mint a Zenodo DOI for an archived release of this repository.

Why this exists: the deposit must be performed from a host that can reach
zenodo.org. The author's workstation cannot (its egress proxy answers
502 for CONNECT zenodo.org:443), so the deposit runs on a GitHub runner
instead, driven by .github/workflows/zenodo-doi.yml. The Zenodo personal
access token is held only as an encrypted repository secret and is never
written to disk or to a log.

Standard library only: no pip install, so the runner cannot drift.

Environment
    ZENODO_TOKEN   personal access token with deposit:write
    TAG            the git tag being archived (e.g. v0.5.0-a-route-plosone-v1.2)
    VERSION        human version string written to the deposit (e.g. 0.5.0)
    ARCHIVE        path to the zip that will be uploaded
    PUBLISH        "yes" to publish, anything else leaves a draft
    REPO           owner/repo, used for the related-identifier URL

Outputs
    zenodo_deposit_result.json   raw API response, the authoritative artifact
    stdout                       a short human summary (also the step summary)
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

API = "https://zenodo.org/api"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def call(method: str, url: str, token: str, *, json_body=None, data=None,
         content_type: str | None = None) -> dict:
    body = None
    headers = {"Authorization": "Bearer %s" % token}
    if json_body is not None:
        body = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif data is not None:
        body = data
        if content_type:
            headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1200]
        sys.stderr.write("%s %s -> HTTP %s\n%s\n" % (method, url, exc.code, detail))
        raise SystemExit(1)
    return json.loads(raw) if raw else {}


def find_open_draft(token: str, title: str):
    """Return an unsubmitted deposition with this title, or None."""
    try:
        listing = call("GET", "%s/deposit/depositions?size=50&sort=mostrecent"
                       % API, token)
    except SystemExit:
        return None
    for item in listing if isinstance(listing, list) else []:
        if item.get("submitted"):
            continue
        if item.get("metadata", {}).get("title", "").strip() == title.strip():
            return item
    return None


def build_metadata(tag: str, version: str, repo: str) -> dict:
    z = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    repo_url = "https://github.com/%s" % repo
    meta = {
        "title": z["title"],
        "upload_type": z.get("upload_type", "software"),
        "description": z["description"],
        "creators": z["creators"],
        "access_right": z.get("access_right", "open"),
        "license": z.get("license", "MIT"),
        "keywords": z.get("keywords", []),
        "version": version,
        "publication_date": dt.date.today().isoformat(),
        "related_identifiers": [
            {"identifier": "%s/tree/%s" % (repo_url, tag),
             "relation": "isSupplementTo", "scheme": "url"},
            {"identifier": "%s/releases/tag/%s" % (repo_url, tag),
             "relation": "isAlternateIdentifier", "scheme": "url"},
        ],
    }
    for key in ("language", "notes"):
        if z.get(key):
            meta[key] = z[key]
    return meta


def main() -> int:
    token = os.environ.get("ZENODO_TOKEN", "").strip()
    if not token:
        sys.stderr.write("ZENODO_TOKEN is empty: add the repository secret first.\n")
        return 2
    tag = os.environ["TAG"].strip()
    version = os.environ.get("VERSION", tag.lstrip("v")).strip()
    archive = pathlib.Path(os.environ["ARCHIVE"]).resolve()
    publish = os.environ.get("PUBLISH", "no").strip().lower() == "yes"
    repo = os.environ.get("REPO", "yyx-4113/perioperative-ali-endotype").strip()

    if not archive.is_file():
        sys.stderr.write("archive missing: %s\n" % archive)
        return 2

    meta = build_metadata(tag, version, repo)

    # Idempotency: a half-finished draft from an earlier attempt is reused
    # rather than duplicated, so a retry cannot leave an orphan deposit behind.
    reuse_id = os.environ.get("REUSE_ID", "").strip()
    dep = None
    if reuse_id:
        dep = call("GET", "%s/deposit/depositions/%s" % (API, reuse_id), token)
        if dep.get("submitted"):
            sys.stderr.write(
                "deposition %s is already published (doi=%s); refusing to "
                "reuse it -- omit REUSE_ID to mint a new version.\n"
                % (reuse_id, dep.get("doi", "?")))
            return 2
        print("reusing draft       = id %s (REUSE_ID)" % reuse_id)
    else:
        dep = find_open_draft(token, meta["title"])
        if dep:
            print("reusing draft       = id %s (matched by title)" % dep["id"])
    if dep:
        dep_id, links = dep["id"], dep["links"]
        for existing in dep.get("files", []):
            call("DELETE", existing["links"]["self"], token)
            print("removed stale file  = %s" % existing.get("filename", "?"))
    else:
        dep = call("POST", "%s/deposit/depositions" % API, token,
                   json_body={"metadata": {"prereserve_doi": True}})
        dep_id, links = dep["id"], dep["links"]
        print("new draft           = id %s" % dep_id)
    print("reserved doi        = %s"
          % (dep.get("metadata", {}).get("prereserve_doi", {}).get("doi")
             or dep.get("doi", "?")))

    bucket = links["bucket"]
    upload_url = "%s/%s" % (bucket.rstrip("/"), archive.name)
    call("PUT", upload_url, token, data=archive.read_bytes(),
         content_type="application/octet-stream")
    print("uploaded            = %s (%.1f MiB)"
          % (archive.name, archive.stat().st_size / 1048576))

    dep = call("PUT", "%s/deposit/depositions/%s" % (API, dep_id), token,
               json_body={"metadata": meta})
    print("metadata set        = title/creators/license/version %s" % version)

    if publish:
        dep = call("POST", "%s/deposit/depositions/%s/actions/publish"
                   % (API, dep_id), token)
        print("published           = yes")
    else:
        print("published           = no (draft left for review)")

    doi = dep.get("doi") or dep.get("metadata", {}).get("doi", "")
    concept = dep.get("conceptdoi", "")
    links = dep.get("links", {})
    result = {
        "deposition_id": dep_id,
        "status": dep.get("state") or dep.get("status", ""),
        "submitted": dep.get("submitted"),
        "doi": doi,
        "doi_url": dep.get("doi_url", ""),
        "conceptdoi": concept,
        "conceptdoi_url": links.get("conceptdoi", ""),
        "record_url": links.get("html", ""),
        "tag": tag,
        "version": version,
        "archive": archive.name,
        "archive_bytes": archive.stat().st_size,
        "metadata_title": meta["title"],
        "queried_at_utc": dt.datetime.now(dt.timezone.utc)
                            .strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    out = ROOT / "zenodo_deposit_result.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("\nDOI      = %s" % doi)
    print("concept  = %s" % concept)
    print("record   = %s" % result["record_url"])
    print("saved    = %s" % out.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
