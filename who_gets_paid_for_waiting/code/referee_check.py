#!/usr/bin/env python3
"""Independent referee recount. Standard library; imports nothing from the other scripts. No prices or outcomes:
strikes and principals are round illustrative numbers. Run: python3 -I code/referee_check.py > out/referee_output.txt"""
import csv, datetime as D, os, re
from collections import Counter, defaultdict
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
rd = lambda n: list(csv.DictReader(open(os.path.join(DATA, n), newline="")))
yrs = lambda r: float("inf") if r <= 0 else max(.5, 1000 / r)
iso = D.date.fromisoformat
N = 18.0

def nth(y, m, wd, n):
    d = D.date(y, m, 1); return d + D.timedelta((wd - d.weekday()) % 7 + 7 * (n - 1))
GOODFRI = {iso(s) for s in "2001-04-13 2002-03-29 2003-04-18 2004-04-09 2005-03-25 2006-04-14 2007-04-06 2008-03-21 2009-04-10 2010-04-02 2011-04-22 2012-04-06 2013-03-29 2014-04-18 2015-04-03 2016-03-25 2017-04-14 2018-03-30".split()}
ONEOFF = {iso(s) for s in "2001-09-11 2001-09-12 2001-09-13 2001-09-14 2004-06-11 2007-01-02 2012-10-29 2012-10-30 2018-12-05".split()}
def hol(d):
    y = d.year
    fixed = [D.date(y, 1, 1), D.date(y, 7, 4), D.date(y, 11, 11), D.date(y, 12, 25)]
    fixed = [f + D.timedelta({5: -1, 6: 1}.get(f.weekday(), 0)) for f in fixed]
    lastmay = max(D.date(y, 5, 31) - D.timedelta(i) for i in range(7) if (D.date(y, 5, 31) - D.timedelta(i)).weekday() == 0)
    fl = [nth(y, 1, 0, 3), nth(y, 2, 0, 3), lastmay, nth(y, 9, 0, 1), nth(y, 10, 0, 2), nth(y, 11, 3, 4)]
    return d in fixed or d in fl or d in GOODFRI or d in ONEOFF
def bd(d, n):
    s = 1 if n >= 0 else -1
    while n:
        d += D.timedelta(s)
        if d.weekday() < 5 and not hol(d): n -= s
    return d
def onbd(d): return bd(d - D.timedelta(1), 1)

print("== A. Rights list ==")
allr = rd("auditor_rights_events_audited.csv"); keep = [r for r in allr if not r["excluded"]]
print("rows", len(allr), "excluded", len(allr) - len(keep), "kept", len(keep), "per yr %.2f" % (len(keep) / N), "years %.0f" % yrs(len(keep) / N))
print("fund/operating", Counter(r["type"] for r in keep)); print("duplicate accession or (cik,expiry):", len(keep) - len({r["accession"] for r in keep}), len(keep) - len({(r["cik"], r["expiry"]) for r in keep}))
bad = [r["row"] for r in keep if not (iso(r["filed"]) < iso(r["expiry"]))]; print("rows with filing on/after expiry:", bad)
fam = Counter(r["family"] for r in keep); print("families", len(fam), fam.most_common(4))

def serial(rows, hold=14, entry=3, lag=0):
    """One position at a time: entry `entry` business days before expiry; released at the sale, first business day `hold` days after expiry (+lag business days)."""
    rel, out = D.date.min, []
    for r in sorted(rows, key=lambda r: (bd(iso(r["expiry"]), -entry), int(r["row"]))):
        e = bd(iso(r["expiry"]), -entry)
        if e >= rel:
            out.append(r); rel = bd(onbd(iso(r["expiry"]) + D.timedelta(hold)), lag)
    return out
