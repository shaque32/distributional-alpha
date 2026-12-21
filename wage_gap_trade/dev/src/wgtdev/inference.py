"""Paired inference, thresholds and power (FROZEN_SPEC.md s.9)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

BLOCK = 40            # sessions = 2 x holding period (frozen); sensitivity 20 and 60
N_BOOT = 2000
Z80 = float(stats.norm.ppf(0.80))


def threshold(n_versions: int) -> float:
    if n_versions < 1:
        raise ValueError
    if n_versions == 1:
        return 2.00
    if n_versions <= 5:
        return 2.33
    if n_versions <= 10:
        return 2.58
    raise ValueError("no eleventh version")


def mbb_se(x, block=BLOCK, n_boot=N_BOOT, seed=12345) -> float:
    """Moving-block bootstrap SE of the mean of a daily series (circular blocks, length 'block').
    Resampling whole blocks of calendar dates keeps C and B on common dates (the paired difference is resampled)
    and keeps overlapping holdings (block >= holding period) together."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 2:
        return float("nan")
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    xx = np.concatenate([x, x[:block]])
    cs = np.concatenate([[0.0], np.cumsum(xx)])
    starts = rng.integers(0, n, size=(n_boot, nb))
    sums = (cs[starts + block] - cs[starts]).sum(1)
    means = sums / (nb * block)
    return float(means.std(ddof=1))


def mbb_t(x, block=BLOCK, **kw):
    x = np.asarray(x, float)
    se = mbb_se(x, block, **kw)
    # identical series (e.g. identical holdings) -> difference is exactly zero; t undefined, not a finding
    return {"mean": float(x.mean()), "se": se, "t": float(x.mean() / se) if se > 1e-9 else float("nan"),
            "n": int(len(x)), "block": block}


def cluster_t(values, clusters):
    """t of the SUM of contributions with cluster-robust variance (CR1). values: signed per-unit contributions."""
    v = np.asarray(values, float)
    g = pd.Series(v).groupby(np.asarray(clusters)).sum().to_numpy()
    G, N = len(g), len(v)
    if G < 2:
        return {"total": float(v.sum()), "t": float("nan"), "clusters": G}
    cnt = pd.Series(np.ones(N)).groupby(np.asarray(clusters)).sum().to_numpy()
    mu = v.sum() / N
    var = G / (G - 1) * np.sum((g - cnt * mu) ** 2)
    return {"total": float(v.sum()), "se": float(np.sqrt(var)), "t": float(v.sum() / np.sqrt(var)) if var > 0 else float("nan"),
            "clusters": int(G)}


def power(se_mean_daily: float, t_star: float, days_per_year: float = 252.0) -> dict:
    """Effect needed to cross t* vs effect detectable with 80% power (one-sided normal approximation), both from
    the PAIRED-difference standard error (not an assumed volatility)."""
    cross = t_star * se_mean_daily
    p80 = (t_star + Z80) * se_mean_daily
    return {"t_star": t_star, "mean_daily_to_cross": cross, "mean_daily_80pct_power": p80,
            "per_year_to_cross": cross * days_per_year, "per_year_80pct_power": p80 * days_per_year}


def forecast_comparison(df: pd.DataFrame, a="pred_B", b="pred_C", y="y", date="entry_date"):
    """Paired forecast errors (MSE) and rank IC, even when trades are identical. Positive dMSE = C better."""
    d = df.dropna(subset=[a, b, y])
    e_a, e_b = (d[y] - d[a]) ** 2, (d[y] - d[b]) ** 2
    diff = e_a - e_b
    month = pd.to_datetime(d[date]).dt.to_period("M")
    ct_date = cluster_t(diff.to_numpy(), d[date].to_numpy())
    ct_month = cluster_t(diff.to_numpy(), month.to_numpy())
    ic = []
    for m, g in d.groupby(month):
        if len(g) >= 10:
            ic.append((str(m), stats.spearmanr(g[a], g[y])[0], stats.spearmanr(g[b], g[y])[0]))
    ic = pd.DataFrame(ic, columns=["month", "ic_B", "ic_C"])
    dic = ic.ic_C - ic.ic_B
    out = {"n": int(len(d)), "mse_B": float(e_a.mean()), "mse_C": float(e_b.mean()),
           "dmse_B_minus_C": float(diff.mean()), "t_dmse_cluster_date": ct_date["t"],
           "t_dmse_cluster_month": ct_month["t"], "months": int(len(ic)),
           "ic_B_mean": float(ic.ic_B.mean()) if len(ic) else float("nan"),
           "ic_C_mean": float(ic.ic_C.mean()) if len(ic) else float("nan"),
           "dic_mean": float(dic.mean()) if len(ic) else float("nan"),
           "t_dic": float(dic.mean() / (dic.std(ddof=1) / np.sqrt(len(dic)))) if len(ic) > 2 else float("nan")}
    return out
