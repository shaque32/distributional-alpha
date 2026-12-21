"""Statistics (spec 11): cluster-robust net t and block bootstrap by whole survey months. Both refuse sealed rows."""
from __future__ import annotations
import numpy as np
import pandas as pd


def clustered_t(df: pd.DataFrame, seal):
    """df: event_id, value (per-event net return or paired difference), cluster (survey release month).
    t = mean / SE, SE clustered by survey release month with G/(G-1) correction."""
    seal.assert_dev(df["event_id"])
    v = df["value"].to_numpy(float); n = len(v)
    mean = v.mean()
    g = pd.Series(v - mean).groupby(df["cluster"].to_numpy()).sum().to_numpy()
    G = len(g)
    if n < 2 or G < 2:
        return dict(mean=mean, se=np.nan, t=np.nan, n=n, clusters=G)
    se = np.sqrt(G / (G - 1) * (g ** 2).sum()) / n
    return dict(mean=mean, se=se, t=mean / se if se > 0 else np.nan, n=n, clusters=G)


def block_bootstrap(df: pd.DataFrame, seal, n_boot=2000, seed=0):
    """Resample whole survey-month clusters with replacement; statistic = pooled mean."""
    seal.assert_dev(df["event_id"])
    grp = df.groupby("cluster")["value"].agg(["sum", "count"])
    s, c = grp["sum"].to_numpy(), grp["count"].to_numpy()
    G = len(s)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, G, size=(n_boot, G))
    means = s[idx].sum(1) / c[idx].sum(1)
    return dict(mean=float(s.sum() / c.sum()), ci95=(float(np.quantile(means, .025)), float(np.quantile(means, .975))),
                boot_se=float(means.std(ddof=1)), frac_le_zero=float((means <= 0).mean()), n_boot=n_boot, clusters=G)
