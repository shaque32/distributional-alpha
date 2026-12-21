"""Features, closed-form ridge, walk-forward (spec 6-8, 10)."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd
import params
from guard import LabelStore


# ----------------------------------------------------------------------------- features
def conv_columns(tbl):
    cols = [c for c in tbl.columns if c.startswith("x_conv_")]
    if len(cols) > 5:
        raise ValueError("at most 5 x_conv_* columns allowed")
    return cols


def build_design(tbl: pd.DataFrame):
    """Return (X DataFrame, feature sets). Dummy levels come from event metadata only (no labels)."""
    X = pd.DataFrame(index=tbl.index)
    X["S"] = tbl["S"].astype(float)
    X["dU"] = tbl["dU"].astype(float)
    X["S_x_dU"] = X["S"] * X["dU"]
    sectors = sorted(tbl["sector"].dropna().astype(str).unique())
    for s in sectors[1:]:  # first level is the baseline
        X[f"sec_{s}"] = np.where(tbl["sector"].isna(), np.nan, (tbl["sector"].astype(str) == s).astype(float))
    q = pd.Series([d.month for d in tbl["t_date"]], index=tbl.index).sub(1).floordiv(3).add(1)
    for k in (2, 3, 4):  # Q1 baseline
        X[f"qtr_{k}"] = (q == k).astype(float)
    conv = conv_columns(tbl)
    for c in conv:
        X[c] = tbl[c].astype(float)
    base = list(X.columns)
    X["dD"] = tbl["dD"].astype(float)
    X["S_x_dD"] = X["S"] * X["dD"]
    sets = {"B": base, "C": base + ["dD", "S_x_dD"], "D": base + ["dD"]}  # D = C minus S x dD (diagnostic)
    return X, sets


# ----------------------------------------------------------------------------- ridge
@dataclass
class RidgeFit:
    mu: np.ndarray
    sd: np.ndarray
    a: float
    b: np.ndarray
    lam: float

    def predict(self, X):
        return self.a + ((np.asarray(X, float) - self.mu) / self.sd) @ self.b


def fit_ridge(X, y, lam=None) -> RidgeFit:
    """min sum (y - a - Xb)^2 + lam ||b||^2, intercept unpenalized, X standardized with TRAINING mean/SD
    (ddof=0). lam defaults to n_train (fixed policy, no tuning)."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    n, p = X.shape
    mu = X.mean(0)
    sd = X.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    Z = (X - mu) / sd
    a = y.mean()
    lam = float(n if lam is None else lam)
    b = np.linalg.solve(Z.T @ Z + lam * np.eye(p), Z.T @ (y - a))
    return RidgeFit(mu, sd, a, b, lam)


# ----------------------------------------------------------------------------- rows
def make_rows(tbl: pd.DataFrame, cost_table=None, hurdle_mult=params.HURDLE_MULT):
    """Eligible events (status ok) with the common complete-case row set for B/C/Diagnostic.
    Rows with any missing C feature are dropped from ALL models. Returns (rows, sets, n_dropped)."""
    cost_table = cost_table or params.COST_TABLE_ROUND_TRIP
    ok = tbl[tbl.status == "ok"].copy()
    X, sets = build_design(ok)
    complete = X[sets["C"]].notna().all(axis=1)
    n_dropped = int((~complete).sum())
    rows = pd.concat([ok.loc[complete, ["event_id", "cik", "t_dt", "t_date", "entry_date", "exit_date",
                                        "release_month", "asof_release_date", "size_bin", "dL", "dH"]],
                      X.loc[complete]], axis=1)
    rows["rt_cost"] = rows["size_bin"].map(cost_table)
    if rows["rt_cost"].isna().any():
        raise ValueError("size_bin missing from cost table")
    rows["hurdle"] = hurdle_mult * rows["rt_cost"]
    rows["decision_date"] = rows["t_date"]  # recorded interpretation: model frozen as of the t_public date
    rows["_cik"] = rows["cik"].astype(str)
    rows = rows.sort_values(["t_dt", "_cik"], kind="stable").drop(columns="_cik").reset_index(drop=True)
    return rows, sets, n_dropped


def _ord(dates):
    return np.array([d.toordinal() for d in dates])


# ----------------------------------------------------------------------------- walk-forward
def walk_forward(rows: pd.DataFrame, sets, store: LabelStore, min_months=params.MIN_TRAIN_MONTHS,
                 lam=None, cash_return=params.CASH_RETURN_OVER_HORIZON):
    """Expanding walk-forward. For each event, train ONLY on rows whose exit date is strictly before its
    decision date (label maturity). Fewer than min_months distinct survey release months -> no forecast.
    Also calibrates the lower-risk B hurdle multiplier k on training data only."""
    store.seal.assert_dev(rows["event_id"])
    ids = rows["event_id"].to_numpy()
    dec = _ord(rows["decision_date"])
    ex = _ord(rows["exit_date"])
    months = rows["release_month"].to_numpy()
    h = rows["hurdle"].to_numpy(float)
    XB, XC, XD = (rows[sets[k]].to_numpy(float) for k in ("B", "C", "D"))
    out = np.full((len(rows), 5), np.nan)  # predB, predC, predD, k, n_train
    nmon = np.zeros(len(rows), int)
    for i in range(len(rows)):
        m = ex < dec[i]
        m[i] = False
        nmon[i] = len(set(months[m]))
        out[i, 4] = m.sum()
        if nmon[i] < min_months:
            continue
        y = store.y(ids[m], cash_return)  # label access: matured, dev-only rows
        fB = fit_ridge(XB[m], y, lam); fC = fit_ridge(XC[m], y, lam); fD = fit_ridge(XD[m], y, lam)
        out[i, 0] = fB.predict(XB[i:i + 1])[0]
        out[i, 1] = fC.predict(XC[i:i + 1])[0]
        out[i, 2] = fD.predict(XD[i:i + 1])[0]
        out[i, 3] = _lowrisk_k(fB.predict(XB[m]), fC.predict(XC[m]), h[m])
    wf = pd.DataFrame(out, columns=["predB", "predC", "predD", "k_lowrisk", "n_train"])
    wf.insert(0, "event_id", ids)
    wf["n_train_months"] = nmon
    wf["have_forecast"] = wf["predB"].notna()
    return wf


def _lowrisk_k(predB_tr, predC_tr, h_tr):
    """Hurdle multiplier k >= 0 so that B's TRAINING-window participation (predB > k*hurdle)
    matches C's (predC > hurdle). Uses training rows only."""
    n = len(h_tr)
    m = int((predC_tr > h_tr).sum())
    if m == 0:
        return np.inf
    r = np.sort(predB_tr / h_tr)[::-1]
    if m >= n:
        return 0.0
    return max(0.0, float(r[m]))


def make_signals(rows: pd.DataFrame, wf: pd.DataFrame):
    """Action rule (spec 8): buy iff predicted gross excess return > stressed hurdle. B-lowrisk uses k*hurdle.
    The Diagnostic model yields predictions only; it never produces decisions."""
    s = rows[["event_id", "cik", "t_dt", "entry_date", "exit_date", "release_month", "size_bin", "rt_cost", "hurdle"]].copy()
    s = s.merge(wf, on="event_id")
    for tag, pred, hur in (("B", s.predB, s.hurdle), ("C", s.predC, s.hurdle), ("Blow", s.predB, s.hurdle * s.k_lowrisk)):
        s[f"buy_{tag}"] = (pred > hur) & s.have_forecast
        s[f"pred_net_{tag}"] = pred - s.rt_cost
    s["t_public"] = s["t_dt"]
    return s