FOR5 = {"43", "102", "119", "128", "147"}; FOR6 = FOR5 | {"106"}
us5 = [r for r in keep if r["row"] not in FOR5]; us6 = [r for r in keep if r["row"] not in FOR6]
print("foreign rows removed by the analyst 5 ->", len(us5), "; United Breweries (row 106, Chilean ADS) was left in ->", len(us6))
def show(lab, rows): print("  %-68s %4d  %.2f/yr  %5.0f yrs" % (lab, len(rows), len(rows) / N, yrs(len(rows) / N)))
s = serial(us5); show("one at a time, $250 whole-loss (analyst 'strict')", s)
f0 = Counter(r["family"] for r in s).most_common(1)[0]
show("  less its largest family, no refill (analyst method, %s %d)" % f0, [r for r in s if r["family"] != f0[0]])
show("  family dropped first, ledger rerun (correct order)", serial([r for r in us5 if r["family"] != "Gabelli"]))
show("  as above, row 106 also out", serial([r for r in us6 if r["family"] != "Gabelli"]))
show("slower: cash back 30 days after expiry", serial(us6, hold=30)); show("slower: 45 days", serial(us6, hold=45))
show("slower 30 days, Gabelli out", serial([r for r in us6 if r["family"] != "Gabelli"], hold=30))
# transitive clusters: same family in the same calendar year, or overlapping windows
def comps(rows, link):
    p = list(range(len(rows)))
    def find(i):
        while p[i] != i: i = p[i]
        return i
    for i in range(len(rows)):
        for j in range(i):
            if link(rows[i], rows[j]): p[find(i)] = find(j)
    return Counter(find(i) for i in range(len(rows)))
