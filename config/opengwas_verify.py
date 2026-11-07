#!/usr/bin/env python3
"""OpenGWAS v4 host verification: contract probe + ID enumeration + per-ID audit.

WHY THIS EXISTS (2026-11-06, W0 hard prerequisite) -- RESOLVED
---------------------------------------------------------------
Two authoritative sources appeared to DISAGREE about POST /gwasinfo:

  * Official Swagger 2.0 (https://api.opengwas.io/api/swagger.json): `id` is a
    QUERY array with collectionFormat=multi  ->  POST /gwasinfo?id=A&id=B
  * ieugwasr::gwasinfo() (MRCIEU/ieugwasr R/query.R): httr::POST with
    encode='json'  ->  JSON BODY {"id": ["A","B"]}

LIVE VERDICT 2026-11-06 with a valid regenerated JWT (probe id ieu-b-4982):
  BOTH forms work and both correctly filter MULTIPLE ids (identical responses).
  Swagger is INCOMPLETE (documents only one of two accepted forms), NOT wrong.
  A bare JSON array body returns HTTP 500. POST/GET /gwasinfo with NO arguments
  returns the FULL catalog as a DICT KEYED BY DATASET ID (50,066 entries,
  20.9 MB) -- NOT a list. An unknown id returns HTTP 200 with [] (NOT 404), so
  a 2xx status alone NEVER proves an ID exists: the returned id set is checked.

All of this is recorded in config/opengwas_api_contract.json. A 401 is always
a FAILED verification (the first token supplied on 2026-11-06 was expired;
a regenerated token expiring 2026-11-20 was used for the successful run).

USAGE (token is read ONLY from the environment; never printed, never written)
---------------------------------------------------------------------------
  # POSIX / Git Bash
  export OPENGWAS_JWT="$(cat /path/to/your/JWT.txt)"
  # Step 1: enumerate real IDs (one GET request, proves which IDs exist)
  python config/opengwas_verify.py --list-all --prefix prot-a- eqtl-a-ENSG finn-b-J10_ARDS ieu-b-4982
  # Step 2: pick a proven-real ID from step 1, then settle the request shape
  python config/opengwas_verify.py --probe-contract --probe-id ieu-b-4982
  # Step 3: verify registry IDs plus spot checks using the default shape
  python config/opengwas_verify.py --from-registry --ids ieu-a-2 prot-a-1 eqtl-a-ENSG00000000003

  # Windows PowerShell
  $env:OPENGWAS_JWT = (Get-Content -Raw D:/Desktop/JWT.txt).Trim()
  python config/opengwas_verify.py --probe-contract --probe-id ieu-b-4982

EXECUTED 2026-11-06 with a valid JWT: 50,066 datasets enumerated;
3282 prot-a-* and 19,935 eqtl-a-ENSG* concrete IDs listed;
finn-b-J10_ARDS (165 cases / 216,363 controls, EARLY FinnGen release, NOT R12)
and ieu-b-4982 (Sepsis (critical care), 1,380 / 429,985) host-verified.

OUTPUT ARTIFACTS (all safe to commit; none contain the token)
------------------------------------------------------------
  config/opengwas_api_contract.json          # accepted/rejected shapes + host behaviour evidence
  config/opengwas_all_datasets_YYYYMMDD.tsv # compact 50,066-ID universe (id/trait/sample_size)
  config/opengwas_catalog_subset_YYYYMMDD.csv # full host metadata for registry IDs (incl. NOT_FOUND)
  config/opengwas_ids_<prefix>.tsv          # concrete callable IDs per prefix
  config/gwas_metadata_YYYYMMDD.csv         # per-ID POST-verified host metadata (Gate A input)
"""

import argparse
import csv
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_ROOT = "https://api.opengwas.io/api"
HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY = os.path.join(HERE, "gwas_id_registry.tsv")
CONTRACT = os.path.join(HERE, "opengwas_api_contract.json")
PROBE_ID = "ieu-a-2"  # long-standing MR-Base BMI dataset; used ONLY as a shape probe

