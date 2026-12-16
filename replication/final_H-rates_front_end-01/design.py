"""Design matrices, the walk-forward scheme and the registered test for H-rates_front_end-01."""
from __future__ import annotations

import numpy as np
import pandas as pd

import econ

BASE_COLS = ["const", "lag_rx", "slope", "cp", "payroll_g", "unrate", "cpi_head", "cpi_core", "med_g", "C"]
AUG_COLS = BASE_COLS + ["WC"]
FWD = ["f1", "f2", "f3", "f4", "f5"]
NW_LAGS = 6               # quarters; the card says "at least 6"
MIN_NONOVERLAP_C0 = 10
ALPHA = 0.05


def cp_gamma(df: pd.DataFrame) -> np.ndarray:
    """Cochrane-Piazzesi-type factor loadings: average 2-5 year 12-month excess return on a constant and the
    five one-year forward rates, estimated on the rows of df only."""
    Z = np.column_stack([np.ones(len(df)), df[FWD].values])
    g, *_ = np.linalg.lstsq(Z, df["rxbar"].values, rcond=None)
    return g


def cp_apply(df: pd.DataFrame, g: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(df)), df[FWD].values]) @ g


def matrix(df: pd.DataFrame, cp: np.ndarray, cols=AUG_COLS) -> np.ndarray:
    d = df.assign(const=1.0, cp=cp)
    return d[cols].values.astype(float)


def n_nonoverlap_c0(qidx_c0: np.ndarray) -> int:
    """Greedy count of C = 0 origins spaced at least four quarters apart."""
    count, last = 0, None
    for q in sorted(int(x) for x in qidx_c0):
        if last is None or q - last >= 4:
            count, last = count + 1, q
    return count


def walk_forward_weights(df: pd.DataFrame) -> dict:
    """Expanding walk-forward as linear maps of the target vector.

    For origin s the training set is every retained decision date whose 12-month target is realized by s
    (qidx <= qidx_s - 4).  The CP-type factor is re-estimated inside each training window.  Forecasts are
    yhat_b = Wb @ y and yhat_a = Wa @ y, so the identical design can be replayed on simulated targets.
    """
    q = df["qidx"].values
    n = len(df)
    rows, Wb, Wa = [], [], []
    for i in range(n):
        tr = np.where(q <= q[i] - 4)[0]
        if len(tr) == 0:
            continue
        c0 = tr[df["C"].values[tr] == 0]
        if n_nonoverlap_c0(q[c0]) < MIN_NONOVERLAP_C0:
            continue
        dtr = df.iloc[tr]
        g = cp_gamma(dtr)
        Xtr = matrix(dtr, cp_apply(dtr, g))
        xs = matrix(df.iloc[[i]], cp_apply(df.iloc[[i]], g))[0]
        wb, wa = np.zeros(n), np.zeros(n)
        Ab, _, _ = econ.hat_rows(Xtr[:, :-1])
        Aa, _, _ = econ.hat_rows(Xtr)
        wb[tr] = xs[:-1] @ Ab
        wa[tr] = xs @ Aa
        rows.append(i); Wb.append(wb); Wa.append(wa)
    return {"rows": np.array(rows, dtype=int), "Wb": np.array(Wb), "Wa": np.array(Wa)}


def oos_eval(wf: dict, Y: np.ndarray, qidx: np.ndarray, keep: np.ndarray | None = None) -> dict:
    rows = wf["rows"]
    Fb, Fa = wf["Wb"] @ Y, wf["Wa"] @ Y
    Yo = Y[rows]
    Eb, Ea = Yo - Fb, Yo - Fa
    if keep is not None:
        Eb, Ea, Fb, Fa, rows = Eb[keep], Ea[keep], Fb[keep], Fa[keep], rows[keep]
    out = econ.clark_west(Eb, Ea, Fb, Fa, qidx[rows], NW_LAGS)
    out.update(Eb=Eb, Ea=Ea, Fb=Fb, Fa=Fa, rows=rows)
    return out


def full_sample_tests(df: pd.DataFrame, Y: np.ndarray, D: np.ndarray, cp: np.ndarray | None = None,
                      nw_lags: int = NW_LAGS) -> dict:
    """Coefficient b on W(1-C) with baseline controls: Newey-West, Hodrick 1B, non-overlapping January."""
    if cp is None:
        cp = cp_apply(df, cp_gamma(df))
    X = matrix(df, cp)
    bcol = AUG_COLS.index("WC")
    res = econ.coef_tests(X, bcol, Y, D, df["qidx"].values, nw_lags)
    jan = np.array([d.month == 1 for d in df.index])
    res["jan"] = econ.ols_classical(X[jan], bcol, Y[jan])
    return res
