"""SYNTHETIC data generator for development and tests. NOT REAL DATA. Never used for any reported result.

CLI:
  python3 code/make_synthetic.py --outdir out/synthetic/<name> [--gamma 0.3] [--seed 1] [--n-issuers 400]
      [--releases wage/release_timestamps.csv]

Writes, all marked SYNTHETIC (directory marker file SYNTHETIC_DATA_NOT_REAL.txt; issuer ciks start 'SYN'):
  inputs.csv, labels.csv (accounting-worker schemas), sic_to_wage.csv, wage_dev_cells.csv (synthetic SICs
  7001-7030 mapped to synthetic industries 99NN00), E.txt (2018-12-31).
Data-generating process: Y = 0.4*S + gamma*S*G + noise, where G is the synthetic wage-gap of the issuer's
industry in the wage vintage current at T (same vintage rule as features.py). gamma = 0 gives a null.
Real release dates (wage/release_timestamps.csv) are reused so the vintage rule is exercised.
"""
import argparse
import os

import numpy as np
import pandas as pd

VINTAGES = [f"M{y}" for y in range(2011, 2018)]
N_IND = 12


def make(outdir, gamma=0.3, seed=1, n_issuers=400, releases="wage/release_timestamps.csv"):
    rng = np.random.default_rng(seed)
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, "SYNTHETIC_DATA_NOT_REAL.txt"), "w").write(
        f"SYNTHETIC data from code/make_synthetic.py (gamma={gamma}, seed={seed}). Not real filings or wages.\n")
    rel = pd.read_csv(releases, dtype=str)
    rel = rel[rel["vintage"].isin(VINTAGES)].copy()
    rel["release_date"] = pd.to_datetime(rel["release_date"])
    rel = rel.sort_values("release_date").reset_index(drop=True)

    inds = [f"99{i:02d}00" for i in range(10, 10 + N_IND)]
    lvl = rng.normal(3.0, 0.3, N_IND)
    cells = []
    for _, r in rel.iterrows():
        for j, k in enumerate(inds):
            if r["vintage"] == "M2013" and j == 0:
                continue                                     # one missing cell to exercise eligibility
            cells.append({"industry": k, "naics4": k[:4], "industry_title": f"SYNTHETIC industry {k}",
                          "vintage": r["vintage"], "naics_version": r["naics_version"],
                          "release_date": r["release_date"].strftime("%Y-%m-%d"),
                          "W": lvl[j] + rng.normal(0, 0.05), "D": rng.normal(0.5, 0.1),
                          "G": rng.normal(0, 0.3), "eligible": True, "level": "4-digit"})
    cells = pd.DataFrame(cells)
    cells.to_csv(os.path.join(outdir, "wage_dev_cells.csv"), index=False)

    sics = [f"{7001 + i:04d}" for i in range(30)]
    mp = []
    for i, s in enumerate(sics):
        for nv in ("NAICS2007", "NAICS2012", "NAICS2017"):
            rej = (s == "7030") or (s == "7029" and nv == "NAICS2017")
            mp.append({"sic": s, "sic_title": f"SYNTHETIC SIC {s}", "naics_version": nv,
                       "wage_industry": "" if rej else inds[i % N_IND], "status": "rejected" if rej else "accepted",
                       "reason": "synthetic rejection" if rej else "single four-digit group",
                       "destinations": "999999"})
    pd.DataFrame(mp).to_csv(os.path.join(outdir, "sic_to_wage.csv"), index=False)
    gmap = {(c.industry, c.vintage): c.G for c in cells.itertuples()}
    sic_ind = {(m["sic"], m["naics_version"]): m["wage_industry"] for m in mp}

    periods = pd.date_range("2011-03-31", "2018-09-30", freq="QE")
    E = pd.Timestamp("2018-12-31")
    rows, labs = [], []
    for i in range(n_issuers):
        cik = f"SYN{i:05d}"
        sic = sics[rng.integers(len(sics))]
        country = "US" if rng.random() > 0.04 else "CA"
        filed = [p + pd.Timedelta(days=int(rng.integers(25, 46))) for p in periods]
        for t, p in enumerate(periods):
            T = filed[t] + pd.Timedelta(days=1)
            adsh = f"{cik}-{t:03d}"
            S = rng.normal(0, 0.05)
            R_qm3 = float(np.exp(rng.normal(17.5, 1.5)))
            vi = rel.index[rel["release_date"] <= T]
            G = 0.0
            if len(vi):
                v = rel.loc[vi[-1]]
                G = gmap.get((sic_ind.get((sic, v["naics_version"]), ""), v["vintage"]), 0.0)
            Y = 0.4 * S + gamma * S * G + 0.002 * (p.quarter == 4) + rng.normal(0, 0.01)
            status = "eligible" if rng.random() > 0.03 else "no_comparison_quarter"
            rows.append({"cik": cik, "adsh": adsh, "period": p.date(), "pos": p.quarter, "filed": filed[t].date(),
                         "T": T.date(), "sic": sic, "countryba": country, "O": 1e6, "R": 1e7,
                         "O_qm4": 1e6, "R_qm4": 1e7, "O_qm3": 1e6, "R_qm3": R_qm3, "S": S,
                         "margin": rng.normal(0.1, 0.05), "growth": rng.normal(0.05, 0.1),
                         "size": rng.normal(17, 1.5), "input_status": status})
            nxt = filed[t + 1] if t + 1 < len(filed) else p + pd.Timedelta(days=91 + 40)
            u = rng.random()
            if nxt > E:
                ls = "exited"
            elif u < 0.05:
                ls = "missing"
            elif u < 0.07:
                ls = "late"
            else:
                ls = "scored"
            labs.append({"cik": cik, "adsh": adsh, "adsh_next": f"{cik}-{t + 1:03d}",
                         "next_filed": nxt.date() if ls in ("scored", "late") else "",
                         "O_next": 1e6 if ls == "scored" else np.nan, "Y": Y if ls == "scored" else np.nan,
                         "label_status": ls})
    pd.DataFrame(rows).to_csv(os.path.join(outdir, "inputs.csv"), index=False)
    pd.DataFrame(labs).to_csv(os.path.join(outdir, "labels.csv"), index=False)
    open(os.path.join(outdir, "E.txt"), "w").write(E.strftime("%Y-%m-%d") + "\n")
    return outdir


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--gamma", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--n-issuers", type=int, default=400)
    ap.add_argument("--releases", default=os.path.join(os.path.dirname(__file__), "..", "wage",
                                                      "release_timestamps.csv"))
    a = ap.parse_args()
    make(a.outdir, a.gamma, a.seed, a.n_issuers, a.releases)
    print(f"SYNTHETIC data written to {a.outdir}")


if __name__ == "__main__":
    main()