SHAPES = ("ieugwasr", "swagger", "legacy-list")


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
def request(root, method, path, jwt, body=None, timeout=60):
    """Return (status, text). Never echoes the token."""
    headers = {
        "Authorization": "Bearer " + jwt,
        "X-Api-Source": "perioperative-ali-endotype/verify",
    }
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(root.rstrip("/") + path, data=data,
                                 headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001 - any transport failure blocks the claim
        return -1, "%s: %s" % (type(exc).__name__, str(exc)[:300])


def parse_json(text):
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None


def rows_from_payload(payload):
    """Normalise every observed /gwasinfo response shape into a list of dicts.

    LIVE FINDING 2026-11-06 (valid JWT): GET /gwasinfo returns a DICT KEYED BY
    DATASET ID with 50,066 entries, e.g. {"ieu-b-5145": {"id": ..., "trait": ...}, ...}.
    POST /gwasinfo may return a list, {"results": [...]}, a single record, or the
    same keyed dict. The original array-only parser silently produced zero rows.
    """
    if isinstance(payload, dict) and "results" in payload:
        payload = payload["results"]
    if isinstance(payload, dict):
        if payload and all(isinstance(v, dict) for v in payload.values()):
            return [dict(v, id=str(v.get("id") or k)) for k, v in payload.items()]
        return [payload] if payload.get("id") else []
    if not isinstance(payload, list):
        return []
    return [r if isinstance(r, dict) else {"id": str(r)} for r in payload]


def ids_from_payload(payload):
    """Extract returned dataset IDs from any of the observed response shapes."""
    return [str(r["id"]) for r in rows_from_payload(payload) if r.get("id")]


def call_shape(root, shape, ids, jwt):
    """Return (status, text, payload) for one candidate request shape."""
    if shape == "ieugwasr":
        return _finish(request(root, "POST", "/gwasinfo", jwt, body={"id": ids}))
    if shape == "swagger":
        q = urllib.parse.urlencode([("id", i) for i in ids])
        return _finish(request(root, "POST", "/gwasinfo?" + q, jwt, body=None))
    if shape == "legacy-list":
        return _finish(request(root, "POST", "/gwasinfo", jwt, body=ids))
    raise ValueError("unknown shape " + shape)


def _finish(status_text):
    status, text = status_text
    return status, text, parse_json(text)


def jwt_expiry_note(jwt):
    """Report ONLY the expiry fact, never the token content."""
    parts = jwt.split(".")
    if len(parts) != 3:
        return "token is not a 3-segment JWT"
    try:
        import base64
        payload = parts[1] + "=" * (-len(parts[1]) % 4)
        d = json.loads(base64.urlsafe_b64decode(payload))
        exp = int(d["exp"])
        now = int(dt.datetime.now(dt.timezone.utc).timestamp())
        when = dt.datetime.fromtimestamp(exp, dt.timezone.utc).isoformat()
        if exp < now:
            return ("token EXPIRED at %s (%.1f days ago). Regenerate it at "
                    "https://api.opengwas.io/ (valid 14 days)." %
                    (when, (now - exp) / 86400.0))
        return "token not expired (expires %s); 401 means invalid/reset/whitespace" % when
    except Exception:  # noqa: BLE001
        return "could not decode token expiry; treat 401 as invalid"


def die_on_401(status, text, jwt):
    if status != 401:
        return
    msg = "Verification FAILED: HTTP 401. " + jwt_expiry_note(jwt)
    if "Invalid token" in text:
        msg += " Host message: 'Invalid token'."
    sys.exit(msg)


# ---------------------------------------------------------------------------
# Contract probe
# ---------------------------------------------------------------------------
def probe_contract(root, jwt, probe_id, force=False):
    """Live-test every candidate shape; persist ALL accepted shapes as evidence.

    LIVE FINDING 2026-11-06 (valid JWT): both `ieugwasr` (JSON body) and
    `swagger` (query multi) are accepted and correctly filter MULTIPLE ids;
    `legacy-list` (bare array body) returns HTTP 500. The Swagger declaration
    is therefore INCOMPLETE, not wrong: it documents only one of two working
    forms. A bare POST returns the FULL 50,066-dataset keyed dict, and an
    unknown id returns HTTP 200 with [] (NOT 404) -- so a 2xx alone never
    proves an ID exists; the returned id set must be checked.
    """
    results = {}
    accepted = []
    for shape in SHAPES:
        status, text, payload = call_shape(root, shape, [probe_id], jwt)
        got = ids_from_payload(payload)
        ok = 200 <= status < 300 and payload is not None and probe_id in got
        results[shape] = {
            "status": status,
            "json_parseable": payload is not None,
            "returned_probe_id": probe_id in got,
            "response_excerpt": text[:220].replace("\n", " "),
        }
        if ok:
            accepted.append(shape)
    winner = accepted[0] if accepted else None  # default; not the only working one

    # Additional host behaviours that matter for downstream verification.
    st_all, tx_all = request(root, "POST", "/gwasinfo", jwt, body=None)
    st_bad, tx_bad = request(root, "POST", "/gwasinfo", jwt,
                             body={"id": ["ieu-b-DOESNOTEXIST"]})
    two_ids = {"id": [probe_id, "finn-b-J10_ARDS"]}
    st_two, tx_two = request(root, "POST", "/gwasinfo", jwt, body=two_ids)
    behaviour = {
        "no_args_returns_full_catalog": {
            "status": st_all, "bytes": len(tx_all),
            "starts_with_object": tx_all.lstrip().startswith("{"),
        },
        "unknown_id": {"status": st_bad, "body_excerpt": tx_bad[:80]},
        "json_body_two_ids": {
            "status": st_two,
            "returned_ids": ids_from_payload(parse_json(tx_two)),
        },
    }
    contract = {
        "verified_on": dt.date.today().isoformat(),
        "probe_id": probe_id,
        "api_root": root,
        "endpoint": "/gwasinfo",
        "official_swagger_declaration": {
            "source": "https://api.opengwas.io/api/swagger.json (swagger 2.0)",
            "parameter": "id, in=query, type=array, collectionFormat=multi",
            "implied_shape": "POST /gwasinfo?id=A&id=B",
            "verdict": "VALID but incomplete: documents only the query form",
        },
        "ieugwasr_declaration": {
            "source": "MRCIEU/ieugwasr R/query.R (gwasinfo -> api_query -> httr::POST encode=json)",
            "implied_shape": "POST /gwasinfo with JSON body {\"id\": [\"A\",\"B\"]}",
            "verdict": "VALID; used by the official R client",
        },
        "probe_results": results,
        "accepted_shapes": accepted,
        "rejected_shapes": [s for s in SHAPES if s not in accepted],
        "behaviour_checks": behaviour,
        "winning_shape": winner,
        "status": "VERIFIED" if winner else "UNRESOLVED (401/5xx/no matching id)",
        "note": ("Both query-multi and JSON-body forms work; winning_shape is only "
                 "the DEFAULT used by later calls. Swagger is incomplete, not wrong. "
                 "An empty 200 response for an unknown id is NOT a verification pass."),
    }
    if winner is None and os.path.exists(CONTRACT) and not force:
        print("WARNING: probe inconclusive; existing contract file left UNCHANGED.")
        first401 = next((r["status"] for r in results.values() if r["status"] == 401), None)
        if first401:
            die_on_401(401, "", jwt)
        print(json.dumps(contract, indent=2))
        sys.exit(2)
    with open(CONTRACT, "w", encoding="utf-8") as fh:
        json.dump(contract, fh, indent=2, ensure_ascii=False)
    print("Contract: %s -> %s" % (contract["status"], CONTRACT))
    if winner:
        print("Accepted shapes: %s (default: %s)" % (", ".join(accepted), winner))
        print("Rejected shapes: %s" % ", ".join(contract["rejected_shapes"]))
    else:
        die_on_401(results[SHAPES[0]]["status"], "", jwt)
        sys.exit(2)
    return winner


def load_winning_shape():
    if not os.path.exists(CONTRACT):
        return None
    with open(CONTRACT, "r", encoding="utf-8") as fh:
        return json.load(fh).get("winning_shape")


# ---------------------------------------------------------------------------
# Full enumeration (GET /gwasinfo, no body)
# ---------------------------------------------------------------------------
def list_all(root, jwt, prefixes):
    status, text, payload = _finish(request(root, "GET", "/gwasinfo", jwt))
    die_on_401(status, text, jwt)
    if not (200 <= status < 300) or payload is None:
        sys.exit("FAILED: GET /gwasinfo status=%s, json_parseable=%s. %s" %
                 (status, payload is not None, text[:200]))
    rows = [r for r in rows_from_payload(payload) if r.get("id")]
    if not rows:
        sys.exit("FAILED: GET /gwasinfo returned no dataset rows (parser saw %s)." %
                 type(payload).__name__)
    stamp = dt.date.today().strftime("%Y%m%d")

    # (1) Compact ID universe: proves existence without inflating the repo.
    all_path = os.path.join(HERE, "opengwas_all_datasets_%s.tsv" % stamp)
    with open(all_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["id", "trait", "sample_size", "verified_on"])
        for r in rows:
            w.writerow([r.get("id", ""), r.get("trait", ""),
                        r.get("sample_size", ""), dt.date.today().isoformat()])
    print("Full enumeration: %d datasets -> %s" % (len(rows), all_path))

    # (2) Full host metadata for every concrete ID named in our registry.
    #     This is the authoritative Gate A input; NOT_FOUND is itself evidence.
    by_id = {str(r["id"]): r for r in rows}
    wanted = []
    with open(REGISTRY, "r", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            ident = row["id"]
            if "*" not in ident and ident not in wanted:
                wanted.append(ident)
    sub_keys = ["requested_id", "catalog_found"]
    for ident in wanted:
        for k in by_id.get(ident, {}):
            if k not in sub_keys:
                sub_keys.append(k)
    sub_path = os.path.join(HERE, "opengwas_catalog_subset_%s.csv" % stamp)
    with open(sub_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=sub_keys, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for ident in wanted:
            rec = {k: "" for k in sub_keys}
            rec["requested_id"] = ident
            hit = by_id.get(ident)
            rec["catalog_found"] = "YES" if hit else "NO"
            if hit:
                for k, v in hit.items():
                    rec[k] = (v if isinstance(v, (str, int, float, bool))
                              else json.dumps(v, ensure_ascii=False))
            w.writerow(rec)
    n_found = sum(1 for i in wanted if i in by_id)
    print("Registry subset: %d/%d IDs present in OpenGWAS catalog -> %s" %
          (n_found, len(wanted), sub_path))
    print("  NOT in OpenGWAS (expected for GCST/deCODE/UKB-PPP candidates): %s" %
          ", ".join(i for i in wanted if i not in by_id))

    ids = [str(r["id"]) for r in rows]
    for prefix in prefixes:
        hits = sorted({i for i in ids if i.startswith(prefix)})
        safe = prefix.rstrip("-").replace("-", "_")
        p = os.path.join(HERE, "opengwas_ids_%s.tsv" % safe)
        with open(p, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter="\t")
            w.writerow(["id", "prefix", "verified_on", "source"])
            for i in hits:
                w.writerow([i, prefix, dt.date.today().isoformat(), "GET /gwasinfo full enumeration"])
        print("  prefix %-16s -> %5d concrete IDs -> %s" % (prefix, len(hits), p))
    return ids


# ---------------------------------------------------------------------------
# Per-ID verification
# ---------------------------------------------------------------------------
def registry_ids():
    """Concrete OpenGWAS IDs worth (re-)verifying via /gwasinfo.

    INCLUDES VERIFIED rows: after the 2026-11-06 pass every concrete ID is
    already VERIFIED, so --from-registry must still re-verify them instead of
    silently returning an empty list. EXCLUDES ID prefixes, external-host
    candidates, GWAS Catalog accessions and the NOT_CALLABLE prefix rows
    (those are proven absent from the catalog and would yield 200 + []).
    """
    callable_states = ("UNVERIFIED", "PENDING_ENUMERATION", "PENDING_PROBE", "VERIFIED")
    out = []
    with open(REGISTRY, "r", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["callable"] not in callable_states:
                continue
            ident = row["id"]
            if "*" in ident or ident.startswith(("deCODE_", "UKB-", "Pietzner", "Olink_",
                                                 "GCST", "FINNGEN_")):
                continue
            out.append(ident)
    return out


def verify_ids(root, jwt, ids, shape):
    status, text, payload = call_shape(root, shape, ids, jwt)
    die_on_401(status, text, jwt)
    if not (200 <= status < 300) or payload is None:
        sys.exit("Verification FAILED: status=%s json_parseable=%s shape=%s. %s" %
                 (status, payload is not None, shape, text[:200]))
    rows = rows_from_payload(payload)
    returned = ids_from_payload(payload)
    missing = [i for i in ids if i not in returned]
    keys = ["requested_id"]
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    keys += ["verified_on", "request_shape", "api_root", "host_status"]
    stamp = dt.date.today().strftime("%Y%m%d")
    out_path = os.path.join(HERE, "gwas_metadata_%s.csv" % stamp)
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for i, r in enumerate(rows):
            row = {k: "" for k in keys}
            # The host may return a keyed dict in arbitrary order; bind the
            # metadata to the ID ITSELF, never to the request position (the
            # 2026-09-27 feature/label misalignment lesson applies here too).
            row["requested_id"] = str(r.get("id") or (ids[i] if i < len(ids) else ""))
            for k, v in r.items():
                row[k] = v if isinstance(v, (str, int, float, bool)) else json.dumps(v, ensure_ascii=False)
            row.update(verified_on=dt.date.today().isoformat(), request_shape=shape,
                       api_root=root, host_status="RETURNED")
            w.writerow(row)
        # An unknown id yields HTTP 200 + []; record it explicitly so Gate A
        # never mistakes a missing row for a pass.
        for i in missing:
            row = {k: "" for k in keys}
            row.update(requested_id=i, verified_on=dt.date.today().isoformat(),
                       request_shape=shape, api_root=root,
                       host_status="NOT_RETURNED")
            w.writerow(row)
    print("Verification: %d/%d IDs returned -> %s" % (len(rows), len(ids), out_path))
    if missing:
        print("FAILED for (must stay UNVERIFIED): %s" % ", ".join(missing))
        sys.exit(2)
    print("Next: update config/gwas_id_registry.tsv from this artifact, then re-run Gate A.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", nargs="*", default=[], help="explicit IDs to verify")
    ap.add_argument("--from-registry", action="store_true",
                    help="verify all concrete UNVERIFIED/PENDING IDs in the registry")
    ap.add_argument("--probe-contract", action="store_true",
                    help="live-test all candidate /gwasinfo request shapes; write contract artifact")
    ap.add_argument("--list-all", action="store_true",
                    help="GET /gwasinfo full enumeration (one request) and filter by --prefix")
    ap.add_argument("--prefix", nargs="*", default=["prot-a-", "eqtl-a-ENSG", "finn-b-J10_ARDS"],
                    help="prefixes to extract from the full enumeration")
    ap.add_argument("--root", default=os.environ.get("OPENGWAS_API_ROOT", DEFAULT_ROOT))
    ap.add_argument("--probe-id", default=PROBE_ID,
                    help="dataset ID used ONLY to test which request shape works; "
                         "pick one from --list-all output so its existence is proven")
    ap.add_argument("--shape", choices=SHAPES, default=None,
                    help="override the winning shape (default: read from contract artifact)")
    args = ap.parse_args()

    jwt = os.environ.get("OPENGWAS_JWT", "").strip()
    if not jwt:
        sys.exit("OPENGWAS_JWT is not set. OpenGWAS v4 requires a JWT for every read "
                 "endpoint. Set it in the environment only (never in a file in this repo).")

    if args.probe_contract:
        shape = probe_contract(args.root, jwt, args.probe_id)
    else:
        shape = None
    if args.list_all:
        list_all(args.root, jwt, args.prefix)
    ids = list(args.ids)
    if args.from_registry:
        ids += [i for i in registry_ids() if i not in ids]
    if shape is None:
        shape = args.shape or load_winning_shape()
    else:
        shape = args.shape or shape
    if ids:
        if shape is None:
            sys.exit("No verified request shape. Run --probe-contract FIRST (with a valid JWT), "
                     "or pass --shape explicitly for an exploratory test.")
        verify_ids(args.root, jwt, ids, shape)
    elif not (args.probe_contract or args.list_all):
        ap.print_help()


if __name__ == "__main__":
    main()
