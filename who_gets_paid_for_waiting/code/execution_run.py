"""Rerun everything:  python3 -I /mnt/project-files/patient-buyer/code/execution_run.py
Writes ../out/execution_output.txt and ../out/execution_tests.txt. Standard library only, no network."""
import collections
import datetime as D
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

from execution_params import BROKERS, P, v  # noqa: E402
from execution_ledger import Ledger, LossBudget, Rejected, add_bdays, is_bday, settle_date, filled_lots  # noqa: E402
import execution_counts as C  # noqa: E402
import execution_costs as K_  # noqa: E402

OUT = os.path.join(HERE, "..", "out")
NY = len(C.YEARS_L2)


def yr(x):
    return "none" if x == float("inf") else "%.1f" % x


def l1_calendar(year):
    """Weekly expiry days (Friday, or the business day before a holiday)."""
    d = D.date(year, 1, 1)
    while d.weekday() != 4:
        d += D.timedelta(days=1)
    while d.year == year:
        x = d if is_bday(d) else add_bdays(d, -1)
        if x.year == year:
            yield x
        d += D.timedelta(days=7)


def turnover(year_start, days, cost=995.0, proceeds=995.0):
    """Buy as many packages as settled cash allows every business day and exercise the same day."""
    led, d, lots, A = Ledger(), year_start, 0, 0.0
    for i in range(days):
        d = add_bdays(d, 1)
        led.advance(d)
        n = 0
        while led.available() >= cost:
            pos = "p%d_%d" % (i, n)
            led.buy(d, pos, cost)
            led.sell(d, pos, proceeds, exercise=True)
            n += 1
        lots += n
        A += n * cost
    return lots, A, led


def combined(year, l1_model, K=10.0, S=9.00, p=0.95):
    """One ledger, one loss budget: every L2 event of the year plus one L1 package each Friday.
    l1_model 'completed': worst case = put premium (put bought first, stock second, exercise same day).
    l1_model 'strict': worst case = whole package (stock to zero, exercise fails)."""
    fees = K_.known_total(K_.l1_cost_items("Schwab", K)) - v("l1_slippage_per_share") * 100
    led, bud = Ledger(), LossBudget()
    acts = []
    for e in C.l2_events():
        if e["entry"].year == year and e["eligible"] and e["observable"]:
            acts.append((e["entry"], 1, "L2", e["id"], e))
    for f in l1_calendar(year):
        acts.append((f, 2, "L1", "F" + f.isoformat(), None))
    queue, done, refused, A = [], collections.Counter(), collections.Counter(), collections.Counter()
    prin, frac = v("l2_principal_strict"), v("l2_rights_fraction")

    def drain(upto):
        for item in sorted(queue):
            date, order, pos, amt = item
            if date > upto:
                return
            queue.remove(item)
            if order == 0:
                led.pay_call(date, pos)
            else:
                led.sell(date, pos, amt)
                bud.close(date.year, pos, 0.0)

    for date, _, strat, pos, e in sorted(acts, key=lambda a: a[:4]):
        drain(date)
        led.advance(date)
        try:
            if strat == "L2":
                bud.open_position(date.year, pos, strat, prin)
                led.buy(date, pos, prin * frac, funding_call=prin * (1 - frac))
                queue += [(e["expiry_d"], 0, pos, 0.0), (e["sale"], 1, pos, prin)]
                A[strat] += prin
            else:
                cost = 100 * (S + p) + fees
                bud.open_position(date.year, pos, strat, 100 * p + fees if l1_model == "completed" else cost)
                led.buy(date, pos, cost)
                led.sell(date, pos, 100 * K, exercise=True)
                bud.close(date.year, pos, 0.0)  # exercise filed; no price risk remains
                A[strat] += cost
            done[strat] += 1
        except Rejected as r:
            bud.open.pop(pos, None)
            refused[(strat, str(r).split(":")[0].split(" for ")[0])] += 1
    drain(D.date(2100, 1, 1))
    return done, refused, A, led


