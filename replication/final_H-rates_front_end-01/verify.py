"""Independent brute-force re-computation of the headline numbers in metrics.json (loop-based, lstsq-based).

Run after run.py:  python3 -I verify.py     Exits non-zero on any mismatch. Writes verify.json.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np

import data
import design
import econ
import features

TOL = 1e-8
m = json.load(open(os.path.join(HERE, "metrics.json")))
df, _ = features.build()
checks = {}


def check(name, got, want, tol=TOL):
    ok = bool(abs(got - want) <= tol * max(1.0, abs(want)))
    checks[name] = {"recomputed": float(got), "metrics_json": float(want), "abs_delta": float(abs(got - want)), "ok": ok}


# --- distribution functions against textbook critical values
checks["t_sf(1.8331129, 9) = 0.05"] = {"recomputed": econ.t_sf(1.8331129326536335, 9), "ok": abs(econ.t_sf(1.8331129326536335, 9) - 0.05) < 1e-9}
checks["t_sf(2.2281389, 10) = 0.025"] = {"recomputed": econ.t_sf(2.2281388519649385, 10), "ok": abs(econ.t_sf(2.2281388519649385, 10) - 0.025) < 1e-9}
checks["norm_sf(1.6448536) = 0.05"] = {"recomputed": econ.norm_sf(1.6448536269514722), "ok": abs(econ.norm_sf(1.6448536269514722) - 0.05) < 1e-12}

# --- target straight from the raw curve file for the first and last origin
gsw = data.load_gsw()
for t in (df.index[0], df.index[-1]):
    t4 = type(t)(t.year + 1, t.month, 1)
    t4 = features.last_weekday(t4.year, t4.month)
    raw = 2 * gsw.loc[t, "SVENY02"] - gsw.loc[t4, "SVENY01"] - gsw.loc[t, "SVENY01"]
    checks[f"rx12 {t} from raw SVENY columns"] = {"recomputed": float(raw), "panel": float(df.loc[t, "rx12"]),
                                                    "ok": bool(abs(raw - df.loc[t, "rx12"]) < 1e-12)}

# --- full-sample b, Newey-West, Hodrick 1B by explicit loops
y = df["rx12"].values
q = df["qidx"].values
n = len(df)
Z = np.column_stack([np.ones(n), df[design.FWD].values])
cp = Z @ np.linalg.lstsq(Z, df["rxbar"].values, rcond=None)[0]
X = np.column_stack([np.ones(n), df["lag_rx"], df["slope"], cp, df["payroll_g"], df["unrate"], df["cpi_head"],
                     df["cpi_core"], df["med_g"], df["C"], df["WC"]]).astype(float)
k = X.shape[1]
beta = np.linalg.lstsq(X, y, rcond=None)[0]
e = y - X @ beta
XtXi = np.linalg.inv(X.T @ X)
S = np.zeros((k, k))
L = 6
for i in range(n):
    for j in range(n):
        lag = abs(int(q[i]) - int(q[j]))
        if lag <= L:
            S += (1 - lag / (L + 1)) * e[i] * e[j] * np.outer(X[i], X[j])
V = XtXi @ S @ XtXi * n / (n - k)
check("b_hat", beta[-1], m["b_hat"])
check("se_b_newey_west", np.sqrt(V[-1, -1]), m["se_b_newey_west"])
D = df[["d1", "d2", "d3", "d4"]].values
De = D - D.mean(axis=0)
scores = {}
for i in range(n):
    for j in (1, 2, 3, 4):
        scores.setdefault(int(q[i]) + j, np.zeros(k))
        scores[int(q[i]) + j] += X[i] * De[i, j - 1]
SH = sum(np.outer(v, v) for v in scores.values())
VH = XtXi @ SH @ XtXi * n / (n - k)
check("se_b_hodrick_1b", np.sqrt(VH[-1, -1]), m["se_b_hodrick_1b"])
jan = np.array([d.month == 1 for d in df.index])
Xj, yj = X[jan], y[jan]
bj = np.linalg.lstsq(Xj, yj, rcond=None)[0]
ej = yj - Xj @ bj
Vj = np.linalg.inv(Xj.T @ Xj) * (ej @ ej) / (len(yj) - k)
check("b_hat_january", bj[-1], m["b_hat_january"], 1e-6)
check("se_b_january", np.sqrt(Vj[-1, -1]), m["se_b_january"], 1e-6)

# --- walk-forward by explicit loop
first, eb, ea, fb, fa, oq = None, [], [], [], [], []
for i in range(n):
    tr = [t for t in range(n) if q[t] + 4 <= q[i]]
    c0 = sorted(int(q[t]) for t in tr if df["C"].values[t] == 0)
    cnt, last = 0, None
    for v in c0:
        if last is None or v - last >= 4:
            cnt, last = cnt + 1, v
    if cnt < 10:
        continue
    first = first or df.index[i]
    g = np.linalg.lstsq(Z[tr], df["rxbar"].values[tr], rcond=None)[0]
    cols = [np.ones(n), df["lag_rx"].values, df["slope"].values, Z @ g, df["payroll_g"].values, df["unrate"].values,
            df["cpi_head"].values, df["cpi_core"].values, df["med_g"].values, df["C"].values, df["WC"].values]
    XA = np.column_stack(cols).astype(float)
    use = [c for c in range(11) if np.abs(XA[tr][:, c]).max() > 0]
    use_b = [c for c in use if c != 10]
    bb = np.linalg.lstsq(XA[tr][:, use_b], y[tr], rcond=None)[0]
    ba = np.linalg.lstsq(XA[tr][:, use], y[tr], rcond=None)[0]
    fb.append(XA[i, use_b] @ bb); fa.append(XA[i, use] @ ba)
    eb.append(y[i] - fb[-1]); ea.append(y[i] - fa[-1]); oq.append(int(q[i]))
eb, ea, fb, fa = map(np.array, (eb, ea, fb, fa))
checks["first_oos_origin"] = {"recomputed": str(first), "metrics_json": m["first_oos_origin"],
                              "ok": str(first) == m["first_oos_origin"]}
checks["n_oos"] = {"recomputed": len(eb), "metrics_json": m["n_oos"], "ok": len(eb) == m["n_oos"]}
check("oos_r2", 1 - (ea @ ea) / (eb @ eb), m["oos_r2"], 1e-6)
f = eb ** 2 - (ea ** 2 - (fb - fa) ** 2)
fd = f - f.mean()
lrv = 0.0
for i in range(len(f)):
    for j in range(len(f)):
        lag = abs(oq[i] - oq[j])
        if lag <= L:
            lrv += (1 - lag / (L + 1)) * fd[i] * fd[j]
lrv /= len(f)
check("clark_west_stat", f.mean() / np.sqrt(lrv / len(f)), m["clark_west_stat"], 1e-6)

ok = all(c["ok"] for c in checks.values())
json.dump({"all_ok": ok, "checks": checks}, open(os.path.join(HERE, "verify.json"), "w"), indent=2, default=str)
for kname, c in checks.items():
    print(("OK  " if c["ok"] else "FAIL"), kname, {a: b for a, b in c.items() if a != "ok"})
sys.exit(0 if ok else 1)
