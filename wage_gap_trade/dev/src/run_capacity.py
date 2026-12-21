#!/usr/bin/env python3
"""Task 7: metadata capacity bounds on the real calendar. Labelled METADATA BOUNDS, not event counts."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wgtdev import cal, capacity_real as cr, config, split  # noqa: E402

S = split.load()
K = config.N_SLOTS
sd = cal.session_dates()
win = {"dev_full": (S["dev"]["first_session"], S["dev"]["last_session"]),
       "dev_after_warmup": (S["trading_first_session"], S["dev"]["last_session"]),
       "eligible_full_incl_holdout_METADATA_ONLY": (S["eligible_first_session"], S["eligible_last_session"])}
rows, summary = [], {"label": "METADATA BOUNDS on completed 20-session positions; NOT event counts", "K": K}
import datetime as dt  # noqa: E402
for name, (f, l) in win.items():
    a, b = cr.window_idx(dt.date.fromisoformat(f), dt.date.fromisoformat(l))
    U = b - a + 1
    rec = {"window": name, "first": f, "last": l, "sessions": U}
    for supply, ps in (("unlimited", K), ("one_per_session", 1)):
        for settle in (False, True):
            sel, res = cr.solve(cr.intervals(a, b, ps, settle=settle), K)
            tag = f"{supply}{'_settle' if settle else ''}"
            rec[f"max_positions_{tag}"] = len(sel)
            if name != "eligible_full_incl_holdout_METADATA_ONLY" and supply == "unlimited" and not settle:
                for y, n in sorted(cr.by_exit_year(sel).items()):
                    rows.append({"window": name, "exit_year": y, "positions_K16_unlimited": n})
    # effective funded slots under the frozen budget rule with the $0.35 minimum fee (tests: 14 concurrent)
    rec["max_positions_unlimited_K14_effective"] = len(cr.solve(cr.intervals(a, b, 14), 14)[0])
    rec["max_positions_bunched_L20_off14_K14_effective"] = len(cr.solve(
        cr.intervals(a, b, 14, allowed=cr.season_filter(20, 14)), 14)[0])
    k1000, n1000 = cr.slots_needed(a, b)
    rec["slots_needed_for_1000_unlimited"] = k1000
    rec["positions_at_that_K"] = n1000
    rec["usd_per_slot_at_that_K"] = round(config.LOSS_CAP / k1000, 2) if k1000 else None
    summary[name] = rec
    print(rec)

# per calendar year, each year treated as its own window (intersection with dev window)
peryear = []
a0, b0 = cr.window_idx(dt.date.fromisoformat(S["dev"]["first_session"]), dt.date.fromisoformat(S["dev"]["last_session"]))
for y in range(sd[a0].year, sd[b0].year + 1):
    a = max(a0, cal.idx_on_or_after(dt.date(y, 1, 1)))
    b = min(b0, cal.idx_on_or_before(dt.date(y, 12, 31)))
    U = b - a + 1
    n16 = len(cr.solve(cr.intervals(a, b, K), K)[0])
    n1 = len(cr.solve(cr.intervals(a, b, 1), K)[0])
    k, _ = cr.slots_needed(a, b)
    peryear.append({"year": y, "sessions_in_dev_window": U, "max_positions_K16_unlimited": n16,
                    "max_positions_K16_one_per_session": n1, "slots_needed_for_1000_within_year": k})
    print(peryear[-1])

# bunching: reaction sessions only inside 4 seasons of L sessions (unlimited supply inside a season)
bunch = []
for name in ("dev_full", "dev_after_warmup"):
    f, l = win[name]
    a, b = cr.window_idx(dt.date.fromisoformat(f), dt.date.fromisoformat(l))
    for L in (5, 10, 15, 20, 30, 40, 63):
        for off in (7, 14, 21):
            allowed = cr.season_filter(L, off)
            n = len(cr.solve(cr.intervals(a, b, K, allowed=allowed), K)[0])
            ns = len(cr.solve(cr.intervals(a, b, K, allowed=allowed, settle=True), K)[0])
            k, _ = cr.slots_needed(a, b, allowed=allowed)
            bunch.append({"window": name, "season_len_sessions": L, "offset_days_after_qend": off,
                          "max_positions_K16": n, "max_positions_K16_settle": ns, "slots_needed_for_1000": k})
    print([r for r in bunch if r["window"] == name and r["offset_days_after_qend"] == 14])


def w(fn, rs):
    with open(os.path.join(config.OUT, fn), "w", newline="") as fh:
        x = csv.DictWriter(fh, fieldnames=list(rs[0]))
        x.writeheader()
        x.writerows(rs)


w("capacity_dev_by_exit_year.csv", rows)
w("capacity_dev_per_year_windows.csv", peryear)
w("capacity_bunching_sensitivity.csv", bunch)
json.dump(summary, open(os.path.join(config.OUT, "capacity_summary.json"), "w"), indent=1, default=str)
