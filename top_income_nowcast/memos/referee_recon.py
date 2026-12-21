"""Independent post-scoring reconstruction by the statistical referee.

Reads only PROTOCOL-defined inputs (data/vintage_dates.csv, data/mts_receipts.csv,
sealed/topshares_vintages.csv) and the published outputs in out/ for comparison.
Does not import or read code/nowcast/*.py. Standard library only. Run with: python3 -I memos/referee_recon.py
"""
import csv
import datetime as dt
import hashlib
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-9
SEAL = dt.date(2019, 3, 29)


def p(*a):
    return os.path.join(ROOT, *a)


def d(s):
    return dt.date.fromisoformat(s) if s else None


# ---------------------------------------------------------------- inputs
VMETA = {}
for r in csv.DictReader(open(p("data", "vintage_dates.csv"))):
    kp, nd, sv = d(r["known_public_date"]), d(r["note_date"]), d(r["internal_save_date"])
    asof = max(x for x in (kp, nd) if x)
    tier_a = r["tier_a"] == "yes"
    # Independent tier-A re-derivation: note date present and save <= note + 14 days.
    # (Whether the note *names* the workbook is documentary; taken from the file.)
    VMETA[r["vintage_id"]] = dict(
        asof=asof, note=nd, save=sv, tier_a=tier_a,
        evid=[int(x) for x in r["earlier_release_evidence_years"].split(";") if x],
        tabfig=r["admitted_primary"] == "yes", paper=r["vintage_id"].startswith("PS_"))

CELLS = {}  # (vintage, year) -> (incl, excl, cell_incl, cell_excl, sheet)
for r in csv.DictReader(open(p("sealed", "topshares_vintages.csv"))):
    if r["top1_incl_cg"] == "" or r["top1_excl_cg"] == "":
        continue
    CELLS[(r["vintage_id"], int(r["year"]))] = (
        float(r["top1_incl_cg"]), float(r["top1_excl_cg"]), r["cell_incl"], r["cell_excl"], r["sheet"])


def Y(v, y):
    c = CELLS.get((v, y))
    return None if c is None else c[0] - c[1]


def years_of(v):
    return sorted(y for (vv, y) in CELLS if vv == v)


MTS = {}  # (year, month) -> row
for r in csv.DictReader(open(p("data", "mts_receipts.csv"))):
    MTS[(int(r["year"]), int(r["month"]))] = r


def mts_ok(r, cutoff):
    return (r["release_date_status"] != "unresolved" and r["release_date"]
            and d(r["release_date"]) <= cutoff)


def WO(y, cutoff):
    rs = [MTS.get((y, 6)), MTS.get((y, 9))]
    if any(r is None or not mts_ok(r, cutoff) for r in rs):
        return None
    return (sum(float(r["withheld_gross_musd"]) for r in rs),
            sum(float(r["other_gross_musd"]) for r in rs))


def GX(s, cutoff):
    a, b = WO(s, cutoff), WO(s - 1, cutoff)
    if a is None or b is None:
        return None
    g = 100 * math.log(a[0] / b[0])
    x = 100 * math.log(a[1] / b[1]) - g
    return g, x


def dec31(y):
    return dt.date(y, 12, 31)


def latest_vintage(cutoff, kinds):
    vs = [v for v, m in VMETA.items() if m["asof"] <= cutoff and m["asof"] < SEAL
          and any(m[k] for k in kinds)]
    return max(vs, key=lambda v: VMETA[v]["asof"]) if vs else None


def L_of(s, mode, cutoff):
    v = latest_vintage(min(dec31(s), cutoff), ["tabfig"])
    if v is None and mode == "S2":
        v = latest_vintage(min(dec31(s), cutoff), ["paper"])
    if v is None:
        return None
    ly = max(years_of(v))
    return Y(v, ly), ly, v


def rel(t):
    vs = [v for v, m in VMETA.items() if m["tabfig"] and (v, t) in CELLS]
    if not vs:
        return None
    v = min(vs, key=lambda v: VMETA[v]["asof"])
    m = VMETA[v]
    if m["tier_a"]:
        return v, m["note"], "A"
    return v, m["asof"], "unverified"


EVID = sorted({y for m in VMETA.values() for y in m["evid"]})


