"""Expanding-window forecasts for models P, B, C, C0 (PROTOCOL.md section 3). Writes predictions BEFORE any
evaluation join; it never reads labels except through labels_before().

CLI:
  python3 code/forecast.py --frame OUT/model_frame.csv --labels LABELS.csv --out OUT/predictions.csv \
      [--log OUT/forecast_log.csv]

  --frame   model frame from features.py (only rows with model_eligible == True are used)
  --labels  labels.csv (cik, adsh, adsh_next, next_filed, O_next, Y, label_status); opened only inside
            labels_before(cutoff), which keeps label_status == 'scored' rows with next_filed < cutoff
  --out     predictions.csv: cik, adsh, T, quarter, model, yhat, model_id, n_train, latest_train_label_date,
            industry, vintage, S, G, feature_source, refit_date
  --log     per-refit log (refit date, n_train, status: fitted / skipped_lt_500 / no_prediction_rows)

Refit dates: first day of each calendar quarter from 2013-04-01 through the quarter of the last eligible T.
Training rows at refit r: model-eligible rows joined to labels_before(r). Predictions: model-eligible rows with
T in [r, next refit). A refit with < 500 training rows is skipped and logged (no predictions that quarter).
"""
import argparse
import os

import numpy as np
import pandas as pd

from common import FIRST_REFIT, MIN_TRAIN, cal_quarter, check_dates
from ridge import MODELS, fit_and_predict


def labels_before(labels_path, cutoff, audit=None):
    """The ONLY label access in forecasting. Returns scored labels with next_filed strictly before `cutoff`."""
    cutoff = pd.Timestamp(cutoff)
    lab = pd.read_csv(labels_path, dtype={"cik": str, "adsh": str, "adsh_next": str})
    lab["next_filed"] = pd.to_datetime(lab["next_filed"])
    lab = lab[(lab["label_status"] == "scored") & lab["next_filed"].notna() & (lab["next_filed"] < cutoff)]
    lab = lab[["adsh", "next_filed", "Y"]].copy()
    assert (lab["next_filed"] < cutoff).all(), "label filed on/after cutoff leaked into training"
    check_dates(lab["next_filed"], "training labels")
    if audit is not None:
        audit.append({"cutoff": cutoff, "adsh": set(lab["adsh"]),
                      "max_next_filed": lab["next_filed"].max() if len(lab) else pd.NaT})
    return lab


def refit_dates(max_T):
    dates = []
    r = FIRST_REFIT
    while r <= max_T:
        dates.append(r)
        r = r + pd.offsets.QuarterBegin(startingMonth=1)
    return dates


def run_forecast(frame, labels_path, audit=None):
    f = frame[frame["model_eligible"].astype(str).str.lower() == "true"].copy()
    f["T"] = pd.to_datetime(f["T"])
    check_dates(f["T"], "frame.T")
    f["industry"] = f["industry"].astype(str)
    out, log = [], []
    if f.empty:
        return pd.DataFrame(), pd.DataFrame()
    dates = refit_dates(f["T"].max())
    for i, r in enumerate(dates):
        nxt = dates[i + 1] if i + 1 < len(dates) else r + pd.offsets.QuarterBegin(startingMonth=1)
        lab = labels_before(labels_path, r, audit)
        tr = f.merge(lab, on="adsh", how="inner")
        tr = tr[tr["Y"].notna()]
        assert (tr["next_filed"] < r).all()
        pr = f[(f["T"] >= r) & (f["T"] < nxt)]
        n = len(tr)
        if n < MIN_TRAIN:
            log.append({"refit_date": r.date(), "quarter": cal_quarter(r), "n_train": n, "n_pred": len(pr),
                        "status": "skipped_lt_500"})
            print(f"forecast: refit {r.date()} skipped ({n} < {MIN_TRAIN} training rows)")
            continue
        if pr.empty:
            log.append({"refit_date": r.date(), "quarter": cal_quarter(r), "n_train": n, "n_pred": 0,
                        "status": "no_prediction_rows"})
            continue
        latest = tr["next_filed"].max().date()
        vc = tr["vintage"].value_counts()
        n_vint_500 = int((vc >= MIN_TRAIN).sum())
        y = tr["Y"].astype(float).to_numpy()
        for m in MODELS:
            yhat = fit_and_predict(m, tr, y, pr)
            out.append(pd.DataFrame({
                "cik": pr["cik"].values, "adsh": pr["adsh"].values, "T": pr["T"].dt.strftime("%Y-%m-%d").values,
                "quarter": cal_quarter(r), "model": m, "yhat": yhat, "model_id": f"{m}_{r.date()}",
                "n_train": n, "latest_train_label_date": latest, "industry": pr["industry"].values,
                "vintage": pr["vintage"].values, "S": pr["S"].values, "G": pr["G"].values,
                "feature_source": pr["feature_source"].values, "refit_date": r.date()}))
        log.append({"refit_date": r.date(), "quarter": cal_quarter(r), "n_train": n, "n_pred": len(pr),
                    "status": "fitted", "train_vintages": ";".join(f"{k}:{v}" for k, v in sorted(vc.items())),
                    "n_vintages_ge_500": n_vint_500, "identified": n_vint_500 >= 2})
    pred = pd.concat(out, ignore_index=True) if out else pd.DataFrame()
    return pred, pd.DataFrame(log)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frame", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", default=None)
    a = ap.parse_args()
    frame = pd.read_csv(a.frame, dtype={"cik": str, "adsh": str, "industry": str, "sic": str})
    pred, log = run_forecast(frame, a.labels)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    pred.to_csv(a.out, index=False)
    logp = a.log or os.path.join(os.path.dirname(os.path.abspath(a.out)), "forecast_log.csv")
    log.to_csv(logp, index=False)
    print(f"forecast: {len(pred)} prediction rows ({pred['adsh'].nunique() if len(pred) else 0} issuer-quarters) "
          f"-> {a.out}; log -> {logp}")


if __name__ == "__main__":
    main()
