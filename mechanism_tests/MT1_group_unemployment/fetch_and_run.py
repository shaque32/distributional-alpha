"""Fetch MT1 series from the BLS public API v1 (1992-2023 only) and run the pre-registered test."""
from __future__ import annotations

import json
import subprocess
import sys
import time

import pandas as pd

from mt1 import build, run, verdict

SERIES = {"u": "LNU04000000", "g1": "LNU04027659", "g2": "LNU04000006", "pl": "LNU04000091"}
WINDOWS = [(1992, 2001), (2002, 2011), (2012, 2021), (2022, 2023)]
LAST_ALLOWED = pd.Period("2023-12", "M")


def fetch() -> pd.DataFrame:
    rows = []
    for a, b in WINDOWS:
        body = json.dumps({"seriesid": list(SERIES.values()), "startyear": str(a), "endyear": str(b)})
        out = subprocess.run(
            ["curl", "-sS", "-m", "60", "-A", "research-script/1.0", "-H", "Content-Type: application/json",
             "-d", body, "https://api.bls.gov/publicAPI/v1/timeseries/data/"],
            capture_output=True, text=True, check=True).stdout
        js = json.loads(out)
        if js.get("status") != "REQUEST_SUCCEEDED":
            raise SystemExit(f"BLS API: {js.get('status')} {js.get('message')}")
        for s in js["Results"]["series"]:
            for d in s["data"]:
                if not d["period"].startswith("M") or d["period"] == "M13":
                    continue
                p = pd.Period(f"{d['year']}-{d['period'][1:]}", "M")
                if p > LAST_ALLOWED:  # never store the untouched period
                    continue
                rows.append((s["seriesID"], str(p), d["value"]))
        time.sleep(3)
    df = pd.DataFrame(rows, columns=["series", "month", "value"]).drop_duplicates()
    df.to_csv("data_bls_1992_2023.csv", index=False)
    return df


def main() -> int:
    if json.load(open("power_check.json"))["gate_passed"] is not True:
        raise SystemExit("power gate not passed")
    df = fetch() if "--fetch" in sys.argv else pd.read_csv("data_bls_1992_2023.csv", dtype=str)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    wide = df.pivot(index="month", columns="series", values="value")
    wide.index = pd.PeriodIndex(wide.index, freq="M")
    wide = wide.sort_index()
    assert wide.index.max() <= LAST_ALLOWED
    u = wide[SERIES["u"]]
    res = {k: run(build(u, wide[SERIES[k]])) for k in ("g1", "g2", "pl")}
    out = {"months_fetched": [str(wide.index.min()), str(wide.index.max())],
           "missing_values": {k: int(wide[v].isna().sum()) for k, v in SERIES.items()},
           "less_than_high_school": res["g1"], "black": res["g2"], "placebo_35_44": res["pl"],
           "verdict": verdict([res["g1"], res["g2"]], res["pl"])}
    json.dump(out, open("result.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
