"""Synthetic data for tests and the end-to-end recovery check. No real outcome is read.

  python3 make_synthetic.py labels --frame out/frame.csv --out out_synth/labels_synth.csv [--beta -40] [--seed 1]
      Synthetic labels for the real frame's input rows: Y = 0.5 clip(g0) + 0.2 clip(g1) + beta * D * H
      + 2 * necessity + N(0, sigma^2). label_filed = T + 60..200 days; ~8% of rows non-scored.
  python3 make_synthetic.py frame --out x.csv     fully synthetic frame (used by tests).
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

SYN_CATS = [("Food at home", 0.067, 1), ("Food away from home", -0.018, 1), ("Apparel and services", 0.014, 1),
            ("Fees and admissions", -0.101, 0), ("Drugs", 0.1, 0), ("Personal services", -0.086, 0),
            ("Tobacco products and smoking supplies", 0.173, 0)]


def synth_frame(n_issuers=60, seed=7, start="2012-04-01", end="2018-03-31"):
    rng = np.random.default_rng(seed)
    quarters = pd.period_range(start, end, freq="Q")
    qD = {str(q): rng.normal(0, 6) for q in quarters}
    qctl = {str(q): rng.normal([0.7, 2.0, 0.5, 0.5], [0.6, 0.5, 1.1, 0.7]) for q in quarters}
    rows = []
    for i in range(n_issuers):
        cik = 1000 + i
        cat, H, nec = SYN_CATS[i % len(SYN_CATS)]
        off = int(rng.integers(5, 60))
        size0 = rng.normal(20, 1.5)
        for j, q in enumerate(quarters):
            T = q.start_time + pd.Timedelta(days=off)
            if T > pd.Timestamp(end) or T < pd.Timestamp(start):
                continue
            rows.append({"cik": cik, "name": f"SYN{i}", "adsh": f"{cik:010d}-{j:02d}-000001", "form": "10-Q",
                         "fp": C.FQ[j % 4], "T": T.strftime("%Y-%m-%d"), "category": cat, "H": H, "necessity": nec,
                         "D": qD[str(q)], **dict(zip(C.CONTROLS, qctl[str(q)])),
                         "g0": rng.normal(4, 10), "g1": rng.normal(4, 10), "size": size0 + rng.normal(0, 0.1),
                         "m": rng.normal(0.08, 0.05), "dm": rng.normal(0, 0.02)})
    return pd.DataFrame(rows)


def synth_labels(frame, beta=-40.0, sigma=5.0, seed=1, nonscored_share=0.08):
    rng = np.random.default_rng(seed)
    n = len(frame)
    g0 = frame["g0"].astype(float).clip(-40, 40)
    g1 = frame["g1"].astype(float).clip(-40, 40)
    y = 0.5 * g0 + 0.2 * g1 + beta * frame["D"].astype(float) * frame["H"].astype(float) \
        + 2.0 * frame["necessity"].astype(float) + rng.normal(0, sigma, n)
    T = pd.to_datetime(frame["T"])
    lf = T + pd.to_timedelta(rng.integers(60, 201, n), unit="D")
    status = np.where(rng.random(n) < nonscored_share,
                      rng.choice(["missing", "noncomparable", "exited", "late"], n), "scored")
    lab = pd.DataFrame({"cik": frame["cik"].values, "adsh": frame["adsh"].values, "T": frame["T"].values,
                        "label_status": status, "label_filed": lf.dt.strftime("%Y-%m-%d").values, "Y": y.values})
    lab.loc[lab["label_status"] != "scored", "Y"] = np.nan
    lab.loc[lab["label_status"].isin(["missing", "exited"]), "label_filed"] = np.nan
    return lab


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["labels", "frame"])
    ap.add_argument("--frame", default=os.path.join(C.MODEL, "out/frame.csv"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--beta", type=float, default=-40.0)
    ap.add_argument("--sigma", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(argv)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.mode == "frame":
        synth_frame(seed=a.seed).to_csv(a.out, index=False)
    else:
        fr = pd.read_csv(a.frame, dtype={"adsh": str})
        synth_labels(fr, beta=a.beta, sigma=a.sigma, seed=a.seed).to_csv(a.out, index=False)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