# ---------------------------------------------------------------- ridge
def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def ridge(Xrows, y, xnew, lam=0.1):
    n = len(y)
    k = len(Xrows[0])
    mu = [sum(r[j] for r in Xrows) / n for j in range(k)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in Xrows) / n) for j in range(k)]
    keep = [j for j in range(k) if sd[j] > 0]
    Z = [[(r[j] - mu[j]) / sd[j] for j in keep] for r in Xrows]
    ybar = sum(y) / n
    m = len(keep)
    A = [[sum(Z[i][a] * Z[i][b] for i in range(n)) / n + (lam if a == b else 0.0)
          for b in range(m)] for a in range(m)]
    rhs = [sum(Z[i][a] * (y[i] - ybar) for i in range(n)) / n for a in range(m)]
    beta = solve(A, rhs) if m else []
    pred = ybar + sum(beta[a] * (xnew[keep[a]] - mu[keep[a]]) / sd[keep[a]] for a in range(m))
    coef = {keep[a]: beta[a] for a in range(m)}
    # objective check: gradient must vanish (verifies the closed form is the stated minimiser)
    for a in range(m):
        g = -2 / n * sum(Z[i][a] * (y[i] - ybar - sum(beta[c] * Z[i][c] for c in range(m)))
                         for i in range(n)) + 2 * lam * beta[a]
        assert abs(g) < 1e-10, g
    return pred, coef


# ---------------------------------------------------------------- forecasts
def build(mode):
    out = []
    for t in range(1986, 2019):
        cut = dec31(t)
        r = rel(t)
        if r is None or not (r[1] > cut and r[1] < SEAL):
            continue
        if mode in ("primary", "S2") and (r[2] != "A" or t in EVID):
            continue
        Lt, gx = L_of(t, mode, cut), GX(t, cut)
        if Lt is None or gx is None:
            continue
        vo = latest_vintage(cut, ["tabfig"])  # outcomes: TabFig only, all modes
        train = []
        for s in range(1900, t):
            Ls, gxs = L_of(s, mode, cut), GX(s, cut)
            if Ls is None or gxs is None or vo is None:
                continue
            ys = Y(vo, s)
            if ys is None:
                continue
            train.append((s, Ls[0], gxs[0], gxs[1], ys))
        if len(train) < 5:
            continue
        ys = [z[4] for z in train]
        B, _ = ridge([[z[1], z[2]] for z in train], ys, [Lt[0], gx[0]])
        C, cc = ridge([[z[1], z[2], z[3]] for z in train], ys, [Lt[0], gx[0], gx[1]])
        out.append(dict(
            year=t, origin_date=str(cut), rel_date=str(r[1]), days_gained=(r[1] - cut).days,
            batch=r[0], n_train=len(train), L=Lt[0], G=gx[0], X=gx[1], carry=Lt[0],
            median=statistics.median(ys), B=B, C=C,
            X_coef_sign=(0 if 2 not in cc else (1 if cc[2] > 0 else -1)),
            x_dropped=2 not in cc, train_years=";".join(str(z[0]) for z in train),
            tier=r[2], L_year=Lt[1], L_vintage=Lt[2],
            rel_date_basis="note_date" if r[2] == "A" else "asof",
            actual=Y(r[0], t), train_rows=train, outcome_vintage=vo))
    return out


