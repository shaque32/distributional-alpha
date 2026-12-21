"""Every number in the report comes from this script. Inputs: data/wage_panel.csv and verified SEC/BLS cells below."""
import sys, math, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from events import build_event
from wage_panel import RELEASE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = pd.read_csv(os.path.join(ROOT, "data", "wage_panel.csv"), dtype={"NAICS": str}, parse_dates=["AVAILABLE_ET"])
pr = lambda *a: print(*a)

pr("== 1. Source cells and four gap calculations (all-occupations row, hourly, national 4-digit industry files)")
for naics in ["722500", "623100"]:
    for v in [2018, 2019]:
        r = p[(p.NAICS == naics) & (p.VINTAGE == v)].iloc[0]
        pr(f"{naics} {r.NAICS_TITLE[:38]:38s} May {v}: P10={r.P10:.2f} P50={r.P50:.2f} D=ln({r.P50:.2f}/{r.P10:.2f})={r.D:.4f} "
           f"emp={int(r.TOT_EMP):,} file={r.SRC_FILE} available={r.AVAILABLE_ET}")
r = p[(p.NAICS == "722500") & (p.VINTAGE == 2019)].iloc[0]
pr("Cross-check vs prompt page (722500 May 2019): emp 10,816,680 median 11.42 ->", int(r.TOT_EMP), r.P50)

pr("\n== 2. Eligibility example: as-of 2020-02-14 (before 2020-03-31 10:00 ET release)")
from wage_panel import eligible_vintage
e = eligible_vintage(p, "722500", "2020-02-14 12:00")
pr(f"eligible vintage on 2020-02-14 = May {int(e.VINTAGE)} (released {e.AVAILABLE_ET}); May 2019 not eligible until 2020-03-31 10:00 ET")

pr("\n== 3. Four consecutive comparable releases, restaurants 722500")
s = p[p.NAICS == "722500"].set_index("VINTAGE")
for reg, (a, b, c, t) in {"strict 2012-15": (2012, 2013, 2014, 2015), "strict 2017-20": (2017, 2018, 2019, 2020),
                           "crosses NAICS-2017 break": (2016, 2017, 2018, 2019)}.items():
    g = s.D[t] - np.mean([s.D[a], s.D[b], s.D[c]])
    pr(f"{reg}: D{t}={s.D[t]:.4f} minus mean(D{a},D{b},D{c})={np.mean([s.D[a], s.D[b], s.D[c]]):.4f} -> G={g:.4f}; first usable {RELEASE[t]} 10:00 ET")

pr("\n== 4. Coverage of G by vintage")
for col in ["G_STRICT", "G_LENIENT"]:
    c = p[p[col].notna()].groupby("VINTAGE").size()
    pr(col, c.to_dict(), "| industry-vintage cells:", int(c.sum()), "| distinct release dates:", len(c))
pr("industries per vintage (all rows):", p.groupby("VINTAGE").size().to_dict())

pr("\n== 5. Within-industry variation of D (balanced panels inside each strict regime)")
piv = p.pivot_table(index="NAICS", columns="VINTAGE", values="D")
for reg in [[2012, 2013, 2014, 2015, 2016], [2017, 2018, 2019, 2020]]:
    b = piv[reg].dropna(); tot = b.stack().var(ddof=0)
    w = b.sub(b.mean(axis=1), axis=0); w = w.sub(w.mean(axis=0), axis=1)
    pr(f"{reg[0]}-{reg[-1]}: n={len(b)} share of var(D) within industry net of year = {w.stack().var(ddof=0)/tot:.4f}; "
       f"sd within = {w.stack().std(ddof=0):.4f}; sd of industry means = {b.mean(axis=1).std():.4f}")
for col in ["G_STRICT", "G_LENIENT"]:
    pr(col, "sd by vintage", p.groupby("VINTAGE")[col].std().dropna().round(4).to_dict())

pr("\n== 6. Usable trading spans (G eligible from release to next release, capped at 2024-01-01)")
def span(vs):
    tot = 0.0; parts = []
    for v in vs:
        a = pd.Timestamp(RELEASE[v]); b = pd.Timestamp(RELEASE[v + 1]) if v + 1 in RELEASE else pd.Timestamp("2024-01-01")
        tot += (b - a).days / 365.25; parts.append(f"{a.date()}..{b.date()}")
    return tot, parts
for name, vs in {"strict": [2015, 2016, 2020], "lenient": list(range(2015, 2023))}.items():
    t, parts = span(vs)
    pr(f"{name}: {t:.2f} years; development (70%) {0.7*t:.2f}; holdout (30%) {0.3*t:.2f}; windows {parts}")

pr("\n== 7. Panel overlap: each vintage pools 6 semiannual panels over 3 years; adjacent vintages share 4 of 6.")
pr("new sample share per vintage = 2/6 =", round(2/6, 4))

