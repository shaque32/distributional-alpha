#!/usr/bin/env python3
"""Part B: recompute S and the trade schedule for the two directive examples from values QUOTED from
individual EDGAR documents (read with WebFetch on 2026-12-21; URLs below). No prices are used.
Usage: python3 -I scripts/verify_examples.py  -> out/examples.csv"""
import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wgtevents import fsds, nyse_calendar  # noqa: E402
from wgtevents.schedule import Schedule  # noqa: E402

NY = nyse_calendar.NY
E = "https://www.sec.gov/Archives/edgar/data/"
EX = [
    dict(example="Ensign Group Q2 2021 (CIK 1125376)", unit="USD thousands",
         line_opinc="Income from operations", line_rev="Total revenue (2020 10-Q: 'Revenue')",
         opinc_q=64854, opinc_q4_comparative=55434, rev_q4_comparative=584699,
         opinc_q4_original=55434, rev_q4_original=584699,
         src_current=E + "1125376/000112537621000125/ensg-20210630.htm",
         src_original=E + "1125376/000112537620000134/ensg-20200630.htm",
         k8_index=E + "1125376/000112537621000126/0001125376-21-000126-index.htm",
         k8_accepted="2021-07-28 16:11:20", periodic_accepted="2021-07-28 16:05:46",
         periodic_index=E + "1125376/000112537621000125/0001125376-21-000125-index.htm",
         original_accepted="2020-08-05 16:03:04", sic="8051"),
    dict(example="Target Q2 FY2021 (three months ended 2021-07-31 vs 2020-08-01; CIK 27419)", unit="USD millions",
         line_opinc="Operating income", line_rev="Total revenue",
         opinc_q=2467, opinc_q4_comparative=2300, rev_q4_comparative=22975,
         opinc_q4_original=2300, rev_q4_original=22975,
         src_current=E + "27419/000002741921000023/a2021q2ex-99.htm",
         src_original=E + "27419/000002741920000023/tgt-20200801.htm",
         k8_index=E + "27419/000002741921000023/0000027419-21-000023-index.htm",
         k8_accepted="2021-08-18 06:49:00", periodic_accepted="2021-08-27 15:18:48",
         periodic_index=E + "27419/000002741921000026/0000027419-21-000026-index.htm",
         original_accepted="", sic="5331"),
]


def main():
    sch = Schedule(nyse_calendar.build()[0])
    rows = []
    for x in EX:
        S_c, st = fsds.compute_s(x["opinc_q"], x["opinc_q4_comparative"], x["rev_q4_comparative"])
        S_o, st_o = fsds.compute_s(x["opinc_q"], x["opinc_q4_original"], x["rev_q4_original"])
        acc = [dt.datetime.strptime(a, "%Y-%m-%d %H:%M:%S").replace(tzinfo=NY)
               for a in (x["k8_accepted"], x["periodic_accepted"])]
        usable = min(acc)
        p = sch.plan(usable)
        rows.append(dict(x, S_comparative=round(S_c, 6), status=st,
                         S_original=round(S_o, 6) if S_o is not None else "", status_original=st_o,
                         earliest_edgar_availability_et=usable.isoformat(),
                         earliest_source="8-K Item 2.02" if usable == acc[0] else "10-Q",
                         reaction_session=p["reaction_session"], entry_date=p["entry_date"], exit_date=p["exit_date"]))
    out = os.path.join(os.path.dirname(HERE), "out", "examples.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print({k: r[k] for k in ("example", "S_comparative", "S_original", "earliest_edgar_availability_et",
                                 "earliest_source", "reaction_session", "entry_date", "exit_date")})


if __name__ == "__main__":
    main()
