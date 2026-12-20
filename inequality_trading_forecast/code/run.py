"""Entry point. Default: UNSCORED mode (analytic tables, real-timeline check, self-check). 
`--score` attempts scoring and REFUSES (exit 2) without permission file and real inputs."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import guard, analytic, timeline_check
from ledger import trade_cost, run_ledger
import datetime as dt


def self_check():
    res = []
    c = trade_cost(250, 2.5, 275, 0.0005)
    res.append(("cost arithmetic (hand example 0.38412)", abs(c - 0.38412) < 1e-9))
    cal = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(30)]
    ev = [{"id": 1, "entry_date": cal[2], "exit_date": cal[4], "entry_price": 100.0, "exit_price": 0.0, "trade": True}]
    r = run_ledger(ev, cal[0], cal[20], cal)
    res.append(("full loss of $250 position exhausts strategy budget", abs(r["strategy_budget_left"]) < 1e-9 or r["strategy_budget_left"] < 0))
    res.append(("timeline check (selects 2019-11-05, rejects 2019-12-09)", timeline_check.run_check()["selected_release"] == dt.date(2019, 11, 5)))
    try:
        guard.require_permission(); res.append(("guard refuses without permission", False))
    except guard.ScoringRefused:
        res.append(("guard refuses without permission", True))
    return res


def main(argv):
    if "--score" in argv:
        try:
            guard.require_permission()
        except guard.ScoringRefused as e:
            print("REFUSED:", e); return 2
        print("Permission and inputs present, but scoring pipeline wiring to real data is not implemented here.")
        return 2
    missing = guard.scoring_status()
    print(guard.UNSCORED_MSG)
    print("Missing for scoring:", ", ".join(missing))
    print("\n" + "=" * 70); analytic.print_tables()
    print("\n" + "=" * 70); print("REAL-TIMELINE CHECK (DG Q3 FY2019; D and prices blank/None)")
    for k, v in timeline_check.run_check().items(): print(f"  {k}: {v}")
    print("\n" + "=" * 70); print("SELF-CHECK SUMMARY")
    ok = True
    for name, p in self_check():
        print(f"  [{'PASS' if p else 'FAIL'}] {name}"); ok &= p
    print("  (full test suite: see out/pytest_output.txt)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
