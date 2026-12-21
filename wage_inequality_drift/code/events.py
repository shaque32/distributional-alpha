"""One reproducible event row: disclosure timing -> signal freeze -> entry -> exit, joined to the wage vintage."""
import datetime as dt
import pandas as pd
from tradecal import is_session, next_session, nth_session_from
from wage_panel import eligible_vintage

REG_OPEN, REG_CLOSE = dt.time(9, 30), dt.time(16, 0)
HOLD = 20

def first_full_session_after(usable_et):
    """First regular session that starts at or after the moment the news is usable."""
    d = usable_et.date()
    if is_session(d) and usable_et.time() <= REG_OPEN:
        return d
    return next_session(d)

def build_event(ev, panel, regime_col="G_STRICT"):
    """ev: dict with issuer, cik, naics, accepted_et (EDGAR acceptance, Eastern), oi_cur, oi_prev, rev_prev, flags."""
    acc = pd.Timestamp(ev["accepted_et"])
    reasons = list(ev.get("exclusions", []))
    if ev["rev_prev"] is None or ev["rev_prev"] <= 0:
        reasons.append("prior revenue not positive")
    S = None if ev["rev_prev"] in (None, 0) else (ev["oi_cur"] - ev["oi_prev"]) / ev["rev_prev"]
    vint = eligible_vintage(panel, ev["naics"], acc)       # locked just before the release
    if vint is None:
        reasons.append("no wage vintage published before release")
    G = None if vint is None else vint.get(regime_col)
    if vint is not None and pd.isna(G):
        reasons.append(f"G undefined under {regime_col} (fewer than 4 comparable vintages)")
    sig_session = first_full_session_after(acc.to_pydatetime())
    entry = next_session(sig_session)
    exit_ = nth_session_from(entry, HOLD)
    return {
        "issuer": ev["issuer"], "naics": ev["naics"], "accepted_et": str(acc),
        "S": S, "vintage": None if vint is None else int(vint["VINTAGE"]),
        "vintage_available_et": None if vint is None else str(vint["AVAILABLE_ET"]),
        "P10": None if vint is None else float(vint["P10"]), "P50": None if vint is None else float(vint["P50"]),
        "W": None if vint is None else float(vint["W"]), "D": None if vint is None else float(vint["D"]),
        "G": None if (G is None or pd.isna(G)) else float(G),
        "signal_frozen_close": str(sig_session), "entry_open": str(entry), "exit_close": str(exit_),
        "status": "excluded" if reasons else "qualifies", "reasons": "; ".join(reasons),
    }
