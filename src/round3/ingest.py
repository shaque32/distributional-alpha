"""Round 3 ingest of BLS LABSTAT flat files for the panel designs (round3/SPEC_R3.md, Wave R3-2).

Two phases, kept apart on purpose:
  predictors  -> loaded BEFORE the power gate. Only series that enter a card's predictor (or a baseline term that
                 is not the outcome) are fetched: SAE statewide employment (total nonfarm, total private, leisure and
                 hospitality, seasonally adjusted), SAE statewide average hourly earnings (total private, leisure and
                 hospitality, not seasonally adjusted, from 2007), CPI-U rent of primary residence for metro areas and
                 the US city average, and the BLS nonfarm business labor share.
  outcomes    -> loaded only AFTER Gate 1 freezes a card (src/round3/cli.py refuses otherwise). LAUS state
                 unemployment rates, SAE statewide retail employment, SAE metro total nonfarm employment.

Holdout (governance/holdout.lock): every data line dated on or after the holdout start is dropped BEFORE storage.
The raw file stored is the filtered text; its MANIFEST note records the sha256 and size of the full server response,
the filter applied and the count of dropped holdout lines (same convention as the Round 2 flat-file ingestor).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

from src.ingestion import common as C

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://download.bls.gov/pub/time.series"
STORE = ROOT / "data" / "store" / "round3"
OUTCOME_FLAG = ROOT / "round3" / "decisions" / "G1_freeze.md"

SAE_PRED_EMP = ("00000000", "05000000", "70000000")     # total nonfarm, total private, leisure and hospitality
SAE_PRED_AHE = ("05000000", "70000000")
SAE_OUTCOME_EMP = ("42000000",)                          # retail trade (state demand outcome)
CPI_RENT_AREAS_PREFIX = "CUUR"                           # not seasonally adjusted
LABOR_SHARE = "PRS85006173"


def contact() -> str:
    c = os.environ.get("LAB_CONTACT", "").strip()
    if not c:
        raise SystemExit("LAB_CONTACT not set (BLS requires a contact in the User-Agent; see research/decisions/wave4.md)")
    return c


def fetch(url: str, retries: int = 4) -> tuple[bytes, dict]:
    req = urllib.request.Request(url, headers={"User-Agent": f"distributional-alpha research lab (contact: {contact()})"})
    for k in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read(), dict(r.headers)
        except Exception as e:  # network retry with backoff
            if k == retries - 1:
                raise
            time.sleep(2 ** (k + 1))
    raise RuntimeError("unreachable")


def holdout_year() -> int:
    hs = C.holdout_start(ROOT)
    assert hs.month == 1 and hs.day == 1, "Round 3 line filter assumes a January 1 holdout start"
    return hs.year


def filter_lines(content: bytes, keep) -> tuple[bytes, int, int]:
    """Keep the header and the data lines whose series id passes keep() and whose year precedes the holdout.
    Fails closed: a kept-series line without a parsable year raises."""
    hy = holdout_year()
    lines = content.decode("utf-8", errors="strict").splitlines()
    head, out, dropped_holdout = lines[0], [], 0
    if not head.lower().startswith("series_id"):
        raise ValueError("LABSTAT data file without header line")
    for ln in lines[1:]:
        parts = ln.split("\t")
        if len(parts) < 4:
            continue
        sid = parts[0].strip()
        if not keep(sid):
            continue
        y = parts[1].strip()
        if not re.fullmatch(r"\d{4}", y):
            raise ValueError(f"unparsable year in kept line: {ln!r}")
        if int(y) >= hy:
            dropped_holdout += 1
            continue
        out.append(ln)
    return ("\n".join([head] + out) + "\n").encode(), len(out), dropped_holdout


def store_raw(rs: C.RawStore, source: str, logical: str, filename: str, url: str, full: bytes, hdr: dict,
              kept: bytes, n_kept: int, n_drop: int, filt: str) -> str:
    notes = {"full_response_sha256": hashlib.sha256(full).hexdigest(), "full_response_bytes": len(full),
             "filter": filt, "lines_kept": n_kept, "holdout_lines_dropped": n_drop,
             "last_modified": hdr.get("Last-Modified"), "server_date": hdr.get("Date"), "etag": hdr.get("ETag")}
    rf, _ = rs.save(source=source, logical=logical, filename=filename, content=kept, url=url,
                    ingestor="src.round3.ingest", notes=notes)
    return rf.path


def parse(kept: bytes) -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(kept), sep="\t", dtype=str, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    df = df.apply(lambda s: s.str.strip())
    m = df["period"].str.fullmatch(r"M(0[1-9]|1[0-2])")
    q = df["period"].str.fullmatch(r"Q0[1-4]")
    df = df[m | q].copy()
    yr = df["year"].astype(int)
    mon = df["period"].where(~df["period"].str.startswith("Q"), None)
    df["freq"] = df["period"].str[0]
    df["obs_date"] = [pd.Timestamp(y, int(p[1:]), 1) if p.startswith("M") else pd.Timestamp(y, 3 * (int(p[2]) - 1) + 1, 1)
                      for y, p in zip(yr, df["period"])]
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df[["series_id", "obs_date", "freq", "value"]].dropna()


def listing(prefix: str) -> list[str]:
    html, _ = fetch(f"{BASE}/{prefix}/")
    names = sorted(set(re.findall(rf'/pub/time\.series/{prefix}/({prefix}\.[^"]+)"', html.decode())))
    return names


def sae(rs: C.RawStore, phase: str) -> pd.DataFrame:
    if phase == "predictors":
        rx = re.compile(r"^(SMS\d{2}00000(" + "|".join(SAE_PRED_EMP) + r")01|SMU\d{2}00000(" + "|".join(SAE_PRED_AHE) + r")03)$")
        filt = "statewide SA employment " + ",".join(SAE_PRED_EMP) + "; statewide NSA AHE " + ",".join(SAE_PRED_AHE)
    else:
        rx = re.compile(r"^(SMS\d{2}00000(" + "|".join(SAE_OUTCOME_EMP) + r")01|SMS\d{2}\d{5}0000000001)$")
        filt = "statewide SA retail employment; all-area SA total nonfarm employment (metro outcomes)"
    files = [f for f in listing("sm") if re.match(r"sm\.data\.\d+[a-z]?\.", f) and "AllData" not in f]
    frames = []
    for f in files:
        url = f"{BASE}/sm/{f}"
        full, hdr = fetch(url)
        kept, n, nd = filter_lines(full, lambda s: bool(rx.match(s)))
        if phase == "outcomes":
            # metro outcome keeps only total nonfarm for non-statewide areas; statewide retail kept as above
            pass
        store_raw(rs, f"BLS_SAE_R3_{phase.upper()}", f.replace(".", "_"), f, url, full, hdr, kept, n, nd, filt)
        frames.append(parse(kept))
        time.sleep(0.5)
    return pd.concat(frames, ignore_index=True)


def single(rs: C.RawStore, prefix: str, fname: str, keep, source: str, filt: str) -> pd.DataFrame:
    url = f"{BASE}/{prefix}/{fname}"
    full, hdr = fetch(url)
    kept, n, nd = filter_lines(full, keep)
    store_raw(rs, source, fname.replace(".", "_"), fname, url, full, hdr, kept, n, nd, filt)
    return parse(kept)


def meta(rs: C.RawStore, prefix: str, names: list[str]) -> None:
    for nm in names:
        url = f"{BASE}/{prefix}/{nm}"
        b, hdr = fetch(url)
        rs.save(source=f"BLS_{prefix.upper()}_META_R3", logical=nm.replace(".", "_"), filename=nm, content=b, url=url,
                ingestor="src.round3.ingest", notes={"metadata_only": True, "last_modified": hdr.get("Last-Modified")})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["predictors", "outcomes"])
    ap.add_argument("--sae-outcomes", action="store_true", help="also fetch SAE retail and metro employment outcomes")
    a = ap.parse_args(argv)
    if a.phase == "outcomes" and not OUTCOME_FLAG.exists():
        raise SystemExit("outcomes refused: no Gate 1 freeze record (round3/decisions/G1_freeze.md)")
    rs = C.RawStore(ROOT)
    STORE.mkdir(parents=True, exist_ok=True)
    frames = []
    if a.phase == "predictors":
        meta(rs, "sm", ["sm.series", "sm.state", "sm.area", "sm.industry", "sm.data_type"])
        meta(rs, "cu", ["cu.series", "cu.area"])
        meta(rs, "pr", ["pr.series"])
        frames.append(sae(rs, "predictors").assign(source="BLS_SAE"))
        frames.append(single(rs, "cu", "cu.data.0.Current",
                             lambda s: s.startswith("CUUR") and s.endswith("SEHA"), "BLS_CPI_RENT_R3",
                             "CPI-U NSA rent of primary residence, all areas").assign(source="BLS_CPI"))
        frames.append(single(rs, "pr", "pr.data.1.AllData", lambda s: s == LABOR_SHARE, "BLS_PR_R3",
                             LABOR_SHARE).assign(source="BLS_PR"))
    else:
        if a.sae_outcomes:
            frames.append(sae(rs, "outcomes").assign(source="BLS_SAE"))
        meta(rs, "la", ["la.series", "la.area"])
        frames.append(single(rs, "la", "la.data.3.AllStatesS",
                             lambda s: bool(re.fullmatch(r"LASST\d{2}0000000000003", s)), "BLS_LAUS_R3",
                             "statewide SA unemployment rate").assign(source="BLS_LAUS"))
    df = pd.concat(frames, ignore_index=True)
    assert df["obs_date"].max() < C.holdout_start(ROOT), "holdout row reached the store"
    df["fetched_at"] = pd.Timestamp.now(tz="UTC").tz_localize(None)
    out = STORE / f"{a.phase}.parquet"
    df.to_parquet(out, index=False)
    rep = {"phase": a.phase, "rows": int(len(df)), "series": int(df["series_id"].nunique()),
           "max_obs_date": str(df["obs_date"].max().date()), "min_obs_date": str(df["obs_date"].min().date()),
           "store_sha256": hashlib.sha256(out.read_bytes()).hexdigest()}
    (ROOT / "round3" / "data").mkdir(parents=True, exist_ok=True)
    (ROOT / "round3" / "data" / f"ingest_{a.phase}.json").write_text(json.dumps(rep, indent=2) + "\n")
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
