"""Shadow replication of H-fiscal_inflation-02 (C2): registered test on the development sample.

Run:  .venv/bin/python run_test.py      (after build_panel.py)
Writes: metrics.json, oos_forecasts.csv

Optional, NOT run by default and not part of metrics.json (each is an unregistered alternative; running one is a
counted trial under the card):  --k-rounded   --ugap-level-in-baseline
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os

import numpy as np
import pandas as pd
import yaml
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
CLONE = os.path.abspath(os.path.join(HERE, "..", ".."))
HYP = "H-fiscal_inflation-02"

HAC_LAGS = 6                 # quarters ("lag at least 6 quarters")
MIN_NONOVERLAP_K0 = 10       # first forecast origin rule (card C1, inherited by C2)
HORIZON_Q = 4                # 12 months in quarterly steps

BASE_MACRO = ["lag_rx12", "slope_2y_3m", "cp", "payroll_12m", "unemp", "cpi_headline_12m", "cpi_core_12m",
              "median_earn_4q", "K", "cpi_energy_12m", "ugapK"]
TEST_TERMS = ["q", "qK"]
FS = ["fs2", "fs3", "fs4", "fs5"]


# ------------------------------------------------------------------------------------------------
def lstsq(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, int]:
    beta, _, rank, _ = np.linalg.lstsq(X, y, rcond=None)
    return beta, int(rank)


def cp_factor(train: pd.DataFrame, apply_to: pd.DataFrame) -> np.ndarray:
    """Cochrane-Piazzesi-type factor: fitted value of mean 2-5y excess return on forward spreads (training rows)."""
    Xt = np.column_stack([np.ones(len(train)), train[FS].to_numpy()])
    g, _ = lstsq(Xt, train["rxbar"].to_numpy())
    Xa = np.column_stack([np.ones(len(apply_to)), apply_to[FS].to_numpy()])
    return Xa @ g


def design(df: pd.DataFrame, cp: np.ndarray, base_cols: list[str], with_test: bool) -> np.ndarray:
    d = df.copy()
    d["cp"] = cp
    cols = base_cols + (TEST_TERMS if with_test else [])
    return np.column_stack([np.ones(len(d))] + [d[c].to_numpy(dtype=float) for c in cols])


def first_origin(df: pd.DataFrame) -> int | None:
    """Row position of the first decision date whose training window holds >= 10 non-overlapping K=0 origins
    with realized targets (greedy earliest-first selection of K=0 origins at least 12 months apart)."""
    chosen, last = [], None
    for i in range(len(df)):
        if df["K"].iat[i] == 0 and (last is None or df["tq"].iat[i] - last >= HORIZON_Q):
            chosen.append(i)
            last = df["tq"].iat[i]
    for i in range(len(df)):
        t = df["date"].iat[i]
        if sum(1 for j in chosen if df["target_date"].iat[j] <= t) >= MIN_NONOVERLAP_K0:
            return i
    return None


def bartlett_lrv(Z: np.ndarray, tq: np.ndarray, lags: int) -> np.ndarray:
    """Newey-West long-run covariance sum (not divided by n); lags follow the calendar-quarter index, so that
    gaps (leave-one-cycle-out) do not turn distant observations into neighbours."""
    S = Z.T @ Z
    pos = {int(t): i for i, t in enumerate(tq)}
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)
        G = np.zeros_like(S)
        for t, i in pos.items():
            j = pos.get(t - lag)
            if j is not None:
                G += np.outer(Z[i], Z[j])
        S += w * (G + G.T)
    return S


def walk_forward(df: pd.DataFrame, base_cols: list[str]) -> dict:
    df = df.reset_index(drop=True)
    i0 = first_origin(df)
    if i0 is None:
        return {"first_oos_origin": None, "n_oos": 0}
    recs, rank_def = [], 0
    for i in range(i0, len(df)):
        t = df["date"].iat[i]
        train = df[df["target_date"] <= t]
        train = train[train.index < i]
        both = pd.concat([train, df.iloc[[i]]])
        cp = cp_factor(train, both)
        y = train["rx12"].to_numpy()
        out = {"date": t, "y": df["rx12"].iat[i], "n_train": len(train), "K": int(df["K"].iat[i])}
        for name, with_test in (("base", False), ("aug", True)):
            X = design(both, cp, base_cols, with_test)
            b, rank = lstsq(X[:-1], y)
            if rank < X.shape[1]:
                rank_def += 1
            out[f"f_{name}"] = float(X[-1] @ b)
        recs.append(out)
    f = pd.DataFrame(recs)
    e0, e1 = f["y"] - f["f_base"], f["y"] - f["f_aug"]
    r2 = 1.0 - float((e1 ** 2).sum() / (e0 ** 2).sum())
    adj = (e0 ** 2 - (e1 ** 2 - (f["f_base"] - f["f_aug"]) ** 2)).to_numpy()
    n = len(adj)
    tq = df["tq"].to_numpy()[i0:]
    lrv = bartlett_lrv((adj - adj.mean()).reshape(-1, 1), tq, HAC_LAGS)[0, 0] / n
    cw = float(adj.mean() / math.sqrt(lrv / n)) if lrv > 0 else float("nan")
    return {"first_oos_origin": df["date"].iat[i0].date().isoformat(), "n_oos": int(n),
            "n_train_at_first_origin": int(f["n_train"].iat[0]), "oos_r2": r2,
            "clark_west_stat": cw, "clark_west_p": float(1.0 - stats.norm.cdf(cw)),
            "mspe_base": float((e0 ** 2).mean()), "mspe_aug": float((e1 ** 2).mean()),
            "cw_adjusted_mean": float(adj.mean()), "n_rank_deficient_fits": int(rank_def),
            "n_oos_K1": int(f["K"].sum()), "forecasts": f}


def combo(beta: np.ndarray, V: np.ndarray, iq: int, iqk: int, df_t: int) -> dict:
    """One-sided tests for b_q > 0 and for the sum b_q + b_qK."""
    se_q = math.sqrt(V[iq, iq])
    se_k = math.sqrt(V[iqk, iqk])
    s = beta[iq] + beta[iqk]
    se_s = math.sqrt(V[iq, iq] + V[iqk, iqk] + 2 * V[iq, iqk])
    tq_, ts = beta[iq] / se_q, s / se_s
    return {"b_q": float(beta[iq]), "se_q": se_q, "t_q": float(tq_),
            "p_one_sided_b_q_gt_0": float(stats.t.sf(tq_, df_t)),
            "b_qK": float(beta[iqk]), "se_qK": se_k, "t_qK": float(beta[iqk] / se_k),
            "b_sum": float(s), "se_sum": se_s, "t_sum": float(ts),
            "p_one_sided_sum_lt_0": float(stats.t.cdf(ts, df_t)),
            "p_one_sided_sum_gt_0": float(stats.t.sf(ts, df_t)), "df": int(df_t)}


def full_sample_inference(df: pd.DataFrame, base_cols: list[str], detail: bool = True) -> dict:
    df = df.reset_index(drop=True)
    cp = cp_factor(df, df)
    X = design(df, cp, base_cols, True)
    Xb = design(df, cp, base_cols, False)
    y = df["rx12"].to_numpy()
    n, k = X.shape
    iq, iqk = k - 2, k - 1
    beta, rank = lstsq(X, y)
    e = y - X @ beta
    XtXi = np.linalg.pinv(X.T @ X)
    tq = df["tq"].to_numpy()
    out: dict = {"n": int(n), "k": int(k), "rank": rank,
                 "r2_aug": float(1 - e @ e / ((y - y.mean()) @ (y - y.mean())))}
    bb, _ = lstsq(Xb, y)
    eb = y - Xb @ bb
    out["r2_base"] = float(1 - eb @ eb / ((y - y.mean()) @ (y - y.mean())))

    # (1) Newey-West, Bartlett, 6 quarterly lags, n/(n-k) small-sample factor, t(n-k) reference distribution
    V_nw = XtXi @ bartlett_lrv(X * e[:, None], tq, HAC_LAGS) @ XtXi * n / (n - k)
    out["newey_west_6q"] = combo(beta, V_nw, iq, iqk, n - k)
    if not detail:
        return out

    # (2) Hodrick (1992) 1B-type covariance: the 12-month residual is split into its four quarterly
    #     holding-period pieces; scores are summed by the calendar quarter in which each piece is realized.
    pieces = df[[f"piece{j}" for j in range(1, 5)]].to_numpy()
    pieces = pieces + ((y - pieces.sum(axis=1)) / 4.0)[:, None]          # exact adding-up (curve rounding)

    def hodrick(resid_pieces: np.ndarray) -> np.ndarray:
        cal: dict[int, np.ndarray] = {}
        for i in range(n):
            for j in range(4):
                c = int(tq[i]) + j + 1
                cal[c] = cal.get(c, np.zeros(k)) + X[i] * resid_pieces[i, j]
        W = np.array(list(cal.values()))
        return XtXi @ (W.T @ W) @ XtXi

    fit = X @ beta
    V_h = hodrick(pieces - fit[:, None] / 4.0)
    out["hodrick_1b"] = combo(beta, V_h, iq, iqk, n - k)
    # information only: textbook null-imposed variant (pieces demeaned, no predictability by any regressor)
    V_h0 = hodrick(pieces - pieces.mean(axis=0))
    out["hodrick_1b_null_imposed_info_only"] = combo(beta, V_h0, iq, iqk, n - k)

    # (3) non-overlapping January regression, classical OLS covariance, t(n-k)
    jan = (df["date"].dt.month == 1).to_numpy()
    Xj, yj = X[jan], y[jan]
    bj, rj = lstsq(Xj, yj)
    ej = yj - Xj @ bj
    nj = int(jan.sum())
    Vj = np.linalg.pinv(Xj.T @ Xj) * (ej @ ej) / (nj - k)
    out["non_overlapping_january"] = combo(bj, Vj, iq, iqk, nj - k)
    out["non_overlapping_january"].update({"n": nj, "rank": rj, "n_K1": int(df.loc[jan, "K"].sum())})

    # IVX (Kostakis-Magdalinos-Stamatogiannis instruments), for signs.
    rz = 1.0 - 1.0 / n ** 0.95
    R = X[:, 1:]
    dR = np.vstack([np.zeros((1, R.shape[1])), np.diff(R, axis=0)])
    Z = np.zeros_like(R)
    for t in range(1, n):
        Z[t] = rz * Z[t - 1] + dR[t]
    Rd, yd = R - R.mean(axis=0), y - y.mean()
    A = np.linalg.pinv(Z.T @ Rd)
    b_ivx = A @ (Z.T @ yd)
    e_ivx = yd - Rd @ b_ivx
    V_ivx = A @ bartlett_lrv(Z * e_ivx[:, None], tq, HAC_LAGS) @ A.T
    ivx = combo(np.concatenate([[0.0], b_ivx]), np.pad(V_ivx, ((1, 0), (1, 0))), iq, iqk, n - k)
    ivx["rho_z"] = rz
    ivx["sign_b_q_positive"] = bool(ivx["b_q"] > 0)
    ivx["sign_sum_nonpositive"] = bool(ivx["b_sum"] <= 0)
    out["ivx"] = ivx

    qv = df["q"].to_numpy()
    out["ar1_q_quarterly"] = float(np.corrcoef(qv[1:], qv[:-1])[0, 1])
    methods = ["newey_west_6q", "hodrick_1b", "non_overlapping_january"]
    worst_q = max(methods, key=lambda m: out[m]["p_one_sided_b_q_gt_0"])
    worst_s = max(methods, key=lambda m: out[m]["p_one_sided_sum_lt_0"])
    out["most_conservative"] = {
        "b_q_gt_0": {"method": worst_q, "p_one_sided": out[worst_q]["p_one_sided_b_q_gt_0"],
                     "t": out[worst_q]["t_q"], "b_q": out[worst_q]["b_q"]},
        "sum_lt_0": {"method": worst_s, "p_one_sided": out[worst_s]["p_one_sided_sum_lt_0"],
                     "t": out[worst_s]["t_sum"], "b_sum": out[worst_s]["b_sum"]},
    }
    out["coefficients_full_sample_ols"] = dict(zip(["const"] + base_cols + TEST_TERMS, [float(b) for b in beta]))
    return out


# ------------------------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k-rounded", action="store_true",
                    help="UNREGISTERED alternative: K from the 12-month core change rounded to one decimal")
    ap.add_argument("--ugap-level-in-baseline", action="store_true",
                    help="UNREGISTERED alternative: add the unweighted gap in levels to the baseline")
    args = ap.parse_args()
    alt = args.k_rounded or args.ugap_level_in_baseline

    df = pd.read_csv(os.path.join(HERE, "panel.csv"), parse_dates=["date", "target_date"])
    assert df["target_date"].max() <= pd.Timestamp("2023-12-31"), "holdout guard"
    df["tq"] = df["date"].dt.year * 4 + (df["date"].dt.month - 1) // 3
    base_cols = list(BASE_MACRO)
    if args.k_rounded:
        df["K"] = df["K_if_rounded_to_1dp"]
        df["qK"], df["ugapK"] = df["q"] * df["K"], df["ugap"] * df["K"]
    if args.ugap_level_in_baseline:
        base_cols = base_cols + ["ugap"]

    wf = walk_forward(df, base_cols)
    fc = wf.pop("forecasts")
    ins = full_sample_inference(df, base_cols)

    # ---- leave-one-policy-cycle-out -------------------------------------------------------------
    cycles = yaml.safe_load(open(os.path.join(CLONE, "governance", "policy_cycles.yaml")))["cycles"]
    loco = []
    for c in cycles:
        s, e = pd.Timestamp(c["start"]), pd.Timestamp(c["end"])
        keep = df[~((df["date"] >= s) & (df["date"] <= e))]
        rec = {"cycle": c["name"], "start": str(c["start"]), "end": str(c["end"]),
               "n_deleted": int(len(df) - len(keep)), "n_remaining": int(len(keep)),
               "n_remaining_K1": int(keep["K"].sum())}
        w = walk_forward(keep, base_cols)
        w.pop("forecasts", None)
        rec.update({k_: w.get(k_) for k_ in ["first_oos_origin", "n_oos", "oos_r2", "clark_west_stat",
                                              "clark_west_p", "n_rank_deficient_fits", "n_oos_K1"]})
        i_ = full_sample_inference(keep, base_cols, detail=False)
        nw = i_["newey_west_6q"]
        rec.update({"b_q": nw["b_q"], "b_qK": nw["b_qK"], "b_sum": nw["b_sum"], "rank": i_["rank"], "k": i_["k"],
                    "nw_p_one_sided_b_q_gt_0": nw["p_one_sided_b_q_gt_0"],
                    "nw_p_one_sided_sum_lt_0": nw["p_one_sided_sum_lt_0"]})
        rec["survives"] = bool(rec["n_oos"] and rec["oos_r2"] > 0 and rec["clark_west_p"] < 0.05
                               and rec["b_q"] > 0 and rec["b_sum"] <= 0)
        loco.append(rec)

    # ---- precondition (documented CE publication dates) -----------------------------------------
    blog = json.load(open(os.path.join(HERE, "build_log.json")))
    ce_dates = blog["ce_documented_release_dates"]
    first_ce = min(ce_dates.values())
    jan_origins = df[df["date"].dt.month == 1]
    n_reg = sum(1 for _ in csv.DictReader(open(os.path.join(CLONE, "hypotheses", "registry.csv"))))
    precondition = {
        "status": "met" if len(jan_origins) >= 10 else "not_met",
        "first_documented_ce_release": first_ce,
        "first_decision_date_with_documented_ce_table": df["date"].iat[0].date().isoformat(),
        "n_non_overlapping_origins_with_documented_ce_table": int(len(jan_origins)),
        "n_non_overlapping_origins_before_first_oos_origin": int(
            (jan_origins["target_date"] <= pd.Timestamp(wf["first_oos_origin"])).sum()),
        "required": 10,
        "documented_ce_release_dates_by_reference_year": ce_dates,
        "reference_years_without_documented_date": blog["ce_reference_years_without_documented_date"],
        "caveats": [
            "The stored archive page documents the dates of the annual Consumer Expenditures news release; "
            "it does not separately document the publication date of the income-quintile tables.",
            "Reference years 1994 and 1995 have no documented release date and are never used as weights.",
            "Quintile values come from the current cx flat file (latest vintage), not from archived first prints.",
        ],
    }

    sign1 = bool(ins["newey_west_6q"]["b_q"] > 0)
    sign2 = bool(ins["newey_west_6q"]["b_sum"] <= 0)
    metrics = {
        "hypothesis_id": HYP,
        "replicator": "shadow",
        "sample": "development (targets realized by 2023-12-31); no observation dated 2024-01-01 or later is read",
        "n_decision_dates": int(len(df)),
        "first_decision_date": df["date"].iat[0].date().isoformat(),
        "last_decision_date": df["date"].iat[-1].date().isoformat(),
        "n_K1_decision_dates": int(df["K"].sum()),
        "K1_decision_dates": [d.date().isoformat() for d in df.loc[df["K"] == 1, "date"]],
        **wf,
        "coefficients": {
            "b_q": ins["newey_west_6q"]["b_q"], "b_qK": ins["newey_west_6q"]["b_qK"],
            "b_q_plus_b_qK": ins["newey_west_6q"]["b_sum"],
            "sign_condition_b_q_gt_0": sign1, "sign_condition_sum_le_0": sign2,
        },
        "inference": ins,
        "most_conservative": ins["most_conservative"],
        "leave_one_cycle_out": loco,
        "loco_all_survive": bool(all(r["survives"] for r in loco)),
        "subperiod_point_estimates": None,
        "subperiod_note": "The C2 card's threshold does not ask for subperiod estimates (the C1 card does); none computed.",
        "holm": {"registry_size": n_reg,
                 "note": "Holm needs the other registered p-value, which this replication does not have. "
                         f"With {n_reg} registered tests the Clark-West p must be below {0.05 / n_reg:.4f} if it is "
                         "the smaller of the two, below 0.05 if it is the larger and the smaller one is rejected."},
        "precondition": precondition,
        "threshold_components": {
            "oos_r2_gt_0": bool(wf["oos_r2"] > 0), "clark_west_p_lt_0_05": bool(wf["clark_west_p"] < 0.05),
            "sign_b_q_gt_0_point": sign1, "sign_sum_le_0_point": sign2,
            "b_q_gt_0_one_sided_5pct_most_conservative": bool(ins["most_conservative"]["b_q_gt_0"]["p_one_sided"] < 0.05),
            "loco_all_survive": bool(all(r["survives"] for r in loco)),
            "holm": "not evaluable here",
        },
        "judgment_calls": json.load(open(os.path.join(HERE, "judgment_calls.json"))),
    }
    name = "metrics.json"
    if alt:
        tag = "_".join(t for t, on in (("k_rounded", args.k_rounded), ("ugap_level", args.ugap_level_in_baseline)) if on)
        name = f"UNREGISTERED_alternative_{tag}.json"
        metrics["UNREGISTERED_ALTERNATIVE"] = tag
    json.dump(metrics, open(os.path.join(HERE, name), "w"), indent=2, default=str)
    if not alt:
        fc.assign(date=fc["date"].dt.date).to_csv(os.path.join(HERE, "oos_forecasts.csv"), index=False)
    print("wrote", name)


if __name__ == "__main__":
    main()
