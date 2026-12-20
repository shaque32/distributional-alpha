"""Who Can Afford to Wait? All report numbers come from this script.
Usage: python3 -I code/analysis.py <data_dir>"""
import csv, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matching import match

d = sys.argv[1]
cells = list(csv.DictReader(open(os.path.join(d, "credit_cells.csv"))))
print("== 1. Credit inputs, eligible vintages (A = BIS Bulletin Jun 2018 F3.1; B = Sep 2019 F3.1)")
endpoints = ["A_2014", "A_Q4_2017", "B_2015", "B_2018"]
n_cells = len(cells) * len(endpoints)
n_found = sum(1 for r in cells for e in endpoints if r[e] != "")
print(f"countries={len(cells)} groups high={sum(r['wp1876_group']=='high' for r in cells)} low={sum(r['wp1876_group']=='low' for r in cells)}")
print(f"endpoint cells required={n_cells} located_with_value={n_found}")
print(f"X inputs possible (16 countries x 2 origins)={len(cells)*2}")
for origin, (a, b) in {"autumn2018": ("A_2014", "A_Q4_2017"), "autumn2019": ("B_2015", "B_2018")}.items():
    rows = []
    for r in cells:
        X = float(r[b]) - float(r[a]) if r[a] and r[b] else None
        rows.append({"iso": r["iso"], "group": r["wp1876_group"], "X": X})
    pos = sum(1 for r in rows if r["X"] is not None and r["X"] > 0)
    neg = sum(1 for r in rows if r["X"] is not None and r["X"] < 0)
    zero = sum(1 for r in rows if r["X"] == 0)
    miss = sum(1 for r in rows if r["X"] is None)
    n, dist, pairs = match(rows)
    print(f"{origin}: positive={pos} contraction={neg} zero={zero} missing={miss} matched_pairs={n}")

print("\n== 2. Column convention check, earlier BIS F3.1 vintage (latest period Q4 2015; not used in any row)")
v = list(csv.DictReader(open(os.path.join(d, "bis_tables_f_q4_2015_vintage.csv"))))
print(f"rows where annual 2014 == Q4 2014: {sum(r['y2014']==r['q4_2014'] for r in v)} of {len(v)}")
lv = {r["iso"]: r for r in v}
for iso in ["AUS", "CAN"]:
    r = lv[iso]; ch = float(r["q4_2015"]) - float(r["y2012"])
    print(f"{iso}: end-2012 {r['y2012']} -> Q4 2015 {r['q4_2015']}, 3-yr change {ch:+.1f} pp, level gap shown below")
print(f"AUS minus CAN level at Q4 2015: {float(lv['AUS']['q4_2015'])-float(lv['CAN']['q4_2015']):.1f} pp")
print("Illustrative only (wrong vintage for any forecast origin): 3-yr change end-2012 to Q4 2015 by WP/18/76 group")
grp = {r["iso"]: r["wp1876_group"] for r in cells}
ill = [{"iso": r["iso"], "group": grp[r["iso"]], "X": round(float(r["q4_2015"]) - float(r["y2012"]), 1)} for r in v]
for g in ["high", "low"]:
    xs = sorted((x["X"], x["iso"]) for x in ill if x["group"] == g)
    posx = [x for x, _ in xs if x > 0]
    print(f"  {g}: " + ", ".join(f"{i} {x:+.1f}" for x, i in xs) + f" | positive n={len(posx)} range={(min(posx), max(posx)) if posx else None}")
hp = [x["X"] for x in ill if x["group"] == "high" and x["X"] > 0]; lp = [x["X"] for x in ill if x["group"] == "low" and x["X"] > 0]
lo_i, hi_i = max(min(hp), min(lp)), min(max(hp), max(lp))
inside = [x["iso"] for x in ill if x["X"] > 0 and lo_i <= x["X"] <= hi_i]
print(f"  intersection of positive ranges=[{lo_i:.1f},{hi_i:.1f}] economies inside={len(inside)} {inside}")
n, dist, pairs = match(ill)
print(f"  matching rule (|dX|<=1pp) on this illustrative vintage: pairs={n} total_abs_distance={dist:.1f} {pairs}")
unm = sorted(set(x['iso'] for x in ill) - {p for pr in pairs for p in pr})
print(f"  unmatched={unm}")
ten = [x['iso'] for x in ill if x['X'] >= 10]
print(f"  economies with X>=10: {ten}; high max={max(hp):.1f} low max={max(lp):.1f} -> cross-group ten-point comparison {'supported' if min(max(hp),max(lp))>=10 else 'unsupported (outside the other group range)'}")
print("  note: X differences carry up to +/-0.2 rounding error from one-decimal cells; JPN-FRA gap 1.0 sits on the tolerance edge")

print("\n== 3. Sign condition (THEORY.md): dK/dD|U = 0.24*(c_P*dP - c_R*dR)")
for s in [0.15, 0.20, 0.25]:
    ratio = (0.6 * (1 - s) / 0.6) / (s / 0.4) if False else ((1 - s) / 0.6) / (s / 0.4)
    print(f"  bottom-40% spending share {s:.2f}: c_R/c_P={ratio:.2f} -> amplification needs dP/dR > {ratio:.2f}")

print("\n== 4. Evaluation-year bound (referee rules)")
origins = [2018, 2019, 2020, 2021]; targets = [o + 1 for o in origins]
hold = math.ceil(0.3 * len(targets)); dev = targets[:len(targets) - hold]
print(f"eligible targets={targets} holdout={targets[-hold:]} development={dev} max dev country-years={16*len(dev)}")
print("training outcomes available at dev origins: autumn2018=0 (no eligible prior target), autumn2019=0 (2019 not yet released)")
print("per agents/referee.md s2 and s4: independent year-clusters max=3 (2019; 2020+2021 COVID; 2022) < 6 required for inference")
print("\n== 5. Findex 2017 D and U: cells located=0 of 48 (16 economies x poorest40/richest60/all)")
