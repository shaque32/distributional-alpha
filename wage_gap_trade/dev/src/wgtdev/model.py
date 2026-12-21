"""Expanding-window ridge forecasts for B (conventional), C (wage gap) and the diagnostic D (= C minus S*G only).

Frozen estimator (FROZEN_SPEC.md s.6):
  * Training rows at refit date r: events with exit_date < r (matured labels only). Forecasts for an event use the
    latest refit with r <= entry_date, so every training label ended before the decision.
  * Transforms fitted inside the training window only: each main (S, W, G, LI, size, mom, react) is clipped to the
    window's 1st/99th percentiles, then z-scored; interactions are products of clipped, window-centred mains, then
    z-scored: SW = (S-mS)(W-mW), SG = (S-mS)(G-mG). Forecast rows get the same window clip and scaling.
  * Design: intercept (unpenalised) + continuous z-scores + industry dummies + industry slopes (dummy x zS).
  * Ridge: minimise ||y - Zb||^2 + lambda * sum_{j>0} b_j^2, lambda = alpha * n_train.
  * alpha: chosen once per wage window (at its first refit) by one forward-chaining inner split of the TRAINING rows
    (first 80% of decision dates fit, last 20% validate, inner-fit labels purged if they end on/after the cut),
    minimising validation MSE over ALPHA_GRID (ties -> larger alpha). The SAME RULE is applied to each model's own
    columns (the tuning rule is part of the estimator, so B, C and D share the estimator; imposing B's alpha on C
    would shrink the added columns by a penalty tuned without them).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .features import MODEL_CONT

ALPHA_GRID = (1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0)
MIN_TRAIN = 200
MAINS = ["S", "W", "G", "LI", "size", "mom", "react"]


CLIP = (0.01, 0.99)


def _clipped(df: pd.DataFrame, st: dict, c: str) -> np.ndarray:
    lo, hi = st["clip"][c]
    return np.clip(df[c].to_numpy(float), lo, hi)


def window_stats(tr: pd.DataFrame) -> dict:
    st = {"clip": {c: tuple(np.quantile(tr[c].to_numpy(float), CLIP)) for c in MAINS}}
    for c in MAINS:
        x = _clipped(tr, st, c)
        st[c] = (x.mean(), x.std() or 1.0)
    sw = (_clipped(tr, st, "S") - st["S"][0]) * (_clipped(tr, st, "W") - st["W"][0])
    sg = (_clipped(tr, st, "S") - st["S"][0]) * (_clipped(tr, st, "G") - st["G"][0])
    st["SW"] = (sw.mean(), sw.std() or 1.0)
    st["SG"] = (sg.mean(), sg.std() or 1.0)
    return st


def cont_matrix(df: pd.DataFrame, st: dict, cols) -> np.ndarray:
    out = []
    for c in cols:
        if c == "SW":
            x = (_clipped(df, st, "S") - st["S"][0]) * (_clipped(df, st, "W") - st["W"][0])
        elif c == "SG":
            x = (_clipped(df, st, "S") - st["S"][0]) * (_clipped(df, st, "G") - st["G"][0])
        else:
            x = _clipped(df, st, c)
        out.append((np.asarray(x, float) - st[c][0]) / st[c][1])
    return np.column_stack(out)


class Design:
    """Gram-matrix builder that exploits the block structure of dummies and slopes."""

    def __init__(self, tr: pd.DataFrame, model: str, st: dict | None = None):
        self.model = model
        self.cols = MODEL_CONT[model]
        self.st = st if st is not None else window_stats(tr)
        self.inds = sorted(tr.industry.unique())
        self.pos = {k: i for i, k in enumerate(self.inds)}
        self.k, self.J = len(self.cols), len(self.inds)
        self.p = 1 + self.k + 2 * self.J

    def gram(self, df: pd.DataFrame, y: np.ndarray):
        C = cont_matrix(df, self.st, self.cols)
        zS = C[:, 0]
        ii = df.industry.map(self.pos).to_numpy()
        if np.any(pd.isna(ii)):
            raise ValueError("training industry missing")
        ii = ii.astype(int)
        n, k, J = len(df), self.k, self.J
        ic, idd, isl = slice(1, 1 + k), slice(1 + k, 1 + k + J), slice(1 + k + J, self.p)
        G = np.zeros((self.p, self.p))
        v = np.zeros(self.p)
        bc = lambda w: np.bincount(ii, weights=w, minlength=J)  # noqa: E731
        nj = np.bincount(ii, minlength=J).astype(float)
        sS, sS2 = bc(zS), bc(zS * zS)
        G[0, 0] = n
        G[0, ic] = C.sum(0)
        G[0, idd] = nj
        G[0, isl] = sS
        G[ic, ic] = C.T @ C
        G[ic, idd] = np.vstack([bc(C[:, c]) for c in range(k)])
        G[ic, isl] = np.vstack([bc(C[:, c] * zS) for c in range(k)])
        G[idd, idd] = np.diag(nj)
        G[idd, isl] = np.diag(sS)
        G[isl, isl] = np.diag(sS2)
        G = np.triu(G) + np.triu(G, 1).T
        v[0] = y.sum()
        v[ic] = C.T @ y
        v[idd] = bc(y)
        v[isl] = bc(zS * y)
        return G, v

    def fit(self, df: pd.DataFrame, y: np.ndarray, alpha: float):
        G, v = self.gram(df, y)
        P = np.eye(self.p)
        P[0, 0] = 0.0
        b = np.linalg.solve(G + alpha * len(df) * P, v)
        self.b, self.G, self.n = b, G, len(df)
        return b

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        C = cont_matrix(df, self.st, self.cols)
        zS = C[:, 0]
        k, J = self.k, self.J
        out = self.b[0] + C @ self.b[1:1 + k]
        for r, ind in enumerate(df.industry.to_numpy()):
            j = self.pos.get(ind)
            if j is not None:
                out[r] += self.b[1 + k + j] + self.b[1 + k + J + j] * zS[r]
        return out

    def coef(self, name: str) -> float:
        return float(self.b[1 + self.cols.index(name)])


def sg_r2_on_B(dC: Design) -> float:
    """R^2 of z(S*G) regressed (OLS, min-norm) on all of B's design columns, from C's training Gram matrix."""
    k = dC.k
    sg = 1 + dC.cols.index("SG")
    drop = {1 + dC.cols.index("G"), sg}
    B = [i for i in range(dC.p) if i not in drop]
    GBB, gBs, ss = dC.G[np.ix_(B, B)], dC.G[B, sg], dC.G[sg, sg]
    coef = np.linalg.pinv(GBB) @ gBs
    rss = ss - gBs @ coef
    mean = dC.G[0, sg] / dC.n
    tss = ss - dC.n * mean ** 2
    return float(1 - rss / tss)


def choose_alpha(tr: pd.DataFrame, model_name: str = "B", grid=ALPHA_GRID):
    dates = np.sort(tr.entry_date.to_numpy())
    cut = dates[int(0.8 * len(dates))]
    fit = tr[tr.exit_date < cut]
    val = tr[tr.entry_date >= cut]
    if len(fit) < MIN_TRAIN or len(val) < 20:
        return grid[len(grid) // 2], []
    res = []
    for a in grid:
        d = Design(fit, model_name)
        d.fit(fit, fit.y.to_numpy(), a)
        res.append((a, float(np.mean((val.y.to_numpy() - d.predict(val)) ** 2))))
    best = min(m for _, m in res)
    chosen = max(a for a, m in res if m <= best * (1 + 1e-12))
    return chosen, res


def expanding_forecasts(ev: pd.DataFrame, refit_dates, window_starts, models=("B", "C", "D")):
    """ev needs: event_id, industry, entry_date, exit_date, y, MAINS. Dates are datetime.date.
    Returns (pred DataFrame indexed like ev with pred_<m> and refit_date, refit log DataFrame)."""
    ev = ev.copy()
    preds = {m: np.full(len(ev), np.nan) for m in models}
    refit_of = np.full(len(ev), None, dtype=object)
    log = []
    refit_dates = sorted(refit_dates)
    alpha = {}
    wstarts = set(window_starts)
    for i, r in enumerate(refit_dates):
        nxt = refit_dates[i + 1] if i + 1 < len(refit_dates) else None
        target = (ev.entry_date >= r) & ((ev.entry_date < nxt) if nxt else True)
        if not target.any():
            continue
        tr = ev[ev.exit_date < r]
        assert (tr.exit_date < r).all()
        if len(tr) < MIN_TRAIN:
            log.append({"refit_date": r, "n_train": len(tr), "status": "insufficient_training"})
            continue
        if not alpha or r in wstarts:
            alpha = {m: choose_alpha(tr, m)[0] for m in models}
        st = window_stats(tr)
        y = tr.y.to_numpy()
        row = {"refit_date": r, "n_train": len(tr), "n_industries": tr.industry.nunique(),
               "n_target": int(target.sum()), "status": "ok", **{f"alpha_{m}": alpha[m] for m in models}}
        for m in models:
            d = Design(tr, m, st)
            d.fit(tr, y, alpha[m])
            preds[m][target.to_numpy()] = d.predict(ev[target])
            if m == "C":
                row["coef_SG_C"] = d.coef("SG")
                row["coef_G_C"] = d.coef("G")
                row["r2_SG_on_B"] = sg_r2_on_B(d)
            if m == "B":
                row["coef_S_B"] = d.coef("S")
        refit_of[target.to_numpy()] = r
        log.append(row)
    out = pd.DataFrame({f"pred_{m}": preds[m] for m in models}, index=ev.index)
    out["refit_date"] = refit_of
    return out, pd.DataFrame(log)
