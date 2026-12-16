"""Independent final replication of the frozen confirmatory test H-rates_front_end-01.

Order of execution (enforced below):
  1. build the real-time panel and check the two preconditions of the card  -> preconditions.json, panel.csv
  2. minimum-detectable-effect simulation for this exact design            -> mde.json   (before the test)
  3. the registered test                                                   -> metrics.json, forecasts.csv
  4. labelled non-primary sensitivities to the judgment calls              -> metrics.json["sensitivity_not_primary"]

Run:  python3 -I run.py     (from this directory; numpy and pandas only, no network)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
import pandas as pd
import yaml

import data
import design
import econ
import features
from judgment_calls import JUDGMENT_CALLS

HYP = "H-rates_front_end-01"
SEED = 20261216
NSIM = 5000
GRID = [round(0.05 * i, 2) for i in range(0, 25)]   # true b in units of sigma_u per one SD of W
POWER_TARGET = 0.80
MIN_OOS_FOR_LOCO = 8
MIN_DF_JANUARY = 3
SUBPERIODS = [("1990-2007", 1990, 2007), ("2008-2015", 2008, 2015), ("2016-2022", 2016, 2022)]
SEQUENCE = []


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def dump(name: str, obj) -> None:
    def default(o):
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, float) and not np.isfinite(o):
            return None
        return o

    with open(os.path.join(HERE, name), "w") as fh:
        json.dump(clean(json.loads(json.dumps(obj, default=default))), fh, indent=2)
        fh.write("\n")


def targets(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    Y = df[["rx12"]].values.astype(float)
    D = df[["d1", "d2", "d3", "d4"]].values.astype(float)[:, :, None]
    return Y, D


def one_sided(t: float, df: int) -> float:
    return econ.t_sf(float(t), df)


# ============================================================================= core test on one sample
def core(df: pd.DataFrame, nw_lags: int = design.NW_LAGS, cp_fixed: np.ndarray | None = None) -> dict:
    Y, D = targets(df)
    out: dict = {"n_decision_dates": len(df), "first_decision_date": str(df.index.min()),
                 "last_decision_date": str(df.index.max())}
    ft = design.full_sample_tests(df, Y, D, cp=cp_fixed, nw_lags=nw_lags)
    b = float(ft["b"][0])
    dfree = ft["df"]
    out.update(b_hat=b, k_regressors=ft["k"], df_resid=dfree)
    for key, se in (("newey_west", ft["se_nw"][0]), ("hodrick_1b", ft["se_hodrick"][0])):
        out[f"se_b_{key}"] = float(se)
        out[f"t_b_{key}"] = b / float(se)
        out[f"p_b_{key}"] = one_sided(b / float(se), dfree)
    j = ft["jan"]
    bj, sej = float(j["b"][0]), float(j["se"][0])
    out.update(b_hat_january=bj, se_b_january=sej, n_january=j["n"], k_january=j["k"], df_january=j["df"])
    ok_j = j["df"] >= MIN_DF_JANUARY and np.isfinite(sej) and sej > 0
    out["t_b_january"] = bj / sej if ok_j else None
    out["p_b_january"] = one_sided(bj / sej, j["df"]) if ok_j else None
    ps = {"newey_west": out["p_b_newey_west"], "hodrick_1b": out["p_b_hodrick_1b"]}
    ts = {"newey_west": out["t_b_newey_west"], "hodrick_1b": out["t_b_hodrick_1b"]}
    if ok_j:
        ps["january"], ts["january"] = out["p_b_january"], out["t_b_january"]
    worst = max(ps, key=ps.get)
    out.update(p_b_most_conservative=ps[worst], most_conservative_method=worst, t_b_most_conservative=min(ts.values()),
               january_included_in_conservative=bool(ok_j))
    # walk-forward
    wf = design.walk_forward_weights(df)
    out["n_oos"] = int(len(wf["rows"]))
    if len(wf["rows"]) >= 2:
        ev = design.oos_eval(wf, Y, df["qidx"].values)
        stat = float(ev["cw_stat"][0])
        out.update(first_oos_origin=str(df.index[wf["rows"][0]]), last_oos_origin=str(df.index[wf["rows"][-1]]),
                   oos_r2=float(ev["oos_r2"][0]), clark_west_stat=stat,
                   clark_west_p=econ.norm_sf(stat) if np.isfinite(stat) else None)
        out["_wf"], out["_ev"] = wf, ev
    else:
        out.update(first_oos_origin=None, last_oos_origin=None, oos_r2=None, clark_west_stat=None, clark_west_p=None)
    out["_ft"] = ft
    return out


def public(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


# ============================================================================= MDE simulation
def mde_simulation(df: pd.DataFrame) -> dict:
    n = len(df)
    q = df["qidx"].values
    assert all(b - a == 1 for a, b in zip(q[:-1], q[1:])), "MDE simulation assumes a contiguous quarterly sample"
    wc = df["WC"].values
    # scale: residual SD of the baseline-only regression (does not involve W)
    cp = design.cp_apply(df, design.cp_gamma(df))
    Xb = design.matrix(df, cp, design.BASE_COLS)
    Ab, actb, kb = econ.hat_rows(Xb)
    eb = df["rx12"].values - Xb @ (Ab @ df["rx12"].values)
    sigma_u = float(np.sqrt((eb @ eb) / (n - kb)))
    wf = design.walk_forward_weights(df)
    X = design.matrix(df, cp)
    bcol = design.AUG_COLS.index("WC")
    jan = np.array([d.month == 1 for d in df.index])
    dfree = n - econ.hat_rows(X)[2]
    df_j = int(jan.sum()) - econ.hat_rows(X[jan])[2]
    tc, tcj, zc = econ.t_crit(0.05, dfree), econ.t_crit(0.05, df_j), 1.6448536269514722

    rng = np.random.default_rng(SEED)
    eta = rng.normal(0.0, 0.5, size=(n + 4, NSIM))          # quarterly shocks; four sum to a unit-variance u
    eta_inc = np.stack([eta[np.arange(n) + j] for j in (1, 2, 3, 4)], axis=1)   # (n, 4, NSIM)

    def run(b_over_sigma: float) -> dict:
        D = eta_inc + (b_over_sigma * wc / 4.0)[:, None, None]
        Y = D.sum(axis=1)
        ev = design.oos_eval(wf, Y, q)
        ct = econ.coef_tests(X, bcol, Y, D, q, design.NW_LAGS)
        cj = econ.ols_classical(X[jan], bcol, Y[jan])
        t_nw, t_h, t_j = ct["b"] / ct["se_nw"], ct["b"] / ct["se_hodrick"], cj["b"] / cj["se"]
        crit_a = (ev["oos_r2"] > 0) & (ev["cw_stat"] > zc)
        cons = (t_nw > tc) & (t_h > tc) & (t_j > tcj)
        tmin = np.minimum(np.minimum(t_nw, t_h), t_j)
        return {"oos_r2": ev["oos_r2"], "A": crit_a, "B": crit_a & cons, "C": crit_a & cons & (tmin > 3.0),
                "nw": t_nw > tc, "hodrick": t_h > tc, "january": t_j > tcj, "cons": cons}

    curve = []
    for g in GRID:
        r = run(g)
        curve.append({"b_over_sigma": g,
                      "power_oos_criterion": float(r["A"].mean()),
                      "power_oos_and_conservative_b": float(r["B"].mean()),
                      "power_all_incl_t_above_3": float(r["C"].mean()),
                      "power_b_newey_west_only": float(r["nw"].mean()),
                      "power_b_hodrick_only": float(r["hodrick"].mean()),
                      "power_b_january_only": float(r["january"].mean()),
                      "power_b_most_conservative": float(r["cons"].mean()),
                      "oos_r2_mean": float(r["oos_r2"].mean()), "oos_r2_median": float(np.median(r["oos_r2"]))})
    var_wc = float(np.var(wc, ddof=0))

    def crossing(key: str) -> dict:
        prev = None
        for row in curve:
            if row[key] >= POWER_TARGET:
                if prev is None:
                    g = row["b_over_sigma"]
                else:
                    g = prev["b_over_sigma"] + (POWER_TARGET - prev[key]) * (
                        row["b_over_sigma"] - prev["b_over_sigma"]) / (row[key] - prev[key])
                r = run(g)
                return {"reached": True, "b_over_sigma": g, "b_pct_per_sd_of_W": g * sigma_u,
                        "population_incremental_r2": g * g * var_wc / (g * g * var_wc + 1.0),
                        "oos_r2_mean_in_design": float(r["oos_r2"].mean()),
                        "oos_r2_median_in_design": float(np.median(r["oos_r2"])),
                        "power_check_at_mde": float(r[{"power_oos_criterion": "A", "power_oos_and_conservative_b": "B",
                                                       "power_all_incl_t_above_3": "C"}[key]].mean())}
            prev = row
        return {"reached": False, "note": f"power below {POWER_TARGET} on the whole grid (max b/sigma {GRID[-1]})"}

    r0 = run(0.0)
    return {
        "recorded_at_utc": now(), "recorded_before_test": True, "seed": SEED, "n_sim": NSIM,
        "power_target": POWER_TARGET, "alpha_one_sided": 0.05,
        "design": {"n_decision_dates": n, "n_oos": int(len(wf["rows"])), "n_january": int(jan.sum()),
                   "df_full": dfree, "df_january": df_j, "nw_lags": design.NW_LAGS,
                   "sd_of_W_times_1_minus_C": float(np.sqrt(var_wc)),
                   "sigma_u_baseline_residual_sd_pct": sigma_u},
        "dgp": ("rx12*(t) = b*W(t)(1-C(t)) + sum_{j=1..4} eta(t+j), eta iid N(0, sigma_u^2/4); regressors, release "
                "timing, training windows and the per-window CP-type factor are the realized ones; baseline "
                "coefficients set to zero (forecast errors are invariant to them for fixed regressors); sigma_u is "
                "the residual SD of the baseline-only full-sample regression (W not used)."),
        "null_rejection_rates": {"oos_criterion": float(r0["A"].mean()),
                                 "oos_and_conservative_b": float(r0["B"].mean()),
                                 "b_newey_west": float(r0["nw"].mean()), "b_hodrick": float(r0["hodrick"].mean()),
                                 "b_january": float(r0["january"].mean()),
                                 "oos_r2_95th_percentile_under_null": float(np.quantile(r0["oos_r2"], 0.95)),
                                 "oos_r2_median_under_null": float(np.median(r0["oos_r2"]))},
        "mde_oos_criterion": crossing("power_oos_criterion"),
        "mde_oos_and_conservative_b": crossing("power_oos_and_conservative_b"),
        "mde_all_incl_t_above_3": crossing("power_all_incl_t_above_3"),
        "power_curve": curve,
    }


# ============================================================================= registered test
def registered_test(df: pd.DataFrame, mde: dict, audit: dict) -> dict:
    assert os.path.exists(os.path.join(HERE, "mde.json")), "MDE must be recorded before the test runs"
    Y, D = targets(df)
    prim = core(df)
    ft, wf, ev = prim["_ft"], prim["_wf"], prim["_ev"]
    m = public(prim)
    b, dfree = m["b_hat"], m["df_resid"]

    # flat aliases requested in the brief
    m["se_b"] = m["se_b_newey_west"]
    m["p_b_one_sided_newey_west"] = m["p_b_newey_west"]
    m["p_b_one_sided_hodrick_1b"] = m["p_b_hodrick_1b"]
    m["p_b_one_sided_january"] = m["p_b_january"]
    m["nw_lags_quarters"] = design.NW_LAGS
    m["se_b_ols_classical_full_sample"] = float(ft["se_ols"][0])

    # intervals for b
    tc90, tc95 = econ.t_crit(0.05, dfree), econ.t_crit(0.025, dfree)
    tj90, tj95 = econ.t_crit(0.05, m["df_january"]), econ.t_crit(0.025, m["df_january"])
    m["b_intervals"] = {
        "newey_west": {"ci90": [b - tc90 * m["se_b_newey_west"], b + tc90 * m["se_b_newey_west"]],
                       "ci95": [b - tc95 * m["se_b_newey_west"], b + tc95 * m["se_b_newey_west"]]},
        "hodrick_1b": {"ci90": [b - tc90 * m["se_b_hodrick_1b"], b + tc90 * m["se_b_hodrick_1b"]],
                       "ci95": [b - tc95 * m["se_b_hodrick_1b"], b + tc95 * m["se_b_hodrick_1b"]]},
        "january": {"ci90": [m["b_hat_january"] - tj90 * m["se_b_january"], m["b_hat_january"] + tj90 * m["se_b_january"]],
                    "ci95": [m["b_hat_january"] - tj95 * m["se_b_january"], m["b_hat_january"] + tj95 * m["se_b_january"]]},
    }

    # OOS detail
    rows = ev["rows"]
    c_oos = df["C"].values[rows]
    m["n_oos_c0"], m["n_oos_c1"] = int((c_oos == 0).sum()), int((c_oos == 1).sum())
    ev0 = design.oos_eval(wf, Y, df["qidx"].values, keep=(c_oos == 0))
    s0 = float(ev0["cw_stat"][0])
    m["oos_c0_origins_only"] = {"n_oos": int((c_oos == 0).sum()), "oos_r2": float(ev0["oos_r2"][0]),
                                "clark_west_stat": s0, "clark_west_p": econ.norm_sf(s0) if np.isfinite(s0) else None}
    m["oos_mspe_baseline"] = float((ev["Eb"] ** 2).mean())
    m["oos_mspe_augmented"] = float((ev["Ea"] ** 2).mean())
    fc = pd.DataFrame({"origin": df.index[rows], "C": c_oos, "WC": df["WC"].values[rows], "rx12": Y[rows, 0],
                       "forecast_baseline": ev["Fb"][:, 0], "forecast_augmented": ev["Fa"][:, 0],
                       "error_baseline": ev["Eb"][:, 0], "error_augmented": ev["Ea"][:, 0]})
    fc.to_csv(os.path.join(HERE, "forecasts.csv"), index=False)

    # persistence trigger for Stambaugh / IVX
    w = df["W"].values
    wr = df["W_raw"].values
    ar1 = float(np.polyfit(w[:-1], w[1:], 1)[0])
    m["ar1_W"] = ar1
    m["ar1_W_raw"] = float(np.polyfit(wr[:-1], wr[1:], 1)[0])
    m["ar1_W_times_1_minus_C"] = float(np.polyfit(df["WC"].values[:-1], df["WC"].values[1:], 1)[0])
    m["stambaugh_ivx"] = {"trigger": "AR(1) of W > 0.9", "triggered": bool(ar1 > 0.9),
                          "status": ("REQUIRED BUT NOT IMPLEMENTED in this replication" if ar1 > 0.9
                                     else "not triggered; not computed")}

    # all coefficients (for the delta report)
    X = design.matrix(df, design.cp_apply(df, design.cp_gamma(df)))
    A = econ.hat_rows(X)[0]
    beta = A @ Y[:, 0]
    m["coefficients_full_sample"] = dict(zip(design.AUG_COLS, [float(x) for x in beta]))
    resid = Y[:, 0] - X @ beta
    m["r2_full_sample_augmented"] = float(1 - resid @ resid / ((Y[:, 0] - Y[:, 0].mean()) ** 2).sum())
    m["n_c1_dates"], m["n_c0_dates"] = int((df["C"] == 1).sum()), int((df["C"] == 0).sum())

    # ------------------------------------------------------------- subperiods (C = 0 dates)
    cp_full = design.cp_apply(df, design.cp_gamma(df))
    cols_c0 = [c for c in design.AUG_COLS if c != "C"]
    sub = {}
    for name, y0, y1 in SUBPERIODS:
        mask = np.array([(y0 <= d.year <= y1) for d in df.index]) & (df["C"].values == 0)
        rec = {"n_c0_dates": int(mask.sum()), "has_data": bool(mask.sum() > 0)}
        if mask.sum() > 0:
            d_s = df[mask]
            Xs = design.matrix(d_s, cp_full[mask], cols_c0)
            r = econ.ols_classical(Xs, cols_c0.index("WC"), Y[mask])
            rec.update(first=str(d_s.index.min()), last=str(d_s.index.max()), k=r["k"],
                       b_hat=float(r["b"][0]) if np.isfinite(r["b"][0]) else None,
                       estimable=bool(np.isfinite(r["b"][0])))
            Xs2 = design.matrix(d_s, cp_full[mask], ["const", "WC"])
            r2 = econ.ols_classical(Xs2, 1, Y[mask])
            rec["b_hat_no_controls_secondary"] = float(r2["b"][0]) if np.isfinite(r2["b"][0]) else None
        sub[name] = rec
    m["subperiods_c0"] = sub
    with_data = [v for v in sub.values() if v["has_data"]]
    m["subperiods_all_positive"] = bool(with_data) and all(
        v.get("b_hat") is not None and v["b_hat"] > 0 for v in with_data)

    # ------------------------------------------------------------- leave-one-cycle-out
    cyc = yaml.safe_load(open(os.path.join(data.CLONE, "governance", "policy_cycles.yaml")))["cycles"]
    loco = []
    for c in cyc:
        start, end = c["start"], c["end"]
        inside = np.array([(start <= d <= end) for d in df.index])
        rec = {"cycle": c["name"], "start": str(start), "end": str(end), "n_origins_deleted": int(inside.sum())}
        if inside.sum() == 0:
            rec["status"] = "no sample origins in this cycle; nothing deleted"
            loco.append(rec)
            continue
        r = public(core(df[~inside]))
        keep = ["n_decision_dates", "b_hat", "se_b_newey_west", "p_b_newey_west", "se_b_hodrick_1b",
                "p_b_hodrick_1b", "b_hat_january", "se_b_january", "p_b_january", "n_january", "df_january",
                "p_b_most_conservative", "most_conservative_method", "t_b_most_conservative", "n_oos",
                "first_oos_origin", "oos_r2", "clark_west_stat", "clark_west_p"]
        rec.update({k: r[k] for k in keep})
        oos_ok = r["n_oos"] >= MIN_OOS_FOR_LOCO
        rec["oos_evaluable"] = bool(oos_ok)
        rec["survives_sign"] = bool(r["b_hat"] > 0)
        rec["survives_significance"] = bool(r["b_hat"] > 0 and r["p_b_most_conservative"] < design.ALPHA)
        rec["survives_oos"] = bool(r["oos_r2"] is not None and r["oos_r2"] > 0) if oos_ok else None
        rec["survives"] = bool(rec["survives_significance"] and (rec["survives_oos"] is not False))
        rec["status"] = "deleted and re-estimated"
        loco.append(rec)
    m["leave_one_cycle_out"] = loco
    m["loco_survives_all"] = all(r["survives"] for r in loco if r["n_origins_deleted"] > 0)
    m["loco_sign_survives_all"] = all(r["survives_sign"] for r in loco if r["n_origins_deleted"] > 0)

    # ------------------------------------------------------------- Holm across the registry
    with open(os.path.join(data.CLONE, "hypotheses", "registry.csv"), newline="") as fh:
        ids = [row[0] for row in csv.reader(fh)][1:]     # only the id column is kept; other rows are not used
    n_reg = len(ids)
    p_cons = m["p_b_most_conservative"]
    if p_cons >= design.ALPHA:
        holm = "fail (p >= 0.05 fails Holm at any rank)"
    elif p_cons < design.ALPHA / n_reg:
        holm = "pass (p < 0.05 / m, sufficient at any rank)"
    else:
        holm = "indeterminate (needs the p-values of the other registry rows, which this replication does not read)"
    m["holm"] = {"registry_rows_m": n_reg, "p_used": p_cons, "bonferroni_sufficient_alpha": design.ALPHA / n_reg,
                 "status": holm}

    # ------------------------------------------------------------- MDE and verdict
    m["mde"] = {"file": "mde.json", "recorded_at_utc": mde["recorded_at_utc"],
                "oos_criterion_80pct_power": mde["mde_oos_criterion"],
                "oos_and_conservative_b_80pct_power": mde["mde_oos_and_conservative_b"],
                "sigma_u_pct": mde["design"]["sigma_u_baseline_residual_sd_pct"]}
    m["mde_oos_r2"] = mde["mde_oos_criterion"].get("population_incremental_r2")
    m["mde_b"] = mde["mde_oos_criterion"].get("b_pct_per_sd_of_W")
    crit = {
        "oos_r2_positive": bool(m["oos_r2"] > 0),
        "clark_west_p_below_0.05": bool(m["clark_west_p"] is not None and m["clark_west_p"] < design.ALPHA),
        "b_positive": bool(b > 0),
        "b_one_sided_5pct_most_conservative": bool(b > 0 and p_cons < design.ALPHA),
        "subperiod_point_estimates_positive_on_c0": m["subperiods_all_positive"],
        "survives_leave_one_cycle_out": m["loco_survives_all"],
        "holm_across_registry": holm.startswith("pass"),
        "t_above_3_promotion_gate": bool(m["t_b_most_conservative"] > 3.0),
    }
    failed = [k for k, v in crit.items() if not v]
    hard_fail = [k for k in failed if not (k == "holm_across_registry" and holm.startswith("indeterminate"))]
    if not failed:
        verdict = "PASS"
    elif not hard_fail:
        verdict = "INDETERMINATE (all criteria met except Holm, which needs the other registry p-values)"
    else:
        verdict = "FAIL"
    m["threshold_criteria"] = crit
    m["threshold_failed_criteria"] = failed
    m["threshold_verdict"] = verdict
    m["reading_fixed_in_advance"] = (
        "claim level 3: conditional predictability on a Treasury proxy, development sample, author-known period"
        if verdict == "PASS" else
        "the Stevenson-type mechanism does not generalize for this target (spec section 3); see b_intervals and mde"
        if verdict == "FAIL" else "pending Holm")
    m["holdout"] = ("not used: Gate 3 approved an empty holdout window; development sample only; no data line "
                    "dated 2024-01-01 or later was read")
    return m


# ============================================================================= main
def main() -> None:
    SEQUENCE.append({"step": "start", "utc": now()})
    df, audit = features.build()
    pre = {
        "hypothesis": HYP, "recorded_at_utc": now(),
        "decile_history_and_revisions": audit["precondition_decile_history"],
        "holdout_guard": audit["holdout_guard"],
        "audit": {k: v for k, v in audit.items() if k not in ("precondition_decile_history", "holdout_guard")},
    }
    dump("preconditions.json", pre)
    df.drop(columns=["qidx"]).to_csv(os.path.join(HERE, "panel.csv"))
    SEQUENCE.append({"step": "preconditions.json and panel.csv written", "utc": now()})

    mde = mde_simulation(df)
    dump("mde.json", mde)
    SEQUENCE.append({"step": "mde.json written (before any test statistic is computed)", "utc": now()})

    m = registered_test(df, mde, audit)
    SEQUENCE.append({"step": "registered test computed", "utc": now()})

    # ---- labelled sensitivities to judgment calls (never used for the verdict)
    keep = ["n_decision_dates", "first_decision_date", "first_oos_origin", "n_oos", "oos_r2", "clark_west_stat",
            "clark_west_p", "b_hat", "se_b_newey_west", "p_b_newey_west", "se_b_hodrick_1b", "p_b_hodrick_1b",
            "b_hat_january", "se_b_january", "p_b_january", "p_b_most_conservative"]
    sens = {}

    def add(name, d, **kw):
        r = public(core(d, **kw))
        sens[name] = {k: r[k] for k in keep}

    add("standardization_min_obs_4", features.build(std_min_obs=4)[0])
    add("standardization_min_obs_12", features.build(std_min_obs=12)[0])
    add("earnings_year_ago_level_revised_from_2003", features.build(earnings_vintage="vintage_at_t_2003_break")[0])
    add("core_cpi_unrounded_threshold_rule", features.build(c_rule="unrounded")[0])
    add("newey_west_8_lags", df, nw_lags=8)
    m["sensitivity_not_primary"] = sens
    m["n_dates_where_C_differs_under_unrounded_rule"] = int((df["C"] != df["C_unrounded_rule"]).sum())

    out = {"hypothesis": HYP, "replication": "final", "generated_at_utc": now(),
           "sample": "development sample only (origins through 2022-10; targets realized by 2023-12-31)"}
    out.update(m)
    out["preconditions"] = pre["decile_history_and_revisions"]
    out["holdout_guard"] = audit["holdout_guard"]
    out["judgment_calls"] = JUDGMENT_CALLS
    SEQUENCE.append({"step": "sensitivities computed; metrics.json written", "utc": now()})
    out["sequence"] = SEQUENCE
    dump("metrics.json", out)

    show = ["n_decision_dates", "first_decision_date", "first_oos_origin", "n_oos", "oos_r2", "clark_west_stat",
            "clark_west_p", "b_hat", "se_b_newey_west", "p_b_newey_west", "se_b_hodrick_1b", "p_b_hodrick_1b",
            "b_hat_january", "se_b_january", "p_b_january", "p_b_most_conservative", "most_conservative_method",
            "t_b_most_conservative", "ar1_W", "subperiods_all_positive", "loco_survives_all", "mde_oos_r2", "mde_b",
            "threshold_verdict"]
    for k in show:
        print(f"{k}: {out[k]}")


if __name__ == "__main__":
    main()