def report(w):
    w("EXECUTION ANALYST OUTPUT. All prices/strikes are round illustrative numbers. No market observation used.")
    w("\n== 0. Inputs (value | tag | source or note) ==")
    for k, (val, tag, src) in P.items():
        w("%-28s %s | %s | %s" % (k, "unknown" if val is None else val, tag, src))

    # ---------------- L2 counts
    sets, by_year, led1 = C.l2_funnel()
    w("\n== 1. L2 transferable rights, 2001-2018 ==")
    cols = ["raw", "unique", "observable", "eligible_cons", "feasible_ceiling", "feasible_strict", "feasible_stress"]
    w("year " + " ".join("%16s" % c for c in cols) + "  plausible_fills")
    for y in C.YEARS_L2:
        w("%d " % y + " ".join("%16d" % by_year[c][y] for c in cols) + "  unknown")
    w("tot  " + " ".join("%16d" % len(sets[c]) for c in cols) + "  unknown")
    w("\nstage            events  per_year  years_to_1000 (all filled)")
    for c in cols:
        r = len(sets[c]) / NY
        w("%-16s %6d  %8.2f  %8s" % (c, len(sets[c]), r, yr(C.years_to_1000(r))))
    w("\nFill sensitivity (fill rate unknown; missed fills stay in the raw denominator of %d)" % len(sets["raw"]))
    for q in v("fill_sensitivity"):
        for c in ("feasible_ceiling", "feasible_strict"):
            r = q * len(sets[c]) / NY
            w("  fill %3d%%  %-16s r=%5.2f/yr  years=%s" % (q * 100, c, r, yr(C.years_to_1000(r))))
    for label in ("unique", "feasible_strict"):
        w("\nClusters, base = %s (%d events)" % (label, len(sets[label])))
        w("  grouping                     clusters largest events_after_drop yrs(events,after drop) yrs(clusters) yrs(clusters,after drop)")
        for t in C.cluster_table(sets[label], NY):
            w("  %-28s %8d %7d %17d %22s %13s %24s" % (t["grouping"], t["clusters"], t["largest"], t["events_after_drop"],
              yr(t["years_events_after_drop"]), yr(t["years_clusters"]), yr(t["years_clusters_after_drop"])))
    ceil_r = len(sets["feasible_ceiling"]) / NY
    cons = sets["feasible_strict"]
    fam = collections.Counter(e["family"] for e in cons).most_common(1)[0][0]
    # referee objection 13: drop the largest family first, then rerun the ledger so freed capital can be reused
    left = [e for e in sets["eligible_cons"] if e["family"] != fam]
    cons_n = len(C.run_l2_ledger(left, C.v("l2_principal_strict"), capped=True, loss_fraction=1.0)[0])
    cons_r = cons_n / NY
    w("\nL2 CEILING (all observable, no loss cap, all filled): r=%.2f/yr, years=%s" % (ceil_r, yr(C.years_to_1000(ceil_r))))
    w("L2 CONSERVATIVE (strict cap, foreign ADS out, largest sponsor family out, all filled): %d events, r=%.2f/yr, years=%s;"
      % (cons_n, cons_r, yr(C.years_to_1000(cons_r))))
    w("  at 50%% fills r=%.2f, years=%s; at 25%% fills r=%.2f, years=%s" %
      (cons_r / 2, yr(C.years_to_1000(cons_r / 2)), cons_r / 4, yr(C.years_to_1000(cons_r / 4))))
    w("  single ledger, strict: min settled cash %.2f, min available %.2f, good-faith violations %d"
      % (led1.min_settled, led1.min_available, len(led1.violations)))

    # ---------------- L1 counts
    ceiling, conserv = C.l1_scenarios()
    w("\n== 2. L1 expiring ITM equity options ==")
    w("Max strike the cash covers: $%.2f (100-share contract; package cost must be under strike x 100)." % C.l1_max_strike())
    w("Raw events, unique decisions, observable sellers, plausible fills: unknown (no listing-level or quote history).")
    w("Listing rules allow >= %d weekly classes per exchange and %d series per expiry, so cash, not listings, binds the ceiling."
      % (v("weekly_classes_per_exchange"), v("weekly_series_per_expiry")))
    w("CEILING (every Friday, every lot the cash covers is a different issuer, all filled):")
    w("  strike lots/Fri bets/yr yrs_unclustered Friday_clusters yrs_by_Friday events_after_drop_largest_Friday yrs")
    for r in ceiling:
        w("  %6.2f %8d %7d %15s %15d %13s %32d %4s" % (r["strike"], r["lots_per_friday"], r["bets"], yr(r["years_uncl"]),
          r["clusters"], yr(r["years_friday"]), r["after_drop"], yr(r["years_after_drop"])))
    w("CONSERVATIVE (one decision per Friday deadline; share of Fridays with a filled qualifying package is unknown):")
    for r in conserv:
        w("  share %3d%%: r=%5.1f/yr years=%6s | monthly expiries only (before weeklies): r=%4.1f years=%s"
          % (r["fill"] * 100, r["r"], yr(r["years"]), r["r_monthly"], yr(r["years_monthly"])))
    w("Strict loss cap on the stock leg (stock to zero) needs stock x 100 <= $250, i.e. strike about $2.50;")
    w("  with a %d%% gap assumption it needs strike about $%.2f." % (v("gap_loss_fraction") * 100, v("cap_strategy") / v("gap_loss_fraction") / 100))

    # ---------------- other leads
    cs, rs = C.credit_summary(), C.reit_summary()
    w("\n== 3. Credit lead: county tax certificates (inputs from memos/credit_scout.md) ==")
    w("By year: a constant planning ceiling of %d county auctions; no per-year record exists in the memo." % cs["ceiling"])
    w("raw %d (unverified) | unique %d | observable %d (assumed) | retail-eligible unknown | feasible unknown | fills unknown"
      % (cs["ceiling"], cs["ceiling"], cs["ceiling"]))
    w("cash-short-seller bets (protocol-eligible): %d -> years: %s" % (cs["conservative"], yr(cs["years_conservative"])))
    w("ceiling years %s | clustered by state deadline %d/yr -> %s | drop largest (Iowa): %d auctions -> %s; 2 windows -> %s"
      % (yr(cs["years_ceiling"]), cs["clustered"], yr(cs["years_clustered"]), cs["after_drop"], yr(cs["years_after_drop"]), yr(cs["years_after_drop_clustered"])))
    w("\n== 4. Secondary lead: non-traded REIT offers (data/secondary_tpto_nonlisted_reit.csv; 2019 is Q1 only) ==")
    w("year raw_filings issuer_years | retail-eligible unknown | feasible unknown | fills unknown")
    for y in range(2001, 2020):
        w("%d %11d %12d" % ((y,) + rs["by_year"].get(y, (0, 0))))
    w("raw %d, distinct issuer names %d, largest issuer %s (%d)" % (rs["raw"], rs["issuers"], rs["largest"][0], rs["largest"][1]))
    for lab, r in (("ceiling: every 2010-18 filing", rs["filings_per_year"]), ("ceiling: issuer-years 2010-18", rs["issuer_years_per_year"])):
        w("%s: r=%.1f/yr, years=%s (drop largest issuer: r=%.1f, years=%s)" % (lab, r, yr(C.years_to_1000(r)),
          r - rs["drop_1018"], yr(C.years_to_1000(r - rs["drop_1018"]))))
    w("Clusters: one sector (dropping it leaves 0). Undated exits make all holding windows overlap. Expiry weeks not collected.")
    w("Conservative: retail eligibility unverified, so no defensible positive r; years: unknown.")
    w("Sensitivity if a share q of issuer-years were filled: " + ", ".join(
        "q=%d%% -> %s yrs" % (q * 100, yr(C.years_to_1000(q * rs["issuer_years_per_year"]))) for q in v("fill_sensitivity")))

    # ---------------- ledger
    w("\n== 5. One $3,500 ledger ==")
    w("Same-day stock + put + exercise, by settlement era (trade Friday before the change in each era):")
    for d in (D.date(2016, 6, 10), D.date(2018, 6, 8), D.date(2025, 6, 6)):
        w("  trade %s: put premium due %s, stock due %s, strike received %s; cash reusable %s"
          % (d, settle_date(d, "option"), settle_date(d), settle_date(d), settle_date(d)))
    w("Upper bound of turnover: exercise every business day for 252 days, $995 package (strike 10), all filled, gains not reinvested:")
    for lab, start in (("T+3", D.date(2015, 1, 2)), ("T+1", D.date(2024, 6, 3))):
        lots, A, led = turnover(start, 252)
        w("  %s: lots=%d annual filled principal A=$%.0f min settled=%.2f violations=%d" % (lab, lots, A, led.min_settled, len(led.violations)))
    w("Combined ledger (every eligible L2 event of the year + one L1 package per Friday, strike 10 / stock 9.00 / put 0.95):")
    for year in (2017, 2018):
        for model in ("completed", "strict"):
            done, refused, A, led = combined(year, model)
            w("  %d L1 worst case=%-9s funded L1=%2d L2=%2d  A_L1=$%.0f A_L2=$%.0f  min settled=%.2f min available=%.2f refused=%s"
              % (year, model, done["L1"], done["L2"], A["L1"], A["L2"], led.min_settled, led.min_available,
                 dict((" / ".join(k), n) for k, n in refused.items())))
    w("Loss capacity walk (one calendar year):")
    b = LossBudget()

    def show(t):
        w("  %-62s L1 remaining %6.2f  L2 remaining %6.2f" % (t, b.remaining(2025, "L1"), b.remaining(2025, "L2")))
    show("start")
    b.open_position(2025, "a", "L2", 180); b.close(2025, "a", 180); show("after an L2 loss of 180")
    b.open_position(2025, "b", "L1", 97); show("L1 put-only exposure open (97)")
    b.open_position(2025, "c", "L2", 70); show("plus L2 open at 70: both exit badly at once = 167 more")
    b.close(2025, "b", 97); b.close(2025, "c", 70); show("both realised: year total 347, 153 left")
    w("  A stop order does not bound a gap, a halt or a failed exercise; the cap limits what may be opened, not what is lost.")
    w("Partial fill: want 3 lots, 50%% fill -> %d lot; 1 lot wanted, 50%% fill -> %d (minimum lot, a miss)."
      % (filled_lots(3, 0.5), filled_lots(1, 0.5)))

    # ---------------- L1 loss
    w("\n== 6. L1 loss: strike 10, stock 9.00, put 0.95, fees 1.80 (illustrative; gap %d%%) ==" % (v("gap_loss_fraction") * 100))
    w("  state                                                          max_loss  stress_loss  within $250 (max / stress)")
    for name, mx, st, note in K_.l1_loss_table():
        w("  %-62s %8.2f %12.2f   %s / %s  %s" % (name, mx, st, "yes" if mx <= 250 else "NO", "yes" if st <= 250 else "NO", note))
    cv = K_.call_version()
    w("Call version (buy call 1.05, exercise at 10, sell next day): settled cash needed %.2f; max loss %.2f; with gap %.2f."
      % (cv["cash"], cv["max_loss"], cv["gap_loss"]))
    w("  Unsettled strike cash + selling the shares to pay for the exercise = free-riding/liquidation violation.")

    # ---------------- L1 cost
    w("\n== 7. L1 costs and required discount, per 100-share package (principal = strike x 100) ==")
    w("Discount = strike - (ask of stock + ask of put), from executable prices, so spread is not added again.")
    w("Cost items at strike 10:")
    for br in BROKERS:
        w("  %-9s %s" % (br, "; ".join("%s %.3f" % (k, x) for k, x in K_.l1_cost_items(br, 10.0).items())))
    w("broker   strike  E[cost]  1.5x    1.5x_rate  +risk/delay  break-even$  rate     labour  with_labour_rate  $100 @52/yr  $100 @13/yr  $100@52+labour  $100@13+labour")
    for br in BROKERS:
        for k in v("illustrative_strikes"):
            pr = 100 * k
            c = K_.known_total(K_.l1_cost_items(br, k))
            al = K_.l1_allowances(k)
            risk = sum(x for n, x in al.items() if n != "unpaid labour")
            d0 = 1.5 * c + risk
            d1 = d0 + al["unpaid labour"]
            w("%-9s %5.2f %8.2f %6.2f  %8.3f%% %11.2f %12.2f %6.3f%% %8.2f %15.3f%% %11.3f%% %11.3f%% %14.3f%% %14.3f%%"
              % (br, k, c, 1.5 * c, 150 * c / pr, risk, d0, 100 * d0 / pr, al["unpaid labour"], 100 * d1 / pr,
                 100 * K_.required_rate(pr, c, risk, 52), 100 * K_.required_rate(pr, c, risk, 13),
                 100 * K_.required_rate(pr, c, risk + al["unpaid labour"], 52),
                 100 * K_.required_rate(pr, c, risk + al["unpaid labour"], 13)))
    w("Allowance detail at strike 10: " + "; ".join("%s %.3f" % (n, x) for n, x in K_.l1_allowances(10.0).items()))
    w("Bearer: buyer bears every allowance; OCC/NSCC guarantee covers counterparty failure.")
    w("Max tolerable adverse selection (strike 10, Schwab), at illustrative discounts 0.5/1/2%:")
    c = K_.known_total(K_.l1_cost_items("Schwab", 10.0))
    risk = sum(x for n, x in K_.l1_allowances(10.0).items() if n != "unpaid labour")
    w("  " + ", ".join("d=%.1f%% -> %.3f%% of principal" % (100 * d, 100 * K_.max_adverse_selection(d, 1000, c, risk)) for d in (.005, .01, .02)))
    w("Max tolerable IBKR exchange fee per contract (strike 10): " + ", ".join(
        "d=%.1f%% -> $%.2f" % (100 * d, K_.max_unknown_fee(d, 1000, K_.known_total(K_.l1_cost_items("IBKR Pro", 10.0)) - v("fee_ibkr_exchange"), risk)) for d in (.005, .01, .02)))

    w("Max tolerable fixed annual cost (quotes/data) while still netting $100, Schwab, strike 10, 52 packages:")
    w("  " + ", ".join("d=%.1f%% -> $%.0f" % (100 * d, K_.net_annual(d, 52, 1000, c, risk) - 100) for d in (.005, .01, .02)))
    w("Call version per lot, strike 10 (buy call, exercise, sell next day; spread on the sale added because exit is not fixed):")
    for br in BROKERS:
        cc = K_.known_total(K_.l1_call_cost_items(br, 10.0))
        al = K_.l1_allowances(10.0, days=4)
        r_ = al["cash opportunity cost"]
        w("  %-9s E[cost]=%.2f 1.5x=%.2f +delay %.2f -> break-even $%.2f (%.3f%%) before unquantified weekend-gap risk; $100@52 %.3f%%"
          % (br, cc, 1.5 * cc, r_, 1.5 * cc + r_, (1.5 * cc + r_) / 10, 100 * K_.required_rate(1000, cc, r_, 52)))

    # ---------------- L2 cost
    w("\n== 8. L2 costs and required discount per event (illustrative $10 share) ==")
    w("Discount = value of the delivered share at the time of purchase minus (right price per share + subscription price).")
    for br in BROKERS:
        w("  items %-9s P=250: %s" % (br, "; ".join("%s %s" % (k, "UNKNOWN" if x is None else "%.2f" % x) for k, x in K_.l2_cost_items(br, 250).items())))
    rc, rs_ = len(sets["feasible_ceiling"]) / NY, len(sets["feasible_strict"]) / NY
    w("Feasible pace from the ledger: ceiling %.2f/yr, strict %.2f/yr, conservative %.2f/yr (all filled)." % (rc, rs_, cons_r))
    w("broker   P     E[cost]known  1.5x  +risk/delay  break-even$  rate    labour  with_labour  $100@ceil  $100@cons  $100@cons,50%fill  $100@cons+labour")
    for br in BROKERS:
        for pr in (v("l2_principal_strict"), v("l2_principal_stress")):
            c = K_.known_total(K_.l2_cost_items(br, pr))
            al = K_.l2_allowances(pr)
            risk = al["default / fraud / damage"] + al["cash opportunity cost"]
            d0 = 1.5 * c + risk
            w("%-9s %4.0f %10.2f %7.2f %10.2f %12.2f %7.2f%% %6.2f %10.2f%% %9.2f%% %9.2f%% %12.2f%% %18.2f%%"
              % (br, pr, c, 1.5 * c, risk, d0, 100 * d0 / pr, al["unpaid labour"], 100 * (d0 + al["unpaid labour"]) / pr,
                 100 * K_.required_rate(pr, c, risk, rc), 100 * K_.required_rate(pr, c, risk, cons_r),
                 100 * K_.required_rate(pr, c, risk, cons_r / 2),
                 100 * K_.required_rate(pr, c, risk + al["unpaid labour"], cons_r)))
    w("Stress: a broker charging $%.0f per voluntary action adds %.1f%% at P=250 and %.1f%% at P=833 to break-even (1.5x)."
      % (v("broker_reorg_fee_other"), 150 * v("broker_reorg_fee_other") / 250, 150 * v("broker_reorg_fee_other") / 833))
    w("Max tolerable unknown fee per event (Fidelity rights fee + any agent/ADS fee, before 1.5x):")
    for pr in (250.0, 833.0):
        c = K_.known_total(K_.l2_cost_items("Fidelity", pr))
        al = K_.l2_allowances(pr)
        risk = al["default / fraud / damage"] + al["cash opportunity cost"]
        w("  P=%.0f: " % pr + ", ".join("d=%d%% -> $%.2f" % (100 * d, K_.max_unknown_fee(d, pr, c, risk)) for d in (.02, .05, .10)) + "  (negative = cannot break even at that discount)")
    w("Max tolerable adverse selection, P=250, Schwab: " + ", ".join(
        "d=%d%% -> %.2f%%" % (100 * d, 100 * K_.max_adverse_selection(d, 250, K_.known_total(K_.l2_cost_items("Schwab", 250)),
                                                                     K_.l2_allowances(250)["cash opportunity cost"])) for d in (.02, .05, .10)))
    w("Max tolerable fixed annual cost netting $100 at the conservative pace, P=250, Schwab: " + ", ".join(
        "d=%d%% -> $%.0f" % (100 * d, K_.net_annual(d, cons_r, 250, K_.known_total(K_.l2_cost_items("Schwab", 250)),
                                                    K_.l2_allowances(250)["cash opportunity cost"]) - 100) for d in (.05, .10, .20)) + "  (negative = $100 not reached)")
    w("Minimum lot: odd lots of rights assumed. If a 100-right unit is required, feasibility needs (100 / rights per share) x subscription price <= $250; neither term is collected per event.")
    w("\nQuick check: $100 a year needs net 100/A per dollar deployed; A = filled events x principal.")
    for lab, A in (("L2 conservative", cons_r * 250), ("L2 ceiling", rc * 250), ("L1 one $1,000 lot x 13", 13000), ("L1 one $1,000 lot x 52", 52000)):
        w("  %-24s A=$%.0f  100/A=%.3f%%" % (lab, A, 100 * 100 / A))


def main():
    os.makedirs(OUT, exist_ok=True)
    buf = io.StringIO()
    report(lambda s: buf.write(s + "\n"))
    with open(os.path.join(OUT, "execution_output.txt"), "w") as f:
        f.write(buf.getvalue())
    suite = unittest.defaultTestLoader.discover(os.path.join(HERE, "tests"), pattern="test_execution.py")
    t = io.StringIO()
    res = unittest.TextTestRunner(stream=t, verbosity=2).run(suite)
    with open(os.path.join(OUT, "execution_tests.txt"), "w") as f:
        f.write(t.getvalue())
    print("wrote out/execution_output.txt; tests run=%d failures=%d errors=%d" % (res.testsRun, len(res.failures), len(res.errors)))
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
