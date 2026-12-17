"""Stream-filtered ingest of Census LEHD QWI state files (R2026Q4 latest release) for the R4-L calibration.

    python -m src.round4.qwi.ingest [--states ca,ny] [--workers 3]

Refuses unless require_gate("G_cards", "R4-L") passes. For each state, downloads
qwi_<st>_sa_f_gs_n4_op_u.csv.gz and qwi_<st>_sa_f_gs_n3_op_u.csv.gz (sex by age, all firms, state geography,
private ownership, not seasonally adjusted) as a byte stream. While streaming, each decompressed line is split and
the year field is tested FIRST: rows outside 2005..2019 are skipped before any value is parsed, so no observation
dated 2024-01-01 or later (nor 2020..2023) is ever parsed or stored. Kept rows: sex 0, agegrp A03/A05/A06, ownercode
A05, firmage 0, firmsize 0, seasonadj U; n3 files keep only the 3-digit QWI codes that an OEWS exposure unit maps
to. The full raw file is NOT retained (it contains the sealed window): its sha256 and md5 (checked against Census's
md5sum file) are recorded, and only the filtered extract is stored under gitignored data/raw/qwi_<release>/ with
its own sha256. Redistribution of QWI values is unverified: only hashes are committed (manifest).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import gzip
import hashlib
import io
import json
import sys
import time
import urllib.request
import zlib
from pathlib import Path

from src.round4.common import root, utc_now

UA = "distributional-alpha research lab"
BASE = "https://lehd.ces.census.gov/data/qwi/latest_release"
STATES = ("ak al ar az ca co ct dc de fl ga hi ia id il in ks ky la ma md me mi mn mo ms mt nc nd ne nh nj nm nv "
          "ny oh ok or pa ri sc sd tn tx ut va vt wa wi wv wy").split()          # 50 states + DC (PR excluded)
YEAR_MIN, YEAR_MAX = 2005, 2019
AGES = {"A03", "A05", "A06"}
KEEP_COLS = ("geography", "ind_level", "industry", "agegrp", "year", "quarter", "Emp", "sEmp")
MANIFEST = "round4/power/R4-L/qwi_manifest.json"


def http_get(url: str, timeout: int = 300):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout)


def needed_n3(rt: Path) -> set[str]:
    rows = list(csv.DictReader(open(rt / "round4/exposure/concordance_oews2022_naics4_to_qwi.csv")))
    return {r["qwi_industry"] for r in rows if r["qwi_ind_level"] == "3"}


def year_ok(year_field: str) -> bool:
    """Date test on the raw string, before any value in the row is parsed."""
    return len(year_field) == 4 and year_field.isdigit() and YEAR_MIN <= int(year_field) <= YEAR_MAX


def filter_lines(lines, n3_codes: set[str] | None):
    """Generator over decoded CSV lines (header first). Yields (header, kept_row_values) for kept rows.
    Year/quarter are tested before anything else in the row is looked at."""
    it = iter(lines)
    header = next(it).rstrip("\r\n").split(",")
    ix = {c: header.index(c) for c in header}
    iy = ix["year"]
    stats = {"rows_seen": 0, "rows_outside_years": 0, "rows_kept": 0}
    out = []
    for ln in it:
        stats["rows_seen"] += 1
        f = ln.rstrip("\r\n").split(",")
        if not year_ok(f[iy]):                     # date filter first
            stats["rows_outside_years"] += 1
            continue
        if (f[ix["sex"]] != "0" or f[ix["agegrp"]] not in AGES or f[ix["ownercode"]] != "A05"
                or f[ix["firmage"]] != "0" or f[ix["firmsize"]] != "0" or f[ix["seasonadj"]] != "U"
                or f[ix["geo_level"]] != "S"):
            continue
        if n3_codes is not None and f[ix["industry"]] not in n3_codes:
            continue
        out.append([f[ix[c]] for c in KEEP_COLS])
        stats["rows_kept"] += 1
    return out, stats


def _iter_gz_lines(resp, hashers, dec_hasher=None, chunk=1 << 20):
    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
    buf = b""
    nbytes = 0
    while True:
        b = resp.read(chunk)
        if not b:
            break
        nbytes += len(b)
        for h in hashers:
            h.update(b)
        db = d.decompress(b)
        if dec_hasher is not None:
            dec_hasher.update(db)
        buf += db
        *lines, buf = buf.split(b"\n")
        for ln in lines:
            yield ln.decode("ascii", "replace")
    tail = d.flush()
    if dec_hasher is not None:
        dec_hasher.update(tail)
    buf += tail
    if buf:
        for ln in buf.split(b"\n"):
            if ln:
                yield ln.decode("ascii", "replace")
    hashers[0].nbytes = nbytes  # type: ignore[attr-defined]


class _H:
    def __init__(self, name):
        self.h = hashlib.new(name)
        self.nbytes = 0

    def update(self, b):
        self.h.update(b)

    def hexdigest(self):
        return self.h.hexdigest()


def census_md5(st: str) -> dict:
    with http_get(f"{BASE}/{st}/qwi_{st}.md5sum", 60) as r:
        txt = r.read().decode()
    out = {}
    for ln in txt.splitlines():
        p = ln.split()
        if len(p) == 2:
            out[p[1].lstrip("*").split("/")[-1]] = p[0]
    return out


def version(st: str) -> str:
    with http_get(f"{BASE}/{st}/version_qwi.txt", 60) as r:
        return r.read().decode().strip()


def ingest_file(st: str, level: str, rt: Path, release: str, n3: set[str], md5s: dict) -> dict:
    name = f"qwi_{st}_sa_f_gs_{level}_op_u.csv.gz"
    url = f"{BASE}/{st}/{name}"
    sha, md5, dmd5 = _H("sha256"), _H("md5"), _H("md5")
    t0 = time.time()
    with http_get(url) as resp:
        status = resp.status
        rows, stats = filter_lines(_iter_gz_lines(resp, [sha, md5], dmd5), n3 if level == "n3" else None)
    out_dir = rt / "data" / "raw" / f"qwi_{release}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{st}_{level}_{YEAR_MIN}_{YEAR_MAX}.csv.gz"
    bio = io.StringIO()
    w = csv.writer(bio, lineterminator="\n")
    w.writerow(KEEP_COLS)
    w.writerows(rows)
    with gzip.GzipFile(out, "wb", mtime=0) as g:
        g.write(bio.getvalue().encode())
    return {"state": st, "level": level, "url": url, "status": status, "retrieved_utc": utc_now(),
            "seconds": round(time.time() - t0, 1), "full_stream_bytes": sha.nbytes,
            "full_stream_sha256": sha.hexdigest(), "full_stream_md5": md5.hexdigest(),
            "decompressed_md5": dmd5.hexdigest(), "census_md5_uncompressed": md5s.get(name[:-3]),
            "md5_matches_census": md5s.get(name[:-3]) == dmd5.hexdigest(),
            "full_file_retained": False, "extract": str(out.relative_to(rt)),
            "extract_sha256": hashlib.sha256(out.read_bytes()).hexdigest(), **stats}


def ingest_state(st: str, rt: Path, n3: set[str]) -> list[dict]:
    ver = version(st)
    rel = {ln.split()[5] for ln in ver.splitlines() if ln.strip()}
    if len(rel) != 1:
        raise RuntimeError(f"{st}: mixed releases {rel}")
    release = rel.pop()
    md5s = census_md5(st)
    rows = []
    for level in ("n4", "n3"):
        r = ingest_file(st, level, rt, release, n3, md5s)
        r["release"] = release
        r["version_qwi"] = ver
        rows.append(r)
        print(json.dumps({k: r[k] for k in ("state", "level", "rows_kept", "md5_matches_census", "seconds")}),
              flush=True)
    return rows


def main(argv=None) -> int:
    from src.round4.gate import require_gate
    ap = argparse.ArgumentParser()
    ap.add_argument("--states", default=",".join(STATES))
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args(argv)
    rt = root()
    gate = require_gate("G_cards", "R4-L", rt)
    n3 = needed_n3(rt)
    states = [s for s in a.states.split(",") if s]
    mpath = rt / MANIFEST
    man = json.loads(mpath.read_text()) if mpath.exists() else {"files": []}
    done = {(f["state"], f["level"]) for f in man["files"]}
    todo = [s for s in states if not {(s, "n4"), (s, "n3")} <= done]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(ingest_state, s, rt, n3): s for s in todo}
        for fu in cf.as_completed(futs):
            rows = fu.result()
            man["files"] = [f for f in man["files"] if f["state"] != futs[fu]] + rows
            man.update({"gate": gate, "years_kept": [YEAR_MIN, YEAR_MAX], "ages": sorted(AGES),
                        "filters": "sex 0, ownercode A05 (private), firmage 0, firmsize 0, seasonadj U, geo_level S",
                        "n3_codes_kept": sorted(n3), "date_filter": "year field tested on the raw string before "
                        "any value is parsed; rows outside 2005..2019 skipped; full raw file not retained",
                        "updated_utc": utc_now()})
            man["files"].sort(key=lambda f: (f["state"], f["level"]))
            mpath.parent.mkdir(parents=True, exist_ok=True)
            mpath.write_text(json.dumps(man, indent=1) + "\n")
    bad = [f for f in man["files"] if not f["md5_matches_census"]]
    print(json.dumps({"files": len(man["files"]), "md5_mismatch": [(f["state"], f["level"]) for f in bad]}))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