pr("\n== 8. BLS weekly earnings arithmetic check (Table 5, full-time W&S 16+, Q2)")
q18, q19 = dict(p10=426, p50=876, p90=2112), dict(p10=454, p50=908, p90=2270)
for k in ["p10", "p50", "p90"]:
    pr(f"{k}: {q18[k]} -> {q19[k]}  growth {q19[k]/q18[k]-1:.4%}")
pr(f"50/10: {q18['p50']/q18['p10']:.4f} -> {q19['p50']/q19['p10']:.4f}; 90/10: {q18['p90']/q18['p10']:.4f} -> {q19['p90']/q19['p10']:.4f}")

pr("\n== 9. Traced events (EDGAR acceptance times are Eastern)")
evs = [
    dict(issuer="Target Corp (CIK 27419) Q2 2021", cik=27419, naics="452000", accepted_et="2021-08-18 06:49:00",
         oi_cur=2467, oi_prev=2300, rev_prev=22975),
    dict(issuer="Ensign Group (CIK 1125376) Q2 2021", cik=1125376, naics="623100", accepted_et="2021-07-28 16:11:20",
         oi_cur=64854, oi_prev=55434, rev_prev=584699),
    dict(issuer="Target Corp (CIK 27419) Q1 2019", cik=27419, naics="452000", accepted_et="2019-05-22 06:49:21",
         oi_cur=1135, oi_prev=1041, rev_prev=16781),
    dict(issuer="Darden Restaurants (CIK 940944) Q1 FY2017", cik=940944, naics="722500", accepted_et="2016-09-20 07:00:00",
         oi_cur=161.3, oi_prev=134.2, rev_prev=1687.0,
         exclusions=["release timestamp unresolved (8-K not located; 07:00 is a placeholder, not evidence)",
                     "prior-year figure taken from 10-Q 'as reclassified', not the original disclosure"]),
]
rows = [build_event(e, p) for e in evs]
ev = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
pr(ev.drop(columns=["reasons"]).to_string())
for r in rows: pr(r["issuer"], "->", r["status"], "|", r["reasons"])

pr("\n== 10. Account arithmetic")
sessions, hold = 250, 20
for pos in [12, 200]:
    conc = pos * hold / sessions
    pr(f"{pos} positions/yr x {hold} sessions / {sessions} = {conc:.2f} open on average; $250 / {math.ceil(conc)} = ${250/math.ceil(conc):.2f} each")
pr("years to 1,000 raw positions at 200/yr:", 1000 / 200)
pr("illustration: 12 x $250 x 2% =", 12 * 250 * 0.02)
for vol in [0.06, 0.08, 0.10]:
    for n in [200, 1000]:
        mde = 2.0 * vol / math.sqrt(n)
        pr(f"MDE at t=2, 20-session sd {vol:.0%}, N={n} independent paired diffs: {mde:.4%} per position = ${mde*15.625:.3f} per $15.63 position; "
           f"x200 positions/yr = ${mde*15.625*200:.2f}/yr")
pr("break-even stressed cost for a forecast edge e: 1.5 x RT cost < e  ->  RT cost < e/1.5; e=0.50% -> ", round(0.005/1.5*1e4, 1), "bp")
pr("independent G clusters available: strict 3 release dates, lenient 8; at 1 release/yr, 1,000 independent wage updates would take 1,000 years at the national release level")

pr("\n== 11. Referee diagnostics: minimum-wage proximity and what G is made of (strict regime)")
for v in [2012, 2015, 2016, 2020]:
    s = p[p.VINTAGE == v]
    pr(f"{v}: industries with P10 <= $8.25: {int((s.P10 <= 8.25).sum())} of {len(s)}; P10 <= $9.25: {int((s.P10 <= 9.25).sum())}")
piv10 = p.pivot_table(index="NAICS", columns="VINTAGE", values="P10"); piv50 = p.pivot_table(index="NAICS", columns="VINTAGE", values="P50")
g = p[p.G_STRICT.notna()][["NAICS", "VINTAGE", "G_STRICT", "W"]].copy()
dev = lambda r, pv: np.log(pv.loc[r.NAICS, r.VINTAGE]) - np.mean(np.log(pv.loc[r.NAICS, [r.VINTAGE - 1, r.VINTAGE - 2, r.VINTAGE - 3]]))
g["dl10"] = g.apply(lambda r: dev(r, piv10), axis=1); g["dl50"] = g.apply(lambda r: dev(r, piv50), axis=1)
pr(f"var(G)={g.G_STRICT.var():.6f} = var(dl50) {g.dl50.var():.6f} + var(dl10) {g.dl10.var():.6f} - 2cov {2*g.dl50.cov(g.dl10):.6f}")
pr(f"corr(G, dlnP10)={g.G_STRICT.corr(g.dl10):.3f}; corr(G, dlnP50)={g.G_STRICT.corr(g.dl50):.3f}; corr(G, W) pooled={g.G_STRICT.corr(g.W):.3f}")
for v in [2015, 2016, 2020]:
    s = g[g.VINTAGE == v]; pr(f"{v}: corr(G, W)={s.G_STRICT.corr(s.W):.3f}")
