"""SYNTHETIC event panel for the end-to-end dress rehearsal. Nothing here is an observation of any real stock.

Real inputs used: NYSE calendar, wage releases (dev vintages only, through the guard) and their 4-digit industries.
Synthetic: issuers, announcement times, S and all firm features, price paths, dividends, delistings, missed fills,
spreads and the cash rate. The expected 20-session excess return contains a PLANTED S x G effect (beta_sg) that is set
to 0 for the null version.
"""
from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from . import cal, config
from .joins import WageIndex

SYNTHETIC_TAG = "SYNTHETIC"


def synthetic_cash_rate(dates):
    """Annual rate path, SYNTHETIC (a smooth ramp, not the T-bill series): 0.1% until 2015-12, then linear to 2.4%
    at 2019-03. Daily accrual = annual rate x calendar days since previous session / 365."""
    out = np.zeros(len(dates))
    for i, d in enumerate(dates):
        if d < dt.date(2016, 1, 1):
            a = 0.001
        else:
            a = 0.001 + 0.023 * min(1.0, (d - dt.date(2016, 1, 1)).days / (dt.date(2019, 3, 1) - dt.date(2016, 1, 1)).days)
        gap = (d - dates[i - 1]).days if i > 0 else 1
        out[i] = a * gap / 365.0
    return out