def score(F):
    for f in F:
        for k in ("carry", "median", "B", "C"):
            f["ae_" + k] = abs(f[k] - f["actual"])

    def gains(rows):
        mae = {k: sum(f["ae_" + k] for f in rows) / len(rows) for k in ("carry", "median", "B", "C")}
        return mae, {"B": mae["B"] - mae["C"], "carry": mae["carry"] - mae["C"],
                     "median": mae["median"] - mae["C"]}

    mae, g = gains(F)
    S = {"mae_" + k: v for k, v in mae.items()}
    S.update({"gain_%s_minus_C" % k: v for k, v in g.items()})
    for lab, key in (("loyo", "year"), ("lobo", "batch")):
        groups = sorted({f[key] for f in F})
        for k in ("B", "carry", "median"):
            S["%s_min_%s_minus_C" % (lab, k)] = min(
                gains([f for f in F if f[key] != gv])[1][k] for gv in groups)
    ch = {f["year"]: gains([h for h in F if h["year"] != f["year"]])[1]["B"] for f in F}
    miy = max(ch, key=lambda y: abs(ch[y] - g["B"]))
    S.update(most_influential_year=miy, most_influential_year_gain_without=ch[miy],
             most_influential_year_change=abs(ch[miy] - g["B"]),
             median_paired_gain_B_vs_C=statistics.median(f["ae_B"] - f["ae_C"] for f in F),
             years_B_beats_C=sum(f["ae_B"] < f["ae_C"] for f in F),
             years_C_beats_B=sum(f["ae_C"] < f["ae_B"] for f in F),
             n_years=len(F), n_batches=len({f["batch"] for f in F}),
             x_positive_count=sum(f["X_coef_sign"] == 1 for f in F),
             x_negative_count=sum(f["X_coef_sign"] == -1 for f in F),
             x_dropped_count=sum(f["x_dropped"] for f in F),
             median_lead_days=float(statistics.median(f["days_gained"] for f in F)))
    return S


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cmp(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a in ("True", "False") or b in ("True", "False"):
        return str(a) == str(b)
    try:
        return abs(float(a) - float(b)) <= TOL
    except (TypeError, ValueError):
        return str(a) == str(b)


def main():
    report = {"mismatches": [], "checks": {}}
    mm = report["mismatches"]
    for mode in ("primary", "S1", "S2"):
        F = build(mode)
        S = score(F)
        pub_f = list(csv.DictReader(open(p("out", "forecasts_%s.csv" % mode))))
        pub_s = list(csv.DictReader(open(p("out", "scores_%s.csv" % mode))))
        pub_j = json.load(open(p("out", "summary_%s.json" % mode)))
        pub_r = list(csv.DictReader(open(p("out", "revisions_%s.csv" % mode))))
        ncmp = 0
        if [int(r["year"]) for r in pub_f] != [f["year"] for f in F]:
            mm.append((mode, "forecast years", [r["year"] for r in pub_f], [f["year"] for f in F]))
        for r, f in zip(pub_f, F):
            for k in r:
                ncmp += 1
                if not cmp(r[k], f[k]):
                    mm.append((mode, "forecasts", f["year"], k, r[k], f[k]))
        if [int(r["year"]) for r in pub_s] != [f["year"] for f in F]:
            mm.append((mode, "score years", [r["year"] for r in pub_s], [f["year"] for f in F]))
        alias = {"forecast_date": "origin_date", "release_date": "rel_date"}
        for r, f in zip(pub_s, F):
            for k in r:
                ncmp += 1
                if not cmp(r[k], f[alias.get(k, k)]):
                    mm.append((mode, "scores", f["year"], k, r[k], f[alias.get(k, k)]))
        # scores-file forecasts vs hashed forecast file (bitwise)
        bitdiff = []
        for rs, rf in zip(pub_s, pub_f):
            for k in ("carry", "median", "B", "C"):
                if float(rs[k]) != float(rf[k]):
                    bitdiff.append((rs["year"], k, rf[k], rs[k], float(rs[k]) - float(rf[k])))
        for k, v in pub_j.items():
            if k in S:
                ncmp += 1
                if not cmp(v, S[k]):
                    mm.append((mode, "summary", k, v, S[k]))
        unchecked = sorted(k for k in pub_j if k not in S)
        # forecast sha
        fs = sha(p("out", "forecasts_%s.csv" % mode))
        declared = open(p("out", "forecasts_%s.sha256" % mode)).read().split()[0]
        # revisions: first release (batch vintage) vs latest admitted vintage (TabFig, asof < seal)
        latest = latest_vintage(SEAL - dt.timedelta(days=1), ["tabfig"])
        rev_ok = len(pub_r) == len(F)
        rev_rows = []
        for r, f in zip(pub_r, F):
            fr, la = Y(f["batch"], f["year"]), Y(latest, f["year"])
            exp = dict(year=f["year"], first_release_vintage=f["batch"], latest_vintage=latest,
                       first_release=fr, latest=la, revision=la - fr, abs_revision=abs(la - fr))
            rev_rows.append(exp)
            for k in r:
                ncmp += 1
                if not cmp(r[k], exp[k]):
                    rev_ok = False
                    mm.append((mode, "revisions", f["year"], k, r[k], exp[k]))
        report["checks"][mode] = dict(
            n_fields_compared=ncmp, forecast_sha_actual=fs, forecast_sha_declared=declared,
            forecast_sha_summary=pub_j.get("forecast_sha256"),
            sha_ok=fs == declared == pub_j.get("forecast_sha256"),
            summary_keys_not_recomputed=unchecked, revisions_ok=rev_ok,
            scores_vs_forecast_file_bitwise_diffs=bitdiff,
            mean_abs_revision=sum(x["abs_revision"] for x in rev_rows) / len(rev_rows),
            max_abs_revision=max(x["abs_revision"] for x in rev_rows),
            recon=S,
            rows=[{k: v for k, v in f.items() if k != "train_rows"} for f in F],
            train=[{"year": f["year"], "outcome_vintage": f["outcome_vintage"],
                    "rows": f["train_rows"]} for f in F])
    # tier-A date rule: note date present and internal save <= note + 14 days (naming is documentary)
    report["checks"]["tier_rule"] = {
        v: [m["tier_a"], bool(m["note"] and m["save"] and m["save"] <= m["note"] + dt.timedelta(days=14))]
        for v, m in VMETA.items() if m["tabfig"]}
    tier_bad = [v for v, (a, b) in report["checks"]["tier_rule"].items() if a != b]
    if tier_bad:
        mm.append(("all", "tier_a flag disagrees with date rule", tier_bad))
    # manifest
    man = []
    for line in open(p("freeze", "MANIFEST.sha256")):
        if not line.strip():
            continue
        h, name = line.split()
        path = p(name) if os.path.exists(p(name)) else p("out", name)
        man.append((name, h == sha(path), path.replace(ROOT + "/", "")))
    report["checks"]["manifest"] = dict(
        n_lines=len(man), n_unique=len({m[0] for m in man}), all_ok=all(m[1] for m in man),
        bad=[m for m in man if not m[1]])
    # Every input read for an origin (vintages via latest_vintage(cutoff), MTS via mts_ok(cutoff))
    # is filtered to records dated <= Dec 31 of the origin; rel(t) only decides eligibility/scoring.
    if "--detail" in sys.argv:
        print(json.dumps(report["checks"], indent=1, default=str))
    print(json.dumps({"mismatches": mm,
                      "checks": {k: {kk: vv for kk, vv in v.items() if kk not in ("recon", "rows", "train")}
                                 for k, v in report["checks"].items()}}, indent=1, default=str))
    return 0 if not mm else 1


def trace(years=(2013, 2014)):
    """Print, for each traced primary year, every MTS cell and every Y vintage cell used."""
    F = {f["year"]: f for f in build("primary")}
    for t in years:
        f = F[t]
        print("=== origin", t, "| L from", f["L_vintage"], f["L_year"], "| outcomes from", f["outcome_vintage"],
              "| first release", f["batch"], f["rel_date"], "tier", f["tier"])
        for y in range(int(f["train_years"].split(";")[0]) - 1, t + 1):
            for m in (6, 9):
                r = MTS[(y, m)]
                print("  MTS %d-%02d W=%s O=%s rel=%s (%s) | %s | p.%s | %s" % (
                    y, m, r["withheld_gross_musd"], r["other_gross_musd"], r["release_date"],
                    r["release_date_status"], r["table_ref"][:40], r["page"], r["local_file"]))
        for (s_, Ls, g, x, ys) in f["train_rows"]:
            Lv = L_of(s_, "primary", dec31(t))
            ci, ce = CELLS[(f["outcome_vintage"], s_)][2:4]
            li, le = CELLS[(Lv[2], Lv[1])][2:4]
            print("  row s=%d L=%.6f [%s y%d %s/%s] G=%.6f X=%.6f Y=%.6f [%s %s/%s]" % (
                s_, Ls, Lv[2], Lv[1], li, le, g, x, ys, f["outcome_vintage"], ci, ce))
        li, le = CELLS[(f["L_vintage"], f["L_year"])][2:4]
        ai, ae = CELLS[(f["batch"], t)][2:4]
        inc, exc = CELLS[(f["batch"], t)][:2]
        print("  target row t=%d L=%.6f [%s y%d %s/%s] G=%.6f X=%.6f" % (
            t, f["L"], f["L_vintage"], f["L_year"], li, le, f["G"], f["X"]))
        print("  forecasts carry=%.6f median=%.6f B=%.6f C=%.6f | actual=%.3f-%.3f=%.6f [%s A3!%s A1!%s]" % (
            f["carry"], f["median"], f["B"], f["C"], inc, exc, f["actual"], f["batch"], ai, ae))


if __name__ == "__main__":
    if "--trace" in sys.argv:
        trace()
        sys.exit(0)
    sys.exit(main())
