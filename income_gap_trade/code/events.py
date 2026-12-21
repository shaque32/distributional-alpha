"""Event table construction: parse, dedup, entry/exit, exclusions, as-of join (spec 3-5)."""
from __future__ import annotations
from bisect import bisect_right
import datetime as dt
import pandas as pd
import params
from tradecal import TradingCalendar, parse_t_public, entry_date, exit_date, NY
from survey import asof_release_index

SURVEY_COLS = ["U", "L", "H", "D", "dU", "dL", "dH", "dD", "ref_month", "release_month"]


def _sort_ts(p):
    d, day, status = p
    if status == "ok":
        return d.timestamp()
    if status == "no_time":
        return dt.datetime.combine(day, dt.time.min, tzinfo=NY).timestamp()
    return float("inf")


def process_events(events: pd.DataFrame, survey_derived: pd.DataFrame, cal: TradingCalendar,
                   horizon=params.HORIZON_TRADING_DAYS):
    """Returns (table, funnel). table has one row per raw event with `status`:
    ok | dup | no_time | bad_t_public | calendar_exhausted | survey_release_between | no_prior_release."""
    ev = events.copy().reset_index(drop=True)
    parsed = [parse_t_public(x) for x in ev["t_public"]]
    ev["t_dt"] = [p[0] for p in parsed]
    ev["t_date"] = [p[1] for p in parsed]
    ev["t_status"] = [p[2] for p in parsed]
    ev["_ts"] = [_sort_ts(p) for p in parsed]
    ev["status"] = "ok"
    ev["dup_of"] = None
    funnel = [("raw_events", len(ev), 0)]

    # dedup: key (cik, fiscal_period), keep min t_public; later copies flagged, never new events
    order = ev.sort_values(["_ts", "event_id"], kind="stable")
    seen = {}
    for idx, cik, fp, eid in zip(order.index, order["cik"], order["fiscal_period"], order["event_id"]):
        k = (str(cik), str(fp))
        if k in seen:
            ev.at[idx, "status"] = "dup"
            ev.at[idx, "dup_of"] = seen[k]
        else:
            seen[k] = eid
    _record(funnel, ev, "after_dedup")

    for reason, cond in (("no_time", ev.t_status == "no_time"), ("bad_t_public", ev.t_status == "bad")):
        m = (ev.status == "ok") & cond
        ev.loc[m, "status"] = reason
    _record(funnel, ev, "after_time_check")

    ev["entry_date"] = None
    ev["exit_date"] = None
    for idx in ev.index[ev.status == "ok"]:
        en = entry_date(ev.at[idx, "t_dt"], cal)
        ex = exit_date(en, cal, horizon) if en is not None else None
        ev.at[idx, "entry_date"] = en
        ev.at[idx, "exit_date"] = ex
        if en is None or ex is None:
            ev.at[idx, "status"] = "calendar_exhausted"
    _record(funnel, ev, "after_calendar")

    rels = list(survey_derived["release_date"])  # sorted ascending (derive_survey guarantees)
    for idx in ev.index[ev.status == "ok"]:
        td, en = ev.at[idx, "t_date"], ev.at[idx, "entry_date"]
        j = bisect_right(rels, td)  # first release strictly after t_public date
        if j < len(rels) and rels[j] <= en:  # in (t_date, entry_date], entry inclusive
            ev.at[idx, "status"] = "survey_release_between"
    _record(funnel, ev, "after_survey_between_exclusion")

    for c in SURVEY_COLS + ["asof_release_date"]:
        ev[c] = None
    for idx in ev.index[ev.status == "ok"]:
        i = asof_release_index(rels, ev.at[idx, "t_date"])
        if i is None:
            ev.at[idx, "status"] = "no_prior_release"
            continue
        row = survey_derived.iloc[i]
        ev.at[idx, "asof_release_date"] = row["release_date"]
        for c in SURVEY_COLS:
            ev.at[idx, c] = row[c]
    _record(funnel, ev, "after_asof_join")

    if "size_bin" not in ev.columns:
        ev["size_bin"] = params.DEFAULT_SIZE_BIN
    ev["size_bin"] = ev["size_bin"].fillna(params.DEFAULT_SIZE_BIN)
    for c in ["S", "U", "L", "H", "D", "dU", "dL", "dH", "dD"]:
        ev[c] = pd.to_numeric(ev[c], errors="coerce")
    return ev.drop(columns=["_ts"]), funnel


def _record(funnel, ev, name):
    n = int((ev.status == "ok").sum())
    funnel.append((name, n, funnel[-1][1] - n))


def reason_counts(tbl):
    return tbl["status"].value_counts().to_dict()
