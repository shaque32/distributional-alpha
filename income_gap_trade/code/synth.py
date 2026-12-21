"""SYNTHETIC fixtures only. Nothing here resembles real prices, returns or survey values."""
from __future__ import annotations
import datetime as dt
import numpy as np
import pandas as pd
from tradecal import TradingCalendar


def make_calendar(start="2013-01-01", end="2023-12-31"):
    """Synthetic calendar: weekdays minus Jan 1, Jul 4, Dec 25 and the 4th Thursday of November."""
    days = []
    for d in pd.bdate_range(start, end):
        d = d.date()
        if (d.month, d.day) in ((1, 1), (7, 4), (12, 25)):
            continue
        if d.month == 11 and d.weekday() == 3 and 22 <= d.day <= 28:
            continue
        days.append(d)
    return TradingCalendar(days)


def make_survey(seed=1, start="2014-01", months=84, missing_ref=(), missing_lh=()):
    rng = np.random.default_rng(seed)
    per = pd.period_range(start, periods=months, freq="M")
    L = 30 + np.cumsum(rng.normal(0, .3, months))
    H = 25 + np.cumsum(rng.normal(0, .3, months))
    U = 5 + np.cumsum(rng.normal(0, .15, months))
    rows = []
    for i, p in enumerate(per):
        if str(p) in missing_ref:
            continue
        rel = (p + 1).to_timestamp() + pd.Timedelta(days=int(rng.integers(3, 10)))
        while rel.weekday() >= 5:
            rel += pd.Timedelta(days=1)
        l, h = (np.nan, np.nan) if str(p) in missing_lh else (L[i], H[i])
        rows.append(dict(release_date=rel.date().isoformat(), ref_month=str(p), U=U[i], L=l, H=h))
    return pd.DataFrame(rows)


def make_events(seed=2, n=700, start="2014-03-01", end="2020-12-31", n_conv=2, dup_frac=0.03, cal=None):
    rng = np.random.default_rng(seed)
    cal = cal or make_calendar()
    days = [d for d in cal.days if pd.Timestamp(start).date() <= d <= pd.Timestamp(end).date()]
    times = ["07:00:00", "11:00:00", "16:15:00", "08:30:00", "13:45:00"]
    rows = []
    for i in range(n):
        d = days[int(rng.integers(0, len(days)))]
        t = times[int(rng.integers(0, len(times)))]
        row = dict(event_id=f"E{i:05d}", cik=1000 + i, issuer=f"ISS{i}", sector=f"S{int(rng.integers(0, 4))}",
                   fiscal_period=f"{d.year}Q{(d.month - 1) // 3 + 1}", t_public=f"{d.isoformat()}T{t}-05:00",
                   timestamp_source=["wire", "edgar_acceptance"][int(rng.integers(0, 2))],
                   S=float(rng.normal(0, 1)), size_bin=["small", "mid", "large"][int(rng.integers(0, 3))])
        for k in range(n_conv):
            row[f"x_conv_{k + 1}"] = float(rng.normal(0, 1))
        rows.append(row)
    df = pd.DataFrame(rows)
    # amendments: later copies of an existing (cik, fiscal_period)
    dups = df.sample(int(dup_frac * n), random_state=seed).copy()
    dups["event_id"] = [f"A{i:05d}" for i in range(len(dups))]
    dups["t_public"] = [(pd.Timestamp(x[:19]) + pd.Timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%S") + x[19:] for x in dups["t_public"]]
    return pd.concat([df, dups], ignore_index=True)


def make_labels(rows_all: pd.DataFrame, planted: bool, seed=3, noise=0.05, beta_S=0.01, gamma=0.03):
    """Synthetic prices. planted=True: return = beta_S*S + gamma*S*z(dD) + noise; else pure noise."""
    rng = np.random.default_rng(seed)
    n = len(rows_all)
    sig = np.zeros(n)
    if planted:
        z = rows_all["dD"].to_numpy(float) / 0.42
        sig = beta_S * rows_all["S"].to_numpy(float) + gamma * rows_all["S"].to_numpy(float) * z
    ret = np.clip(sig + rng.normal(0, noise, n), -0.95, None)
    px = 50 * np.exp(rng.normal(0, .5, n))
    return pd.DataFrame(dict(event_id=rows_all["event_id"].to_numpy(), entry_open=px, exit_close=px * (1 + ret),
                             dividend=0.0))
