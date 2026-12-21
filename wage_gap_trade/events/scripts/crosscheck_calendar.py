"""Cross-check wgtevents.nyse_calendar against exchange_calendars (XNYS) and pandas_market_calendars (NYSE).
Usage: .venv/bin/python -I scripts/crosscheck_calendar.py  -> out/calendar_crosscheck.csv"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wgtevents import nyse_calendar as nc

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
mine, closed = nc.build()
m_dates = {s["date"]: s for s in mine}
rows = []
import exchange_calendars as xc, pandas_market_calendars as pmc
x = xc.get_calendar("XNYS", start="2003-01-01", end="2023-12-31")
xs = x.schedule.loc["2003-01-01":"2023-12-31"]
x_dates = {ts.date(): (r["close"].tz_convert("America/New_York").time()) for ts, r in xs.iterrows()}
p = pmc.get_calendar("NYSE").schedule(start_date="2003-01-01", end_date="2023-12-31")
p_dates = {ts.date(): (r["market_close"].tz_convert("America/New_York").time()) for ts, r in p.iterrows()}
alld = sorted(set(m_dates) | set(x_dates) | set(p_dates))
ndiff = 0
for d in alld:
    mc = m_dates[d]["close"].time() if d in m_dates else None
    xc_ = x_dates.get(d); pc = p_dates.get(d)
    if not (mc == xc_ == pc):
        ndiff += 1
        rows.append([d.isoformat(), mc, xc_, pc])
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "calendar_crosscheck.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "mine_close", "exchange_calendars_close", "pandas_market_calendars_close"]); w.writerows(rows)
print(f"sessions mine={len(m_dates)} xnys={len(x_dates)} pmc={len(p_dates)} disagreements={ndiff}")
print(f"early closes mine={sum(s['early_close'] for s in mine)}")
print(f"versions exchange_calendars={xc.__version__} pandas_market_calendars={pmc.__version__}")
for r in rows: print(r)
