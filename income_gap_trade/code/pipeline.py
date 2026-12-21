"""Glue: inputs (CSV) -> event table -> rows -> seal. No returns are touched here."""
from __future__ import annotations
import pandas as pd
import params
from tradecal import TradingCalendar
from survey import derive_survey
from events import process_events
from model import make_rows, walk_forward, make_signals
from guard import Seal
from ledger import LedgerParams, simulate, common_range, check_combined_cap
from attribution import attribute


def load_inputs(survey_csv, events_csv, trading_days_csv):
    return pd.read_csv(survey_csv), pd.read_csv(events_csv), TradingCalendar.from_csv(trading_days_csv)


def prepare(survey: pd.DataFrame, events: pd.DataFrame, cal: TradingCalendar, cost_table=None):
    sv = derive_survey(survey)
    tbl, funnel = process_events(events, sv, cal)
    rows, sets, n_dropped = make_rows(tbl, cost_table)
    funnel.append(("after_complete_case_features", len(rows), funnel[-1][1] - len(rows)))
    seal = Seal.build(tbl[tbl.status == "ok"], sv["release_date"])
    rows["seal_status"] = [seal.status(e) for e in rows["event_id"]]
    dev = rows[rows.seal_status == "dev"].reset_index(drop=True)
    funnel.append(("development_rows (excl. purged/sealed)", len(dev), len(rows) - len(dev)))
    return dict(survey=sv, tbl=tbl, funnel=funnel, rows=rows, dev=dev, sets=sets, seal=seal, cal=cal,
                n_dropped_missing_feature=n_dropped)


def evaluate(prep, store, lp: LedgerParams = None, min_months=params.MIN_TRAIN_MONTHS):
    """Walk-forward on development rows only, then B / C / B-lowrisk ledgers and C-B attribution."""
    lp = lp or LedgerParams()
    wf = walk_forward(prep["dev"], prep["sets"], store, min_months=min_months)
    sig = make_signals(prep["dev"], wf)
    rng = common_range((sig, "buy_B"), (sig, "buy_C"), (sig, "buy_Blow"))
    res = {}
    for tag in ("B", "C", "Blow"):
        res[tag] = simulate(sig, store, prep["cal"], lp, label=tag, buy_col=f"buy_{tag}",
                            net_col=f"pred_net_{tag}", date_range=rng)
    attr = attribute(res["B"], res["C"], sig, "buy_B", "buy_C")
    return dict(wf=wf, signals=sig, ledgers=res, attribution=attr,
                combined_cap_ok=check_combined_cap(res["B"], res["C"]))
