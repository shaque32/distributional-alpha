"""R4-M years-needed arithmetic from the exposure-free Ken French 49-industry covariance read (SPEC_R4 s5.3 rule 3).

    python -m src.round4.r4m_years fetch      # download the zip into gitignored data/raw/kfrench_49ind/, print hash
    python -m src.round4.r4m_years run --zip PATH

No function here takes an exposure (young-customer share) input. The reader streams the CSV inside the zip and tests
the YYYYMM token of every row before parsing any value: rows dated after 2022-10 (the AI-family outcome cutoff is
2022-12-01; the brief caps the read at 2022-10) are skipped unparsed. This is a logged data read, not a trial.

Consumer set rule (written before any return is read): the French 49 industries whose output is sold mainly to
households as final consumption, in the categories food, beverages, tobacco, household and recreational consumer
goods, apparel, retail, restaurants/hotels/motels, entertainment, autos and personal services:
Food, Soda, Beer, Smoke, Toys, Fun, Hshld, Clths, Autos, PerSv, Rtail, Meals (12 industries). Books (printing and
publishing, much of it business printing) and Hlth/Drugs/MedEq (health care, paid mainly by insurers) are excluded.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import itertools
import json
import math
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

from src.round4.common import root, rules, sha256_file, utc_now

URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/49_Industry_Portfolios_CSV.zip"
UA = "distributional-alpha research lab"
CONSUMER = ("Food", "Soda", "Beer", "Smoke", "Toys", "Fun", "Hshld", "Clths", "Autos", "PerSv", "Rtail", "Meals")
END_YYYYMM = 202210
SECTION = "Average Value Weighted Returns -- Monthly"
OUT = "round4/power/R4-M/years_needed.json"


def read_vw_monthly(lines, end_yyyymm: int = END_YYYYMM):
    """Parse the value-weighted monthly block of the French 49-industry CSV. The date token is tested before any
    value is parsed; rows after end_yyyymm are skipped. Returns (names, dates, R in percent with NaN for -99.99)."""
    it = iter(lines)
    for ln in it:
        if ln.strip().startswith(SECTION):
            break
    else:
        raise ValueError("value-weighted monthly section not found")
    header = [h.strip() for h in next(it).split(",")]
    names = header[1:]
    dates, rows, skipped = [], [], 0
    for ln in it:
        s = ln.strip()
        if not s:
            break
        tok = s.split(",", 1)[0].strip()
        if not (len(tok) == 6 and tok.isdigit()):
            break
        if int(tok) > end_yyyymm:               # date filter before any value is parsed
            skipped += 1
            continue
        vals = [float(v) for v in s.split(",")[1:]]
        dates.append(int(tok))
        rows.append(vals)
    R = np.array(rows, float)
    R[R <= -99.99 + 1e-9] = np.nan
    return names, np.array(dates), R, skipped


def spread_vols(R: np.ndarray, names: list[str], consumer=CONSUMER) -> dict:
    """Annualised volatility (decimal) of every equal-weighted three-against-three long-short spread among the
    consumer industries. Each unordered pair of disjoint triples counted once (sign does not change volatility)."""
    idx = [names.index(c) for c in consumer]
    X = R[:, idx] / 100.0
    ok = ~np.isnan(X).any(1)
    X = X[ok]
    C = np.cov(X, rowvar=False, ddof=1)
    k = len(idx)
    vols, seen = [], set()
    for a in itertools.combinations(range(k), 3):
        rest = [i for i in range(k) if i not in a]
        for b in itertools.combinations(rest, 3):
            key = frozenset([a, b])
            if key in seen:
                continue
            seen.add(key)
            w = np.zeros(k)
            w[list(a)] = 1 / 3
            w[list(b)] = -1 / 3
            vols.append(math.sqrt(12 * w @ C @ w))
    return {"vols": np.array(vols), "n_months": int(ok.sum()), "first_row": int(np.flatnonzero(ok)[0])}


def years_needed(spread: float, vol: float, const: float = 14.8) -> float:
    return const / (spread / vol) ** 2


def summarise(vols: np.ndarray, spread: float, decay: float, cost: float) -> dict:
    v = {"min": float(vols.min()), "median": float(np.median(vols)), "max": float(vols.max())}
    net = spread * (1 - decay) * cost
    return {"vol_annual": v,
            "gross_2pct": {k: {"sharpe": spread / x, "years_needed": years_needed(spread, x)} for k, x in v.items()},
            "after_decay_and_cost": {"spread": net, "rule": f"2% x (1 - {decay}) x {cost}",
                                     **{k: {"sharpe": net / x, "years_needed": years_needed(net, x)}
                                        for k, x in v.items()}}}


def fetch() -> dict:
    rt = root()
    d = rt / "data" / "raw" / "kfrench_49ind"
    d.mkdir(parents=True, exist_ok=True)
    stamp = utc_now().replace(":", "").replace("-", "")
    out = d / f"{stamp}__49_Industry_Portfolios_CSV.zip"
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=120) as r:
        b = r.read()
        status = r.status
        lm = r.headers.get("Last-Modified")
    out.write_bytes(b)
    return {"url": URL, "path": str(out.relative_to(rt)), "sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b),
            "status": status, "last_modified": lm, "retrieved_utc": utc_now()}


def run(zip_path: Path) -> dict:
    from src.round4.contract import refuse_unless_clean
    rt = root()
    run_contract = refuse_unless_clean(rt)       # refusal, not warning (close-out E11)
    P = rules(rt)["power"]
    with zipfile.ZipFile(zip_path) as z:
        member = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        with z.open(member) as f:
            names, dates, R, skipped = read_vw_monthly(io.TextIOWrapper(f, encoding="latin-1"))
    full = spread_vols(R, names)
    d0 = dates[full["first_row"]]
    m30 = dates >= 199211
    recent = spread_vols(R[m30], names)
    spread = 0.02
    res = {
        "card": "R4-M", "kind": "years_needed (exposure-free covariance read; data read, not a trial)",
        "generated_utc": utc_now(), "run_contract": run_contract, "source": {"url": URL, "zip": str(zip_path.relative_to(rt)),
                                               "zip_sha256": sha256_file(zip_path), "member": member,
                                               "section": SECTION, "licence": "data/licences/ken_french.md (local use;"
                                               " no redistribution: only aggregate statistics here)"},
        "date_filter": {"last_month_read": int(dates.max()), "rows_after_cutoff_skipped_unparsed": skipped},
        "consumer_set": list(CONSUMER), "consumer_rule": __doc__.split("Consumer set rule")[1].strip(),
        "n_spreads": int(len(full["vols"])),
        "formula": "years = 14.8 / SR^2, SR = annual spread / annual volatility (z > 3.0, 80% power, SPEC_R4 s5.3 r3)",
        "horizon_cap_years": P["max_horizon_months"] / 12,
        "sharpe_needed_within_cap": math.sqrt(14.8 / (P["max_horizon_months"] / 12)),
        "full_sample": {"months": f"{d0}-{int(dates.max())}", "n_months": full["n_months"],
                        **summarise(full["vols"], spread, P["return_decay_cut"], P["return_cost_haircut"])},
        "last_30_years": {"months": f"199211-{int(dates.max())}", "n_months": recent["n_months"],
                          **summarise(recent["vols"], spread, P["return_decay_cut"], P["return_cost_haircut"])},
        "note": "Gross 2% is the card's smallest effect of interest. The second line applies the s5.3 rule 1 return "
                "haircuts (58% decay cut, then halved for costs) as instructed; the card had no published estimate.",
    }
    out = rt / OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch")
    r = sub.add_parser("run")
    r.add_argument("--zip", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        print(json.dumps(fetch()))
    else:
        res = run(Path(a.zip).resolve())
        print(json.dumps({k: res[k] for k in ("full_sample", "last_30_years", "n_spreads")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
