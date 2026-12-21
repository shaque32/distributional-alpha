"""Counts, clusters and duration for L1, L2, tax certificates and non-traded REIT shares."""
import collections
import csv
import datetime as D
import os
import re

from execution_params import v
from execution_ledger import Ledger, LossBudget, Rejected, add_bdays, settle_date

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
YEARS_L2 = list(range(2001, 2019))


def years_to_1000(r):
    """max(0.5, 1000/r); r = distinct filled bets a year. r = 0 has no finite duration."""
    if r < 0:
        raise ValueError(r)
    return float("inf") if r == 0 else max(0.5, 1000.0 / r)


def load(name):
    with open(os.path.join(DATA, name), newline="") as f:
        return list(csv.DictReader(f))


def l2_events():
    out = []
    kept = [x for x in load("auditor_rights_events_audited.csv") if not x["excluded"]]
    for i, x in enumerate(kept):
        e = dict(x)
        e["id"] = "R%03d" % i
        e["expiry_d"] = D.date.fromisoformat(x["expiry"])
        e["filed_d"] = D.date.fromisoformat(x["filed"])
        e["entry"] = add_bdays(e["expiry_d"], -v("l2_entry_bdays_before_expiry"))
        sale = e["expiry_d"] + D.timedelta(days=v("l2_shares_days_after_expiry"))
        e["sale"] = add_bdays(sale - D.timedelta(days=1), 1)
        e["cash_back"] = settle_date(e["sale"])
        e["observable"] = add_bdays(e["filed_d"], 1) <= e["entry"]
        e["eligible"] = e["name"] not in v("l2_foreign_ads_names")
        out.append(e)
    return sorted(out, key=lambda e: (e["entry"], e["id"]))


def unique_decisions(events):
    seen = {}
    for e in events:
        seen.setdefault((e["cik"], e["expiry"]), e)
    return list(seen.values())


def run_l2_ledger(events, principal, capped=True, loss_fraction=1.0):
    """Every order assumed filled (fills are unknown; apply the sensitivity afterwards). Exit at cost: no price or
    return is used. Returns (funded ids, {id: reason}, ledger)."""
    led, bud = Ledger(), LossBudget()
    frac = v("l2_rights_fraction")
    queue, funded, refused = [], [], {}

    def drain(upto):
        for item in sorted(queue):
            date, order, pos, amt = item
            if date > upto:
                break
            queue.remove(item)
            if order == 0:
                led.pay_call(date, pos)
            else:
                led.sell(date, pos, amt)
                if capped:
                    bud.close(date.year, pos, 0.0)

    for e in events:
        drain(e["entry"])
        led.advance(e["entry"])
        cost, call = principal * frac, principal * (1 - frac)
        try:
            if capped:
                bud.open_position(e["entry"].year, e["id"], "L2", principal * loss_fraction)
            led.buy(e["entry"], e["id"], cost, funding_call=call)
        except Rejected as r:
            bud.open.pop(e["id"], None)
            refused[e["id"]] = str(r)
            continue
        funded.append(e["id"])
        queue.append((e["expiry_d"], 0, e["id"], call))
        queue.append((e["sale"], 1, e["id"], principal))
    drain(D.date(2100, 1, 1))
    return funded, refused, led


def window_clusters(events):
    """Connected components of overlapping [entry, cash_back] windows."""
    out, end = [], None
    for e in sorted(events, key=lambda e: e["entry"]):
        if end is None or e["entry"] > end:
            out.append([])
        out[-1].append(e)
        end = e["cash_back"] if len(out[-1]) == 1 else max(end, e["cash_back"])
    return out


def groupings(events):
    def by(f):
        g = collections.defaultdict(list)
        for e in events:
            g[f(e)].append(e)
        return list(g.values())
    return {"issuer": by(lambda e: e["cik"]), "sponsor family": by(lambda e: e["family"]),
            "sector (fund/operating)": by(lambda e: e["type"]),
            "expiry week": by(lambda e: e["expiry_d"].isocalendar()[:2]),
            "overlapping holding windows": window_clusters(events)}


