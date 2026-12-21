"""Director count and hurdle for blank-check redemptions, plus the cross-candidate table. Standard library, no prices.
Rerun: python3 -I director_count.py   Reads data/director_spac_events.csv (built by director_spac.py)."""
import csv, datetime as D, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "..", "data")
FIRST, LAST = 2011, 2018            # before 2011 the proxies opened tie conversion to a vote against by a record-date holder
NOT_SPAC = {"0001193125-16-436189"}  # Vivint Solar merger proxy: "trust account" is boilerplate only
NOT_SHARES = ("CHESAPEAKE", "CONVERGEONE", "STREAM GLOBAL", "NAVIOS")   # operating issuers or warrant offers

def years(r): return float("inf") if r <= 0 else max(0.5, 1000 / r)
def parse(s):
    try: return D.datetime.strptime(s.replace(",", ""), "%B %d %Y").date()
    except ValueError: return None

def load():
    out = []
    for r in csv.DictReader(open(os.path.join(DATA, "director_spac_events.csv"))):
        f = D.date.fromisoformat(r["file_date"]); tender = r["form"] == "SC TO-I"
        if not FIRST <= f.year <= LAST or r["accession"] in NOT_SPAC: continue
        if tender and r["name"].upper().startswith(NOT_SHARES): continue
        if not tender and (r["form"].startswith("SC TO") or r["public_share_rights"] != "1"): continue
        d = parse(r["deadline_text"]) if not tender else None
        if d is None or not 0 <= (d - f).days <= 120: d = f + D.timedelta(28)   # date not parsed: 28 days assumed
        out.append(dict(cik=r["cik"], name=r["name"], filed=f, deadline=d, kind="tender" if tender else "proxy"))
    return out

def vote_free(ev):
    """Drop offers whose proxy makes redemption depend on casting a vote: a buyer after the record date has no vote."""
    bad = {(r["file_date"], r["name"]) for r in csv.DictReader(open(os.path.join(DATA, "director_spac_vote_required.csv")))}
    return [e for e in ev if (str(e["filed"]), e["name"]) not in bad]

def events(rows):
    """One bet = one issuer and one deadline. Filings within 45 days for one issuer, or two companies with one meeting
    date and one filing date (joint proxy), are one decision."""
    ev = []
    for r in sorted(rows, key=lambda r: (r["filed"], r["cik"])):
        same = [e for e in ev if (e["cik"] == r["cik"] and (r["filed"] - e["filed"]).days <= 45)
                or (e["filed"] == r["filed"] and e["deadline"] == r["deadline"] and e["kind"] == r["kind"] == "proxy"
                    and {e["name"][:3], r["name"][:3]} == {"RLJ", "IMA"})]
        if not same: ev.append(r)
    return ev

def serial(ev, before=10, after=21):
    """One position at a time: buy `before` days ahead of the deadline, cash back `after` days later."""
    free, n = D.date.min, 0
    for e in sorted(ev, key=lambda e: e["deadline"]):
        start = max(e["filed"] + D.timedelta(1), e["deadline"] - D.timedelta(before))
        if start >= free: n += 1; free = e["deadline"] + D.timedelta(after)
    return n

def breakeven(principal, fee, bets, target=0.0, days=31, opp=0.04, spread=0.005, mult=1.5):
    """Required gross discount as a fraction of principal. Spread is an assumption; adverse selection is not priced."""
    return mult * (fee / principal + spread) + opp * days / 365 + (target / bets / principal if target else 0)

def main():
    n = LAST - FIRST + 1; rows = load(); ev = events(rows); proxy = events([r for r in rows if r["kind"] == "proxy"])
    print(f"Blank-check redemptions {FIRST}-{LAST}: {len(rows)} filings, {len(ev)} issuer-deadlines ({len(proxy)} from pattern-screened proxies)")
    print("by year", {y: sum(e["filed"].year == y for e in ev) for y in range(FIRST, LAST + 1)})
    iss = {}
    for e in ev: iss.setdefault(e["cik"], []).append(e)
    big = max(iss.values(), key=len); q = {(e["deadline"].year, (e["deadline"].month - 1) // 3) for e in ev}
    for lab, k in (("ceiling: every deadline filled", len(ev)), ("proxy events only", len(proxy)), ("less the largest issuer (%s, %d)" % (big[0]["name"], len(big)), len(ev) - len(big)),
                   ("no vote needed (a late buyer clearly qualifies)", len(vote_free(ev))), ("one per issuer", len(iss)), ("one position at a time", serial(ev)), ("no vote needed, one at a time", serial(vote_free(ev))),
                   ("one per calendar quarter", len(q)), ("one at a time, 50% fills", serial(ev) / 2)):
        print(f"  {lab:58s} {k:6.1f}  {k/n:5.2f}/yr  {years(k/n):6.0f} years")
    r = serial(ev) / n
    print(f"Required gross discount at {r:.2f} bets a year (fee per redemption request; 0.5% round-trip spread assumed)")
    for lab, fee in (("IBKR $100", 100), ("no broker or agent fee", 0)):
        for p in (250, 3500):
            print(f"  {lab:24s} principal ${p:5d}: break-even {breakeven(p, fee, r):7.2%}   for $100 a year {breakeven(p, fee, r, 100):7.2%}")
if __name__ == "__main__": main()
