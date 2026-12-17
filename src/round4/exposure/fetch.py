"""Fetch one cleared raw file into gitignored data/raw/<dir>/ and record it in data/raw manifest rows.

    python -m src.round4.exposure.fetch <url> <subdir> [--name file]

bls.gov hosts send the approved contact User-Agent built from $LAB_CONTACT (never written anywhere); other hosts
send the generic lab User-Agent. Prints {url, path, sha256, bytes, retrieved_utc, status}. Refuses hosts in the
rules.yaml excluded_domains list. A low request rate is kept by the caller (one file per call).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from src.round4.common import root, rules, sha256_file, utc_now

GENERIC_UA = "distributional-alpha research lab"
FETCH_LOG = "round4/exposure/fetch_log.jsonl"


def user_agent(host: str) -> str:
    if host == "bls.gov" or host.endswith(".bls.gov"):
        contact = os.environ.get(rules()["data"]["bls_contact_env"])
        if not contact:
            raise SystemExit("bls.gov fetch needs LAB_CONTACT in the environment")
        return f"{GENERIC_UA} (contact: {contact})"
    return GENERIC_UA


def fetch(url: str, subdir: str, name: str | None = None) -> dict:
    rt = root()
    host = urllib.parse.urlparse(url).hostname or ""
    for d in rules(rt)["data"]["excluded_domains"]:
        if host == d or host.endswith("." + d):
            raise SystemExit(f"{host} is an excluded domain")
    out_dir = rt / "data" / "raw" / subdir
    out_dir.mkdir(parents=True, exist_ok=True)
    name = name or Path(urllib.parse.unquote(urllib.parse.urlparse(url).path)).name
    out = out_dir / name
    req = urllib.request.Request(url, headers={"User-Agent": user_agent(host)})
    with urllib.request.urlopen(req, timeout=180) as r:
        status = r.status
        data = r.read()
    out.write_bytes(data)
    time.sleep(1.0)
    row = {"url": url, "path": str(out.relative_to(rt)), "sha256": sha256_file(out), "bytes": len(data),
           "retrieved_utc": utc_now(), "status": status, "user_agent": "contact" if "contact" in
           user_agent(host) else "generic"}
    with open(rt / FETCH_LOG, "a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("subdir")
    ap.add_argument("--name")
    a = ap.parse_args(argv)
    print(json.dumps(fetch(a.url, a.subdir, a.name)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
