#!/usr/bin/env python3
"""Outcome-blind design diagnostics for the economist review.

Reads ONLY input-side files (never acct/labels.csv, never Y or R_q2):
  acct/origins.csv (input columns), macro/vintage_D.csv, customer/GROUP_{A,B}/assignments.csv,
  customer/GROUP_A/ce_weights.csv, raw/ce/cu-income-quintiles-before-taxes-2010.xlsx (via q.txt text copy).
Run from /home/user/wgs:  python3 -I review/economist/code/design.py [merged_assignments.csv] > review/economist/design_out.txt
All numbers quoted in ECONOMIST.md come from this output.
"""
import re
import sys
import numpy as np
import pandas as pd

ROOT = "/home/user/wgs"
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)


def sec(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


# ---------------------------------------------------------------- inputs
ocols = ["cik", "name", "fp", "period", "filed", "T", "g0", "g1", "size", "m", "dm", "input_status"]
o = pd.read_csv(f"{ROOT}/acct/origins.csv", usecols=ocols, dtype={"cik": str})
assert not any(c in o.columns for c in ("Y", "R_q2", "label_status")), "outcome column present"
o = o[o.input_status == "eligible"].copy()
o["T"] = pd.to_datetime(o["T"])
o["period"] = pd.to_datetime(o["period"])

v = pd.read_csv(f"{ROOT}/macro/vintage_D.csv")
v["release_date"] = pd.to_datetime(v["release_date"])
v["public"] = pd.to_datetime(v["values_public_from"], errors="coerce")
# PROTOCOL 7.1: the 2017-02-02 release is public from 2017-02-08 (strict reading)
v.loc[v.release_date == "2017-02-02", "public"] = pd.Timestamp("2017-02-08")
v["usable_b"] = v["usable"].astype(str).str.lower().isin(["yes", "true", "1"])
v = v.sort_values("release_date").reset_index(drop=True)
v["P"] = 100 * np.log1p(v["p"])
v["W"] = 100 * np.log1p(v["w"])
CTRL = ["ln_output_per_hour", "ln_employee_hours", "ln_real_hourly_comp", "ln_deflator"]

w = pd.read_csv(f"{ROOT}/customer/GROUP_A/ce_weights.csv")
w["q5"] = np.nan

# optional argument: a merged assignments file (e.g. customer/assignments_final.csv after pass 2);
# default = union of the two first-pass group files
if len(sys.argv) > 1:
    a = pd.read_csv(sys.argv[1], dtype={"cik": str})
else:
    a = pd.concat([pd.read_csv(f"{ROOT}/customer/GROUP_{g}/assignments.csv", dtype={"cik": str}).assign(grp=g)
                   for g in "AB"], ignore_index=True)
a["filed"] = pd.to_datetime(a["filed"])
a = a.sort_values(["cik", "filed"])

# ---------------------------------------------------------------- CE table facts (income sources by quintile)
sec("1. CE 2010 Table 55: who are the bottom two quintiles? (raw/ce/q.txt)")
txt = open(f"{ROOT}/raw/ce/q.txt", encoding="utf-8", errors="replace").read().splitlines()


def row(label_regex, nth=0):
    hits = [l for l in txt if re.search(label_regex, l)]
    l = hits[nth]
    nums = re.findall(r"-?\$?[\d,]*\.?\d+", l.split("...")[-1] if "..." in l else l)
    vals = [float(x.replace("$", "").replace(",", "")) for x in nums]
    return vals[-6:], l.strip()


def joined_row(first_regex):
    # for rows whose label wraps onto a second line: numbers are on the line after the match
    for i, l in enumerate(txt):
        if re.search(first_regex, l):
            l2 = txt[i + 1]
            nums = re.findall(r"-?[\d,]*\.?\d+", l2.split("...")[-1])
            return [float(x.replace(",", "")) for x in nums][-6:], (l.strip() + " " + l2.strip())
    raise KeyError(first_regex)


agg_exp, _ = row(r"^Annual aggregate expenditures")
money, _ = row(r"^ Money income before taxes")
wages, _ = row(r"^  Wages and salaries")
selfe, _ = row(r"^  Self-employment income")
ssret, _ = row(r"^  Social Security, private and government retirement")
prop, _ = joined_row(r"^  Interest, dividends, rental income, other property")
uiwc, _ = joined_row(r"^  Unemployment and workers")
pa, _ = joined_row(r"^  Public assistance, supplemental security income, food")
inc_bt, _ = row(r"^ Income before taxes \.")
earners, _ = row(r"^  Earners \.")
p65, _ = row(r"^  Persons 65 and older")
age, _ = row(r"^ Age of reference person")
ncu, _ = row(r"^Number of consumer units")
names = ["aggregate", "Q1", "Q2", "Q3", "Q4", "Q5"]
print("row values (aggregate $m, then quintile shares % unless noted)")
for lab, r in [("aggregate expenditures", agg_exp), ("money income before taxes", money), ("wages and salaries", wages),
               ("self-employment", selfe), ("Social Security + retirement", ssret), ("interest/dividends/property", prop),
               ("unemployment/workers comp/veterans", uiwc), ("public assistance/SSI/food stamps", pa),
               ("mean income before taxes ($)", inc_bt), ("mean earners per CU", earners),
               ("mean persons 65+", p65), ("mean age of reference person", age)]:
    print(f"  {lab:38s}", r)
print("check: Q1+Q2 share of aggregate expenditures =", agg_exp[1] + agg_exp[2], "(protocol baseline 21.3)")
print("Q1+Q2 share of aggregate wages and salaries =", round(wages[1] + wages[2], 1))
print("Q1+Q2 share of Social Security/retirement income =", round(ssret[1] + ssret[2], 1))
print("Q1+Q2 share of public assistance/SSI/food stamps =", round(pa[1] + pa[2], 1))
print("Q1+Q2 share of money income before taxes =", round(money[1] + money[2], 1))
tab = []
for i, q in enumerate(names[1:], start=1):
    mi = money[0] * money[i] / 100
    tab.append(dict(quintile=q,
                    wages_pct_of_money_income=100 * wages[0] * wages[i] / 100 / mi,
                    ss_retirement_pct=100 * ssret[0] * ssret[i] / 100 / mi,
                    transfers_pa_ui_pct=100 * (pa[0] * pa[i] + uiwc[0] * uiwc[i]) / 100 / mi,
                    agg_expenditure_over_money_income=agg_exp[0] * agg_exp[i] / 100 / mi))
print("\nComposition of each quintile's aggregate money income (derived: aggregate x share):")
print(pd.DataFrame(tab).round(2).to_string(index=False))
b12 = (money[0] * (money[1] + money[2]) / 100)
print("bottom two quintiles combined: wages / money income = %.1f%%; SS+retirement / money income = %.1f%%; "
      "expenditures / money income = %.2f" % (
          100 * wages[0] * (wages[1] + wages[2]) / 100 / b12, 100 * ssret[0] * (ssret[1] + ssret[2]) / 100 / b12,
          agg_exp[0] * (agg_exp[1] + agg_exp[2]) / 100 / b12))

# top-quintile share per dictionary row (Engel proxy that does not use the bottom quintiles)
x = pd.read_excel(f"{ROOT}/raw/ce/cu-income-quintiles-before-taxes-2010.xlsx", header=None)
lab = x[0].astype(str).str.replace(r"\.{2,}.*$", "", regex=True).str.strip()
for i, c in w.iterrows():
    hit = x[lab == c.category]
    if len(hit) >= 1:
        vals = pd.to_numeric(hit.iloc[0, 1:], errors="coerce").dropna().values
        if len(vals) >= 6:
            assert abs(vals[1] - c.q1_share_lowest20) < 1e-9 and abs(vals[2] - c.q2_share_second20) < 1e-9, c.category
            w.loc[i, "q5"] = vals[5]
w["E_top"] = w["q5"] / 100 - 0.386
print("\ndictionary rows with top-quintile share matched from xlsx:", w.q5.notna().sum(), "of", len(w))

# ---------------------------------------------------------------- D at the release level
sec("2. D at the release level")


def window(lo, hi):
    """releases that serve at least one calendar date of T in [lo, hi]"""
    u = v.copy()
    u["next_public"] = u["public"].shift(-1)
    # a release serves dates from its public date until the day before the next release date
    u["next_rel"] = u["release_date"].shift(-1)
    m = (u["public"] <= pd.Timestamp(hi)) & (u["next_rel"].fillna(pd.Timestamp("2100-01-01")) > pd.Timestamp(lo)) & u.usable_b
    return u[m]


for nm, lo, hi in [("all origins 2012-04-01..2018-03-31", "2012-04-01", "2018-03-31"),
                   ("initial training T 2012-04-01..2013-12-31", "2012-04-01", "2013-12-31"),
                   ("evaluation T 2014-01-01..2018-03-31", "2014-01-01", "2018-03-31")]:
    u = window(lo, hi)
    X = np.column_stack([np.ones(len(u))] + [u[c].values for c in CTRL])
    beta, *_ = np.linalg.lstsq(X, u["D"].values, rcond=None)
    res = u["D"].values - X @ beta
    r2 = 1 - res.var() / u["D"].values.var()
    print(f"\n[{nm}] releases={len(u)} distinct D={u.D.round(6).nunique()} distinct reference quarters="
          f"{u.latest_reference_quarter.nunique()}  D min/median/max = {u.D.min():.2f}/{u.D.median():.2f}/{u.D.max():.2f}")
    print(f"   var(D)={u.D.var():.2f}  var(profit leg)={u.P.var():.2f}  var(ULC leg)={u.W.var():.2f}  "
          f"cov(P,W)={np.cov(u.P, u.W)[0, 1]:.2f}  corr(D, profit leg)={np.corrcoef(u.D, u.P)[0, 1]:.3f}  "
          f"corr(D, ULC leg)={np.corrcoef(u.D, u.W)[0, 1]:.3f}")
    print("   SD profit leg / SD ULC leg = %.1f" % (u.P.std() / u.W.std()))
    for c in CTRL + ["pct_output", "labor_share_growth", "pct_unit_nonlabor_costs"]:
        print(f"   corr(D, {c}) = {np.corrcoef(u.D, u[c])[0, 1]:+.3f}")
    print(f"   release-level R2 of D on the four protocol controls = {r2:.3f} (n={len(u)}, 5 parameters)")
    pos = u[u.D > 0]
    print(f"   D>0 releases: {len(pos)}; of which real hourly comp YoY >= 0: {(pos.pct_real_hourly_comp >= 0).sum()}, "
          f"< 0: {(pos.pct_real_hourly_comp < 0).sum()}")
    neg = u[u.D <= 0]
    print(f"   D<=0 releases: {len(neg)}; of which real hourly comp YoY >= 0: {(neg.pct_real_hourly_comp >= 0).sum()}, "
          f"< 0: {(neg.pct_real_hourly_comp < 0).sum()}")

u = window("2012-04-01", "2018-03-31")
s = np.sign(u.D.values)
runs = 1 + int((s[1:] != s[:-1]).sum())
print("\nsign runs of D across releases serving 2012-04-01..2018-03-31:", runs)
run_tab = []
start = 0
for i in range(1, len(u) + 1):
    if i == len(u) or s[i] != s[start]:
        run_tab.append((u.release_date.iloc[start].date(), u.release_date.iloc[i - 1].date(), int(s[start]), i - start,
                        round(u.D.iloc[start:i].min(), 2), round(u.D.iloc[start:i].max(), 2)))
        start = i
print(pd.DataFrame(run_tab, columns=["first_release", "last_release", "sign", "n_releases", "D_min", "D_max"]).to_string(index=False))

# ---------------------------------------------------------------- join origins x assignment x D
sec("3. Realized sample (pre-pass-2 assignments; inputs only)")
arr_pub = v["public"].values
rel_dates = v["release_date"].values


def d_at(T):
    # latest release published on or before date(T): choose by release_date; then require usable and public <= T
    idx = np.searchsorted(rel_dates, np.datetime64(T), side="right") - 1
    if idx < 0:
        return None
    r = v.iloc[idx]
    if (not r.usable_b) or pd.isna(r.public) or r.public > T:
        return None
    return idx


ag = {k: g for k, g in a.groupby("cik")}
rows = []
drop = {"no_10k_listed": 0, "latest_10k_reject": 0, "stale_gt_400d": 0, "D_not_eligible": 0}
for r in o.itertuples(index=False):
    g = ag.get(r.cik)
    if g is None:
        drop["no_10k_listed"] += 1
        continue
    g2 = g[g.filed <= r.T]
    if len(g2) == 0:
        drop["no_10k_listed"] += 1
        continue
    last = g2.iloc[-1]
    if last.decision != "accept":
        drop["latest_10k_reject"] += 1
        continue
    if (r.T - last.filed).days > 400:
        drop["stale_gt_400d"] += 1
        continue
    i = d_at(r.T)
    if i is None:
        drop["D_not_eligible"] += 1
        continue
    vr = v.iloc[i]
    rows.append(dict(cik=r.cik, name=r.name, T=r.T, period=r.period, fp=r.fp, category=last.category,
                     flags=str(last.flags), release=vr.release_date, refq=vr.latest_reference_quarter, D=vr.D,
                     P=vr.P, W=vr.W, **{c: vr[c] for c in CTRL},
                     g0=100 * r.g0, g1=100 * r.g1, size=r.size, m=r.m, dm=r.dm))
f = pd.DataFrame(rows).merge(w[["category", "H", "necessity", "E_top", "q5"]], on="category", how="left")
assert f.H.notna().all()
print("eligible origins:", len(o), " dropped:", drop, " joined frame:", len(f), "issuers:", f.cik.nunique(),
      "categories:", f.category.nunique())
f["eval"] = f["T"] >= "2014-01-01"
f["fq"] = f["T"].dt.to_period("Q").astype(str)

ct = f.groupby("category").agg(H=("H", "first"), necessity=("necessity", "first"), top20_share=("q5", "first"),
                               origins=("cik", "size"), issuers=("cik", "nunique"),
                               eval_origins=("eval", "sum")).sort_values("H")
ct["eval_issuers"] = f[f["eval"]].groupby("category").cik.nunique()
ct["pct_eval_origins"] = (100 * ct.eval_origins / ct.eval_origins.sum()).round(1)
print(ct.to_string())
print("\ndescriptive-flag rows (b_descriptive_single_category) in frame:",
      int(f["flags"].str.contains("b_descriptive_single_category").sum()),
      "; alcohol_undisclosed rows:", int(f["flags"].str.contains("alcohol_undisclosed").sum()))
print("gasoline issuers in frame:", sorted(f[f.category == "Gasoline and motor oil"].name.unique()))
print("gasoline rows by year:", f[f.category == "Gasoline and motor oil"].groupby(f["T"].dt.year).size().to_dict())

sec("4. H versus the necessity indicator in the realized sample")
e = f[f["eval"]]
iss = e.groupby("cik").agg(H=("H", "first"), nec=("necessity", "first"), E=("E_top", "first"))
print("category level (n=%d): corr(H, necessity) = %.3f ; corr(H, top-quintile share) = %.3f" % (
    len(ct), np.corrcoef(ct.H, ct.necessity)[0, 1], np.corrcoef(ct.H, ct.top20_share)[0, 1]))
print("all 28 dictionary rows: corr(H, necessity) = %.3f ; corr(H, top-quintile share) = %.3f" % (
    np.corrcoef(w.H, w.necessity)[0, 1], np.corrcoef(w.H[w.q5.notna()], w.q5[w.q5.notna()])[0, 1]))
print("issuer level, evaluation (n=%d): corr(H, necessity) = %.3f ; corr(H, E_top) = %.3f" % (
    len(iss), np.corrcoef(iss.H, iss.nec)[0, 1], np.corrcoef(iss.H, iss.E)[0, 1]))
print("origin level, evaluation (n=%d): corr(H, necessity) = %.3f" % (len(e), np.corrcoef(e.H, e.necessity)[0, 1]))
print("\nevaluation origins by necessity x sign(H):")
print(pd.crosstab(e.necessity, np.where(e.H > 0, "H>0", "H<0"), margins=True).to_string())
print("\nevaluation issuers by necessity x sign(H):")
print(pd.crosstab(iss.nec, np.where(iss.H > 0, "H>0", "H<0"), margins=True).to_string())
print("\nmean and range of H by necessity class (evaluation origins):")
print(e.groupby("necessity").H.agg(["mean", "min", "max", "std", "size"]).round(4).to_string())
tot = ((e.H - e.H.mean()) ** 2).sum()
within = ((e.H - e.groupby("necessity").H.transform("mean")) ** 2).sum()
print("share of origin-level variance of H that is WITHIN necessity classes: %.3f" % (within / tot))
hw = e.assign(dev2=(e.H - e.groupby("necessity").H.transform("mean")) ** 2).groupby("category").dev2.sum() / within
print("contribution of each category to the within-necessity-class variance of H (evaluation origins):")
print((100 * hw).round(1).sort_values(ascending=False).to_string())
print("\nSD of H across evaluation origins = %.4f ; interquartile range = %.4f ; min %.3f max %.3f" % (
    e.H.std(), e.H.quantile(.75) - e.H.quantile(.25), e.H.min(), e.H.max()))

sec("5. What identifies D x H? (pooled, outcome-blind)")


def design(df, extra_drop=()):
    X = {}
    for c in ["g0", "g1", "size", "m", "dm"]:
        lo, hi = df[c].quantile(.01), df[c].quantile(.99)
        X[c] = df[c].clip(lo, hi)
    for k in sorted(df.fp.unique())[1:]:
        X["fp_" + str(k)] = (df.fp == k).astype(float)
    for k in sorted(df.category.unique()):
        X["cat_" + k] = (df.category == k).astype(float)
    X["H"] = df.H
    X["D"] = df.D
    for c in CTRL:
        X[c] = df[c]
        X["H_x_" + c] = df.H * df[c]
    X["D_x_nec"] = df.D * df.necessity
    X = pd.DataFrame(X)
    for c in extra_drop:
        X = X.drop(columns=[c])
    return X


def r2_on(df, target, X):
    A = np.column_stack([np.ones(len(X)), X.values])
    beta, *_ = np.linalg.lstsq(A, target.values, rcond=None)
    res = target.values - A @ beta
    return 1 - (res ** 2).sum() / ((target.values - target.values.mean()) ** 2).sum(), res


for nm, df in [("all joined origins", f), ("evaluation origins (T >= 2014-01-01)", e),
               ("initial training origins (T < 2014-01-01)", f[~f["eval"]])]:
    X = design(df)
    t = df.D * df.H
    r2, res = r2_on(df, t, X)
    r2b, _ = r2_on(df, t, X[[c for c in X.columns if c.startswith("cat_")] + ["D", "D_x_nec"]])
    r2c, _ = r2_on(df, t, X.drop(columns=["D_x_nec"]))
    print(f"\n[{nm}] n={len(df)}  R2 of D x H on all B columns = {r2:.4f}; on category dummies + D + D x necessity only = "
          f"{r2b:.4f}; on B without D x necessity = {r2c:.4f}")
    print("   corr(D x H, D x necessity) = %.3f" % np.corrcoef(t, df.D * df.necessity)[0, 1])
    lev = pd.Series(res ** 2).groupby(df.category.values).sum() / (res ** 2).sum()
    print("   share of the residual (identifying) variation of D x H by category (%):")
    print("   " + (100 * lev).round(1).sort_values(ascending=False).to_string().replace("\n", "\n   "))
    yr = pd.Series(res ** 2).groupby(df["T"].dt.year.values).sum() / (res ** 2).sum()
    print("   ... by calendar year of T (%): " + str((100 * yr).round(1).to_dict()))
    cells = df.groupby(["category", "release"]).ngroups
    print(f"   category x release cells = {cells}; distinct releases = {df.release.nunique()}; distinct D = "
          f"{df.D.round(6).nunique()}; categories = {df.category.nunique()}")

sec("6. Extrapolation: D available to each refit versus D in the quarter it predicts")
print("Label filing dates are NOT read. A training origin is approximated as usable at a refit if T + L days < refit"
      " date, for L = 180 and L = 230 (q+2 ends about 182 days after q; its filing follows).")
out = []
for rd in pd.period_range("2014Q1", "2018Q1", freq="Q"):
    rdate = rd.start_time
    pred = f[f.fq == str(rd)]
    rec = dict(refit=str(rdate.date()), pred_origins=len(pred), pred_cats=pred.category.nunique(),
               pred_D_min=round(pred.D.min(), 2) if len(pred) else np.nan,
               pred_D_max=round(pred.D.max(), 2) if len(pred) else np.nan)
    for L in (180, 230):
        tr = f[f["T"] + pd.Timedelta(days=L) < rdate]
        rec.update({f"train_n_L{L}": len(tr), f"train_distinct_D_L{L}": tr.D.round(6).nunique(),
                    f"train_cats_L{L}": tr.category.nunique(),
                    f"train_D_min_L{L}": round(tr.D.min(), 2), f"train_D_max_L{L}": round(tr.D.max(), 2)})
    rec["pred_outside_train_range_L180"] = bool(len(pred) and (pred.D.min() < rec["train_D_min_L180"] or
                                                                pred.D.max() > rec["train_D_max_L180"]))
    out.append(rec)
ex = pd.DataFrame(out)
print(ex.to_string(index=False))
print("refits whose prediction quarter contains D outside the (L=180) training range: %d of %d" % (
    ex.pred_outside_train_range_L180.sum(), len(ex)))
print("release-level regressors in B: D + 4 controls (main) + 4 H x control + D x necessity = 10; C adds D x H = 11")

sec("7. Timing of D relative to T and to the target quarter")
q = pd.PeriodIndex(f.refq, freq="Q")
f["refq_end"] = q.end_time.normalize()
f["lag_T_minus_refq_end"] = (f["T"] - f["refq_end"]).dt.days
f["lead_target_end_minus_T"] = (f["period"] + pd.Timedelta(days=182) - f["T"]).dt.days
print("days from end of D's reference quarter to T (all joined origins): median %.0f, 10th %.0f, 90th %.0f" % (
    f.lag_T_minus_refq_end.median(), f.lag_T_minus_refq_end.quantile(.1), f.lag_T_minus_refq_end.quantile(.9)))
print("approx. days from T to end of target quarter q+2 (period(q)+182): median %.0f" % f.lead_target_end_minus_T.median())
print("approx. days from end of D's reference quarter to end of target quarter: median %.0f" % (
    (f.lag_T_minus_refq_end + f.lead_target_end_minus_T).median()))
print("evaluation origins per distinct D value: median %.0f, max %.0f" % (
    e.groupby(e.D.round(6)).size().median(), e.groupby(e.D.round(6)).size().max()))
print("\nevaluation origins by D sign regime:")
print(e.groupby(np.where(e.D > 0, "D>0", "D<=0")).agg(origins=("cik", "size"), issuers=("cik", "nunique"),
                                                      quarters=("fq", "nunique"), D_mean=("D", "mean")).round(2).to_string())
print("\nquarter mean D and number of origins / categories (evaluation):")
print(e.groupby("fq").agg(meanD=("D", "mean"), minD=("D", "min"), maxD=("D", "max"), origins=("cik", "size"),
                          issuers=("cik", "nunique"), cats=("category", "nunique")).round(2).to_string())

sec("8. What is left of D after the four protocol controls? (release level)")
for nm, lo, hi in [("all origins window", "2012-04-01", "2018-03-31"), ("evaluation window", "2014-01-01", "2018-03-31")]:
    u = window(lo, hi).copy()
    u["cpi"] = 100 * (np.log1p(u.pct_hourly_comp / 100) - np.log1p(u.pct_real_hourly_comp / 100))  # implied consumer-price inflation
    u["wedge"] = u["cpi"] - u["ln_deflator"]            # consumer prices minus NFC output prices
    u["unlc"] = 100 * np.log1p(u.pct_unit_nonlabor_costs / 100)
    X = np.column_stack([np.ones(len(u))] + [u[c].values for c in CTRL])
    beta, *_ = np.linalg.lstsq(X, u.D.values, rcond=None)
    res = u.D.values - X @ beta
    print(f"\n[{nm}] n={len(u)}  SD(D)={u.D.std():.2f}  SD(residual of D on 4 controls)={res.std(ddof=1):.2f}")
    print("   corr(residual, unit nonlabor cost growth) = %+.3f ; corr(residual, CPI minus NFC deflator wedge) = %+.3f ; "
          "corr(residual, implied CPI inflation) = %+.3f" % (np.corrcoef(res, u.unlc)[0, 1], np.corrcoef(res, u.wedge)[0, 1],
                                                           np.corrcoef(res, u.cpi)[0, 1]))
    X2 = np.column_stack([X, u.unlc.values, u.wedge.values])
    b2, *_ = np.linalg.lstsq(X2, u.D.values, rcond=None)
    r2 = 1 - ((u.D.values - X2 @ b2) ** 2).sum() / ((u.D.values - u.D.values.mean()) ** 2).sum()
    X3 = np.column_stack([np.ones(len(u)), u.unlc.values, u.wedge.values])
    b3, *_ = np.linalg.lstsq(X3, res, rcond=None)
    r3 = 1 - ((res - X3 @ b3) ** 2).sum() / ((res - res.mean()) ** 2).sum()
    print("   R2 of D on 4 controls + unit nonlabor costs + wedge = %.4f ; share of the residual explained by those two = %.3f" % (r2, r3))
    print("   implied CPI inflation (YoY, log pts): min %.2f max %.2f ; wedge min %.2f max %.2f ; corr(D, wedge) = %+.3f ; corr(D, cpi) = %+.3f" % (
        u.cpi.min(), u.cpi.max(), u.wedge.min(), u.wedge.max(), np.corrcoef(u.D, u.wedge)[0, 1], np.corrcoef(u.D, u.cpi)[0, 1]))
    print("   corr(profit leg, ln_deflator) = %+.3f ; corr(ULC leg, ln_deflator) = %+.3f" % (
        np.corrcoef(u.P, u.ln_deflator)[0, 1], np.corrcoef(u.W, u.ln_deflator)[0, 1]))
    print(u[["release_date", "latest_reference_quarter", "D", "pct_unit_profits", "pct_ulc", "pct_real_hourly_comp", "pct_deflator",
             "pct_output", "pct_unit_nonlabor_costs"]].assign(cpi=u.cpi.round(2), wedge=u.wedge.round(2), resid=np.round(res, 2)
                                                             ).to_string(index=False) if nm.startswith("all") else "")

sec("9. Issuers in the joined frame (to spot related entities and concentration)")
il = f.groupby(["category", "cik", "name"]).agg(origins=("T", "size"), eval_origins=("eval", "sum"),
                                                first_T=("T", "min"), last_T=("T", "max")).reset_index()
il["first_T"] = il.first_T.dt.date
il["last_T"] = il.last_T.dt.date
print(il.to_string(index=False))

sec("10. Accounting identity: D given the four controls (release level, all 71 usable releases and windows)")
for nm, u in [("all usable releases 2010-2018", v[v.usable_b].copy()), ("serving T 2012-04-01..2018-03-31", window("2012-04-01", "2018-03-31").copy()),
              ("serving evaluation T", window("2014-01-01", "2018-03-31").copy())]:
    u["cpi"] = 100 * (np.log1p(u.pct_hourly_comp / 100) - np.log1p(u.pct_real_hourly_comp / 100))
    u["unlc"] = 100 * np.log1p(u.pct_unit_nonlabor_costs / 100)
    cols = CTRL + ["unlc", "cpi"]
    X = np.column_stack([np.ones(len(u))] + [u[c].values for c in cols])
    b, *_ = np.linalg.lstsq(X, u.D.values, rcond=None)
    r2 = 1 - ((u.D.values - X @ b) ** 2).sum() / ((u.D.values - u.D.values.mean()) ** 2).sum()
    print(f"[{nm}] n={len(u)} R2={r2:.4f}  coefficients: " + ", ".join(f"{c}={x:+.2f}" for c, x in zip(["const"] + cols, b)))

sec("11. Alternative necessity codings (outcome-blind; evaluation origins)")
e = f[f["eval"]].copy()
e["nec_no_restaurants"] = np.where(e.category == "Food away from home", 0, e.necessity)
e["nec_engel"] = (e.q5 < 38.6).astype(int)   # top quintile's share of the category below its share of all spending
for c in ["necessity", "nec_no_restaurants", "nec_engel"]:
    print(f"corr(H, {c}) origin level = {np.corrcoef(e.H, e[c])[0, 1]:+.3f} ; corr(D x H, D x {c}) = "
          f"{np.corrcoef(e.D * e.H, e.D * e[c])[0, 1]:+.3f} ; share of origins with {c}=1: {e[c].mean():.3f}")
print("categories with nec_engel = 1:", sorted(e[e.nec_engel == 1].category.unique()))
print("categories where protocol necessity and Engel coding disagree:",
      sorted(e[e.nec_engel != e.necessity].category.unique()))
print("share of evaluation origins in categories where they disagree: %.3f" % (e.nec_engel != e.necessity).mean())
w2 = w.assign(nec_engel=(w.q5 < 38.6).astype(int))
print("all 28 dictionary rows: disagreements =", int((w2.nec_engel != w2.necessity).sum()), "->",
      list(w2[w2.nec_engel != w2.necessity].category))

sec("12. Is H x output growth spanned by B's H x productivity and H x hours?")
u = v[v.usable_b].copy()
lo = 100 * np.log1p(u.pct_output / 100)
gap = lo - (u.ln_output_per_hour + u.ln_employee_hours)
print("all usable releases: max |ln output growth - (ln productivity growth + ln hours growth)| = %.3f log points; "
      "corr = %.4f" % (gap.abs().max(), np.corrcoef(lo, u.ln_output_per_hour + u.ln_employee_hours)[0, 1]))