def make_panel(wage_rows, split, beta_sg=0.04, n_industries=80, issuers_per_ind=8, seed=1, idio_sd20=0.08):
    rng = np.random.default_rng(seed)
    wi = WageIndex(wage_rows)
    dev_v = set(split["dev"]["vintages"])
    elig = sorted({r["industry"] for r in wage_rows if r["vintage"] in dev_v and r["eligible"] == "True"})
    inds = list(rng.choice(elig, size=min(n_industries, len(elig)), replace=False))
    # fixed (non-window) z-scale for the planted G, computed from the dev wage rows
    gvals = np.array([float(r["G"]) for r in wage_rows if r["vintage"] in dev_v and r["eligible"] == "True"])
    g_mu, g_sd = gvals.mean(), gvals.std()
    sch = cal.schedule()
    sd = cal.session_dates()
    hs = dt.date.fromisoformat(split["holdout"]["first_session"])
    first = dt.date.fromisoformat(split["eligible_first_session"])
    rel_days = sorted({dt.date.fromisoformat(r["release_date"]) for r in wage_rows})
    ind_eff = {i: rng.normal(0, 0.005) for i in inds}
    rows = []
    eid = 0
    times = [(7, 0), (16, 5), (9, 30), (12, 0), (8, 0), (16, 30)]
    tprob = [0.40, 0.40, 0.05, 0.05, 0.05, 0.05]
    for ii, ind in enumerate(inds):
        for k in range(issuers_per_ind):
            issuer = f"SYN{ii:03d}{k:02d}"
            beta = rng.uniform(0.6, 1.4)
            li, size = rng.normal(0, 1), rng.normal(6, 1.5)
            for y in range(2011, 2020):
                for qe in (dt.date(y, 3, 31), dt.date(y, 6, 30), dt.date(y, 9, 30), dt.date(y, 12, 31)):
                    day = qe + dt.timedelta(days=int(rng.integers(18, 46)))
                    hh, mm = times[rng.choice(len(times), p=tprob)]
                    # some announcements deliberately on wage release days (edge cases)
                    if rng.random() < 0.01:
                        day = rel_days[rng.integers(len(rel_days))]
                    usable = dt.datetime.combine(day, dt.time(hh, mm), cal.NY)
                    eid += 1
                    rows.append({"event_id": f"E{eid:06d}", "issuer_id": issuer, "industry_raw": ind[:4],
                                 "usable_et": usable, "beta": beta, "LI": li + rng.normal(0, 0.1),
                                 "size": size + rng.normal(0, 0.1)})
    ev = pd.DataFrame(rows)
    # schedule + wage as-of join + split/purge
    keep = []
    for r in ev.itertuples():
        p = sch.plan(r.usable_et)
        if p["status"] != "ok":
            keep.append(None)
            continue
        j = wi.join(r.industry_raw, r.usable_et)
        keep.append({**p, **j})
    info = pd.DataFrame([k if k else {"status": "crosses_calendar_end"} for k in keep], index=ev.index)
    ev = pd.concat([ev, info.add_prefix("j_")], axis=1)
    ev["reaction"] = pd.to_datetime(ev.j_reaction_session).dt.date
    ev["entry_date"] = pd.to_datetime(ev.j_entry_date).dt.date
    ev["exit_date"] = pd.to_datetime(ev.j_exit_date).dt.date
    counts = {"generated": len(ev)}
    ev = ev[ev.j_status == "ok"]
    counts["wage_join_ok_with_G"] = len(ev)
    ev = ev[ev.reaction >= first]
    counts["reaction_on_or_after_first_eligible_session"] = len(ev)
    pre = len(ev)
    ev = ev[ev.exit_date < hs]
    counts["purged_label_crosses_holdout_or_after"] = pre - len(ev)
    counts["dev_events"] = len(ev)
    ev = ev.reset_index(drop=True)
    n = len(ev)
    ev["industry"] = ev.j_industry
    ev["vintage"] = ev.j_vintage
    ev["G"], ev["W"], ev["D"] = ev.j_G.astype(float), ev.j_W.astype(float), ev.j_D.astype(float)
    ev["S"] = rng.standard_t(5, n) * 0.02
    ev["mom"] = rng.normal(0.05, 0.3, n)
    ev["react"] = 0.3 * ev.S / 0.02 * 0.03 + rng.normal(0, 0.04, n)
    ev["entry_idx"] = ev.j_entry_idx.astype(int)
    ev["exit_idx"] = ev.j_exit_idx.astype(int)
    zS = (ev.S - 0) / 0.0258   # sd of t5 x 0.02
    zG = (ev.G - g_mu) / g_sd
    mu = (0.01 * zS + beta_sg * zS * zG + 0.005 * (ev.react / ev.react.std())
          + ev.industry.map(ind_eff).to_numpy())
    ev["mu_true"] = mu
    # daily paths: market factor shared by calendar session; drift mu/20 per day on top of cash
    rate = synthetic_cash_rate(sd)
    mkt = rng.normal(0.0003, 0.01, len(sd))
    H = config.HOLD
    idio = rng.normal(0, idio_sd20 / np.sqrt(H), (n, H))
    days = ev.entry_idx.to_numpy()[:, None] + np.arange(H)[None, :]
    r = rate[days] + ev.beta.to_numpy()[:, None] * (mkt[days] - 0.0003) + mu.to_numpy()[:, None] / H + idio
    ev["ref_px"] = np.exp(rng.normal(np.log(25), 1.0, n))
    ev["open_px"] = ev.ref_px * np.exp(rng.normal(0, 0.01, n))
    # day-1 return runs open->close; closes[k] = close of holding day k+1
    closes = ev.open_px.to_numpy()[:, None] * np.cumprod(1 + r, axis=1)
    ev["div_day"] = np.where(rng.random(n) < 0.25, rng.integers(0, H, n), -1)
    ev["div_ps"] = np.where(ev.div_day >= 0, 0.005 * ev.open_px, 0.0)
    dl = rng.random(n) < 0.004
    ev["delist_day"] = np.where(dl, rng.integers(0, H, n), -1)
    ev["delist_type"] = np.where(rng.random(n) < 0.6, "performance", "merger")
    ev["dlret"] = np.where(ev.delist_type == "performance", rng.normal(-0.3, 0.1, n), rng.normal(0.15, 0.05, n))
    ev.loc[dl & (rng.random(n) < 0.3), "dlret"] = np.nan
    ev.loc[~dl, "dlret"] = np.nan
    ev["missed_fill"] = rng.random(n) < 0.02
    ev["half_spread"] = np.clip(np.exp(rng.normal(np.log(0.003), 0.5, n)) * np.exp(-(ev["size"] - 6) * 0.3), 0.0005, 0.05)
    ev["y"] = label_from_path(ev, closes, rate)
    ev["synthetic"] = SYNTHETIC_TAG
    return ev, closes, rate, counts


def label_from_path(ev, closes, rate):
    """20-session excess return: (exit value + dividends) / entry open - 1 - cash return over the same sessions.
    Delisting: value at the delisting close x (1 + dlret) (missing performance -> -100%, merger -> 0) then cash."""
    H = config.HOLD
    out = np.zeros(len(ev))
    E = ev.reset_index(drop=True)
    for i in range(len(E)):
        days = E.entry_idx[i] + np.arange(H)
        cash = rate[days]
        p0 = E.open_px[i]
        dd = int(E.div_day[i])
        div = E.div_ps[i] if dd >= 0 else 0.0
        dl = int(E.delist_day[i])
        if dl >= 0:
            r = E.dlret[i]
            if not np.isfinite(r):
                r = -1.0 if E.delist_type[i] == "performance" else 0.0
            v = closes[i, dl] * (1 + r) + (div if dd <= dl and dd >= 0 else 0.0)
            v *= np.prod(1 + cash[dl + 1:])
        else:
            v = closes[i, H - 1] + div
        out[i] = v / p0 - np.prod(1 + cash)
    return out