def cluster_table(events, nyears):
    rows = []
    for name, gs in groupings(events).items():
        big = max(map(len, gs), default=0)
        rest = len(events) - big
        rows.append(dict(grouping=name, clusters=len(gs), largest=big, events_after_drop=rest,
                         years_events_after_drop=years_to_1000(rest / nyears),
                         years_clusters=years_to_1000(len(gs) / nyears),
                         years_clusters_after_drop=years_to_1000(max(0, len(gs) - 1) / nyears)))
    return rows


def l2_funnel():
    ev = l2_events()
    uniq = unique_decisions(ev)
    obs = [e for e in uniq if e["observable"]]
    elig = [e for e in obs if e["eligible"]]
    strict, _, led1 = run_l2_ledger(elig, v("l2_principal_strict"), capped=True, loss_fraction=1.0)
    stress, _, _ = run_l2_ledger(elig, v("l2_principal_stress"), capped=True, loss_fraction=0.30)
    ceil, _, _ = run_l2_ledger(obs, v("l2_principal_strict"), capped=False)
    sets = {"raw": ev, "unique": uniq, "observable": obs, "eligible_cons": elig,
            "feasible_ceiling": [e for e in obs if e["id"] in set(ceil)],
            "feasible_strict": [e for e in elig if e["id"] in set(strict)],
            "feasible_stress": [e for e in elig if e["id"] in set(stress)]}
    by_year = {k: collections.Counter(int(e["year"]) for e in s) for k, s in sets.items()}
    return sets, by_year, led1


def l1_lots(strike, cash=None):
    """Whole packages one Friday that the cash covers (package cost <= strike x 100)."""
    cash = v("cash") if cash is None else cash
    return int(cash // (strike * v("contract_shares")))


def l1_max_strike(cash=None):
    cash = v("cash") if cash is None else cash
    return cash / v("contract_shares")


def l1_scenarios():
    f = v("weeklies_per_year")
    ceiling = [dict(strike=k, lots_per_friday=l1_lots(k), bets=f * l1_lots(k),
                    years_uncl=years_to_1000(f * l1_lots(k)), clusters=f, years_friday=years_to_1000(f),
                    after_drop=(f - 1) * l1_lots(k), years_after_drop=years_to_1000((f - 1) * l1_lots(k)))
               for k in v("illustrative_strikes")]
    cons = [dict(fill=q, r=f * q, years=years_to_1000(f * q), r_monthly=v("monthlies_per_year") * q,
                 years_monthly=years_to_1000(v("monthlies_per_year") * q)) for q in v("fill_sensitivity")]
    return ceiling, cons


def reit_summary():
    rows = load("secondary_tpto_nonlisted_reit.csv")
    norm = lambda s: re.sub(r"\b(INC|CORP|CO)\b|[.,]", "", s.upper()).strip()
    by_year = {}
    for r in rows:
        y = int(r["file_date"][:4])
        by_year.setdefault(y, []).append(norm(r["subject"]))
    table = {y: (len(s), len(set(s))) for y, s in sorted(by_year.items())}
    issuers = collections.Counter(norm(r["subject"]) for r in rows)
    y1018 = [y for y in table if 2010 <= y <= 2018]
    f = sum(table[y][0] for y in y1018) / 9.0
    iy = sum(table[y][1] for y in y1018) / 9.0
    top = collections.Counter(norm(r["subject"]) for r in rows if 2010 <= int(r["file_date"][:4]) <= 2018).most_common(1)[0]
    return dict(drop_1018=top[1] / 9.0, raw=len(rows), by_year=table, issuers=len(issuers), largest=issuers.most_common(1)[0],
                filings_per_year=f, issuer_years_per_year=iy)


def credit_summary():
    n, c, big = v("credit_auctions_per_year"), v("credit_state_deadlines"), v("credit_largest_cluster")
    return dict(ceiling=n, years_ceiling=years_to_1000(n), clustered=c, years_clustered=years_to_1000(c),
                after_drop=n - big, years_after_drop=years_to_1000(n - big),
                years_after_drop_clustered=years_to_1000(c - 1),
                conservative=v("credit_cash_short_seller_bets"),
                years_conservative=years_to_1000(v("credit_cash_short_seller_bets")))