win = lambda r: (bd(iso(r["expiry"]), -3), iso(r["expiry"]) + D.timedelta(14))
W = {r["row"]: win(r) for r in keep}
ov = lambda a, b: W[a["row"]][0] <= W[b["row"]][1] and W[b["row"]][0] <= W[a["row"]][1]
c1 = comps(keep, ov); c2 = comps(keep, lambda a, b: ov(a, b) or (a["family"] == b["family"] and a["year"] == b["year"]))
qtr = {(r["year"], (int(r["expiry"][5:7]) - 1) // 3) for r in keep}
for l, n, big in (("overlapping windows", len(c1), max(c1.values())), ("overlap or same family-year", len(c2), max(c2.values())), ("calendar quarter", len(qtr), 0)):
    print("  cluster: %-30s %3d clusters, largest %d, %.1f/yr, %.0f yrs" % (l, n, big, n / N, yrs(n / N)))
base = len(serial([r for r in us6 if r["family"] != "Gabelli"])) / N
for q in (1, .5, .25, .1): print("  fills %3d%% on %.2f/yr: %.2f/yr, %.0f yrs" % (q * 100, base, base * q, yrs(base * q)))

print("  entry date: 3 business days before expiry settles T+3 on expiry day itself, after IBKR's noon-the-day-before election deadline")
for e in (4, 5): show("entry %d business days before expiry, US only" % e, serial(us6, entry=e))
noobs = [r["row"] for r in keep if bd(iso(r["filed"]), 1) > bd(iso(r["expiry"]), -5)]; print("  not observable one day before a 5-day entry: rows", noobs)

print("\n== B. The $250 yearly loss budget after a loss ==")
print("A fixed $250 stake is refused for the rest of the year once ANY loss is booked (remaining < 250). The analyst's ledger closes every trade at zero loss.")
by = Counter(r["expiry"][:4] for r in s)
for p in (0, .1, .3, .5): 
    n = sum(sum((1 - p) ** i for i in range(k)) for k in by.values()) / N
    print("  chance a bet loses %3d%%: %.2f funded a year, %.0f yrs" % (p * 100, n, yrs(n)))

print("\n== C. Rights hurdle ==")
def l2(P, r, half=.0025, slip=.0025, days=21, opp=.04, comm=0., fee=0., lab=0., mult=1.5, loss=0.):
    ex = P * (half + slip) + P * 20.6e-6 + P / 10 * .000195 + comm + fee
    be = mult * ex + P * opp * days / 365 + lab + loss * P
    return be, be / P, (be + 100 / r) / P
for lab, k in (("base Schwab", {}), ("wide spread 1% + 1%", dict(half=.01, slip=.01)), ("45 days", dict(days=45)), ("labour $20", dict(lab=20.)), ("$38 voluntary fee", dict(fee=38.)), ("wide, 45 d, 1% expected adverse loss", dict(half=.01, slip=.01, days=45, loss=.01))):
    b = l2(250, 78 / N, **k); print("  %-38s break-even $%.2f = %.2f%%; for $100 at 4.33/yr %.2f%%" % (lab, b[0], 100 * b[1], 100 * b[2]))
A = 250 * 78 / N; print("  A = $%.0f a year; 100/A = %.2f%%" % (A, 1e4 / A))
print("  mean capital in use: %.0f x 26 days/365 = $%.0f of $3,500" % (A, A * 26 / 365))

print("\n== D. Options hurdle, one 100-share lot ==")
def l1(K, r, comm=.65, orf=.04, slip=.01, pm=.005, gap=.2, pb=.05, bl=.05, days=1, adv=0., mult=1.5):
    P = 100 * K; ex = comm + orf + P * 20.6e-6 + 100 * .000195 + 100 * slip
    be = mult * ex + pm * gap * P + pb * bl * 100 + P * .04 * days / 365 + adv * P
    return be, be / P, (be + 100 / r) / P, (be + 100 / r) / 100
for K in (5, 10, 35):
    for lab, r, k in (("base, 52 lots", 52, {}), ("25% fills, 13 lots", 13, {}), ("13 lots, T+3 over weekend, 2c slip, 2% missed x 40% gap", 13, dict(days=5, slip=.02, pm=.02, gap=.4)), ("  same + 0.5% adverse selection", 13, dict(days=5, slip=.02, pm=.02, gap=.4, adv=.005))):
        b = l1(K, r, **k); print("  K=%2d %-56s BE $%.2f (%.2f%%), $100 needs %.2f%% = %.1f c/share" % (K, lab, b[0], 100 * b[1], 100 * b[2], 100 * b[3]))
print("  one quoted tick of 5c = $5.00 a lot; at K=10 base break-even is %.1f c, so the edge must be at least one nickel tick" % l1(10, 52)[0])
print("  Max loss: put-only = premium; missed exercise = stock + put (illustrative 9.00 + 0.95 = $995 + fees), above $250 and $500")
for r in (52, 26, 13, 5.2): print("  %4.1f Fridays a year -> %.0f yrs" % (r, yrs(r)))

print("\n== E. Clocks rebuilt ==")
def clock(n, exp, conf): print("  %s: last market sale %s, expiry %s, last buy that settles T+3 by the day before expiry %s, confirmation %s (%d days)" % (n, bd(iso(exp), -1), exp, bd(iso(exp), -4), conf, (iso(conf) - iso(exp)).days))
clock("Gabelli Equity 2001", "2001-02-07", "2001-02-21"); clock("Harris & Harris 2002", "2002-07-26", "2002-08-05")
for a, b in (("2001-01-10", "Gabelli first trade (record date - 3 bd)"),): print("  ", b, bd(iso(a), -3))
print("   'within ten Business Days' after 2001-02-07 =", bd(iso("2001-02-07"), 10), "; after 2002-07-26 =", bd(iso("2002-07-26"), 10))
for x in ("2013-03-22", "2013-03-28"): print("  option expiry %s (%s): stock and strike settle T+3 = %s" % (x, iso(x).strftime("%a"), bd(iso(x), 3)))

print("\n== F. REIT tender filings ==")
R = rd("secondary_tpto_nonlisted_reit.csv"); nm = lambda x: re.sub(r"\b(INC|CORP|CO)\b|[.,]", "", x.upper()).strip()
M = [r for r in R if "2010" <= r["file_date"][:4] <= "2018"]
print("  filings", len(R), "issuers", len({nm(r["subject"]) for r in R}), "| 2010-18:", len(M), "%.1f/yr" % (len(M) / 9), "issuer-years", len({(nm(r["subject"]), r["file_date"][:4]) for r in M}), "distinct filing dates", len({r["file_date"] for r in M}))
print("  max file date", max(r["file_date"] for r in R), "(seal starts 2019-03-29)")
print("\n== G. Tax certificates ==\n  67+15+99 = 181 (inputs unsourced); years %.1f; 3 state windows %.0f" % (yrs(181), yrs(3)))
print("\n== H. Blank-check share redemptions (route not in any memo; keyword list, not reviewed row by row) ==")
S = [r for r in rd("referee_spac_filings.csv") if r["year"] < "2019"]
nar = [r for r in S if "6770" in r["current_sic"]]; mid = [r for r in S if "6770" in r["current_sic"] or "ACQUISITION" in r["name"].upper()]
for l, x in (("still coded blank check", nar), ("coded blank check or named Acquisition", mid), ("all hits", S)): print("  %-40s %3d company-years 2005-18, %.1f/yr, %.0f yrs" % (l, len(x), len(x) / 14, yrs(len(x) / 14)))
