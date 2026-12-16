"""Wave R1: re-derive the Round 1 diagnosis (spec v4 section 3, D1 to D9) by code, target-free.

Every number comes from a Round 1 run directory, the store (predictors and release dates only), or a target-free
power simulation. No Treasury return is read: features.parquet is opened with explicit non-target columns, and the
recorded unconditional means (D6) are copied from metrics.json, where Round 1 already computed them.
Writes round2/R1/diagnosis.json. Not a trial.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.conductor.common import ROOT

RUNS = {"C1": "experiments/C1/runs/20261216T033935Z", "C2": "experiments/C2/runs/20261216T034055Z",
        "C1x_h15": "experiments/C1x_h15/runs/20261216T035133Z",
        "C2x_residual_core": "experiments/C2x_residual_core/runs/20261216T035223Z"}
OUT = ROOT / "round2/R1/diagnosis.json"
NON_TARGET_COLS = ["W", "W_raw", "C", "K", "q_CE", "payroll_g12", "ur", "core_g12", "cpi_g12", "med_wage_g4",
                   "energy_g12"]


def _m(run: str) -> dict:
    return json.loads((ROOT / RUNS[run] / "metrics.json").read_text())


def _feat(run: str, cols: list[str]) -> pd.DataFrame:
    import pyarrow.parquet as pq
    p = ROOT / RUNS[run] / "features.parquet"
    have = set(pq.read_schema(p).names)
    bad = [c for c in cols if c not in NON_TARGET_COLS]
    if bad:
        raise ValueError(f"_feat: only allow-listed non-target columns may be read: {bad}")
    use = [c for c in cols if c in have]
    return pd.read_parquet(p, columns=use)


def d1_d8_power(run: str) -> dict:
    m = _m(run)
    mde = m["mde"]
    grid = mde["grid"]
    return {"detectable": mde.get("detectable"), "largest_simulated_population_r2": grid[-1][0],
            "power_at_largest": grid[-1][1], "power_target": mde["power_target"],
            "clauses_simulated": mde["detection_rule"],
            "cw_size_at_nominal_critical_value": mde["size_nominal_critical_value"], "alpha": mde["alpha"],
            "critical_value_nominal": mde["critical_value_nominal"], "critical_value_used": mde["critical_value_used"],
            "source": f"{RUNS[run]}/metrics.json -> mde"}


def d2_d3_samples(run: str) -> dict:
    m = _m(run)
    es, wf, des = m["effective_sample"], m["walk_forward"], m["mde"]["design"]
    return {"n_realized_origins": es["n_realized_origins"], "n_nonoverlapping": es["n_nonoverlapping"],
            "n_oos_forecasts": wf["n_test"], "first_training_window": des["train_sizes"][0],
            "n_baseline_regressors": des["n_baseline"],
            "predictor_on_baseline_r2": des["baseline_r2"],
            "baseline_terms": m["design"]["baseline"] if "design" in m else None,
            "nonoverlapping_regression_dof": _nonoverlap_dof(m),
            "oos_r2": wf["oos_r2"], "source": f"{RUNS[run]}/metrics.json"}


def _nonoverlap_dof(m: dict):
    for t in (m.get("coefficients") or {}).get("terms", {}).values():
        no = (t.get("methods") or {}).get("nonoverlap_january") or (t.get("methods") or {}).get("nonoverlap")
        if no and "dof" in no:
            return no["dof"]
        if no and "reference" in no:
            import re
            mm = re.search(r"(\d+) dof", no["reference"])
            if mm:
                return int(mm.group(1))
    return None


def d4_composition() -> dict:
    """C1's predictor W (first-decile minus median weekly earnings growth, sign reversed) against low-wage industry
    employment growth and unemployment, at C1's decision dates (values as of each date from the store)."""
    from src.ingestion.common import read_store
    from src.round2.checks import composition
    f = _feat("C1", ["W_raw", "W"])
    s = read_store()

    def asof(sid: str) -> pd.Series:
        x = s[s.series_id == sid].sort_values("obs_date")
        out = {}
        for d in f.index:
            known = x[x.available_at <= d]
            out[d] = known.set_index("obs_date")["value"] if len(known) else None
        return out

    lh = asof("CES_LH_ALL_EMP_SA")
    ur = asof("CPS_UNEMPLOYMENT_RATE_SA_R2")
    lw_g = pd.Series({d: (np.log(v.iloc[-1] / v.iloc[-13]) * 100 if v is not None and len(v) > 13 else np.nan)
                      for d, v in lh.items()})
    ur_l = pd.Series({d: (v.iloc[-1] if v is not None else np.nan) for d, v in ur.items()})
    # composition() takes 12-step differences of ur; at quarterly dates use the 4-step (12-month) change instead
    ur_d = pd.Series({d: (v.iloc[-1] - v.iloc[-13] if v is not None and len(v) > 13 else np.nan) for d, v in ur.items()})
    x = f["W_raw"].astype(float)
    df = pd.concat([x.rename("x"), lw_g.rename("lw"), ur_l.rename("ur"), ur_d.rename("dur")], axis=1).dropna()
    corr = {"low_wage_LH_employment_growth_12m": float(df.x.corr(df.lw)), "unemployment_rate": float(df.x.corr(df.ur)),
            "unemployment_change_12m": float(df.x.corr(df.dur))}
    flag = any(abs(v) > 0.3 for v in corr.values())
    sub = {}
    for a, b in (("2003", "2007"), ("2008", "2012"), ("2013", "2019"), ("2020", "2023")):
        q = df[(df.index >= f"{a}-01-01") & (df.index <= f"{b}-12-31")]
        sub[f"{a}_{b}"] = {"n": int(len(q)), "corr_unemployment_change_12m": float(q.x.corr(q.dur))}
    rng = np.random.default_rng(20261217)
    boots, n, blk = [], len(df), 8
    for _ in range(2000):
        idx = np.concatenate([np.arange(i, min(i + blk, n)) for i in rng.integers(0, n, size=n // blk + 1)])[:n]
        q = df.iloc[idx]
        boots.append(q.x.corr(q.dur))
    ctrl = _partial_corr(df, f)
    return {"spearman_unemployment_change_12m": float(df.x.corr(df.dur, method="spearman")),
            "by_subperiod": sub, "block_bootstrap_95": [float(np.nanpercentile(boots, 2.5)), float(np.nanpercentile(boots, 97.5))],
            "block_length_quarters": blk, "partial_corr_given_round1_macro_baseline": ctrl,
            "c2_predictor_on_headline_core_energy_r2": _c2_spanning(),"predictor": "C1 W_raw (decile gap, sign reversed: positive = first decile growing slower than median)",
            "n_dates": int(len(df)), "corr": corr, "employed_only": True, "mechanical_cycle_flag": bool(flag),
            "note": "W_raw > 0 means first-decile earnings of full-time employed workers grow more slowly than the median. "
                    "The composition conjecture (low-wage job losses lift the first decile of the still-employed) "
                    "predicts a NEGATIVE correlation of W_raw with the unemployment change.",
            "sources": [f"{RUNS['C1']}/features.parquet (W_raw)", "store CES_LH_ALL_EMP_SA, CPS_UNEMPLOYMENT_RATE_SA_R2"]}


def _partial_corr(df: pd.DataFrame, f: pd.DataFrame) -> float:
    """Correlation of W_raw and the unemployment change after both are residualised on C1's non-target macro baseline
    terms (payroll_g12, ur, core_g12, cpi_g12, med_wage_g4, C) at the same dates."""
    b = _feat("C1", ["payroll_g12", "ur", "core_g12", "cpi_g12", "med_wage_g4", "C"]).reindex(df.index).astype(float)
    q = pd.concat([df[["x", "dur"]], b], axis=1).dropna()
    X = np.column_stack([np.ones(len(q)), q[b.columns].to_numpy()])
    res = lambda v: v - X @ np.linalg.lstsq(X, v, rcond=None)[0]
    return float(np.corrcoef(res(q.x.to_numpy()), res(q.dur.to_numpy()))[0, 1])


def _c2_spanning() -> dict:
    """C2's q_CE regressed on headline, core and energy 12-month CPI inflation alone (non-target columns)."""
    from src.round2.checks import _r2
    f = _feat("C2", ["q_CE", "cpi_g12", "core_g12", "energy_g12"]).dropna().astype(float)
    return {"n": int(len(f)), "r2": _r2(f["q_CE"].to_numpy(), f[["cpi_g12", "core_g12", "energy_g12"]].to_numpy())}


def d5_regimes() -> dict:
    from src.round2.checks import regime_support
    out = {}
    for run, col in (("C1", "C"), ("C2", "K")):
        f = _feat(run, list(dict.fromkeys([col, "C"])))
        c = f[col] if col in f else f["C"]
        c = c[c.index <= "2022-12-31"]          # origins whose 12-month targets are realized before the holdout
        out[run] = {"regime_column": col, **regime_support(c.astype(float), 12)}
    return out


def d6_target() -> dict:
    return {r: {**_m(r)["unconditional_mean_rx12"], "source": f"{RUNS[r]}/metrics.json -> unconditional_mean_rx12"}
            for r in ("C1", "C2")}


def d7_timing() -> dict:
    """Median and maximum documented release lag (days after period end) of each Round 1 input, from the store."""
    from src.ingestion.common import read_store
    s = read_store()
    rows = {}
    for sid, label in [("LE_D1_USUAL_WEEKLY_EARNINGS", "CPS first-decile weekly earnings (C1 predictor, quarterly)"),
                       ("CE_TOTAL_Q1", "CE income-quintile expenditure (C2 weights, annual)"),
                       ("CPI_U_NSA_CORE", "CPI core (aggregate the Fed and market react to; C2 price inputs)"),
                       ("CES_TOTAL_NONFARM_SA", "Employment Situation payrolls (aggregate)"),
                       ("CPS_UNEMPLOYMENT_RATE_SA", "Employment Situation unemployment rate (aggregate)")]:
        x = s[(s.series_id == sid) & s.available_at_rule.isin(["release_calendar", "archived_first_print"])]
        lag = (pd.to_datetime(x.available_at) - pd.to_datetime(x.period_end)).dt.days
        rows[sid] = {"label": label, "n_documented": int(len(x)),
                     "median_lag_days": float(lag.median()) if len(x) else None,
                     "max_lag_days": float(lag.max()) if len(x) else None}
    agg = max(rows[k]["median_lag_days"] for k in ("CPI_U_NSA_CORE", "CES_TOTAL_NONFARM_SA", "CPS_UNEMPLOYMENT_RATE_SA"))
    return {"series": rows,
            "c1_predictor_published_after_monthly_aggregates_of_same_months":
                bool(rows["LE_D1_USUAL_WEEKLY_EARNINGS"]["median_lag_days"] > agg),
            "note": "lags are days after the end of the reference period; a quarterly series released N days after "
                    "quarter end comes after the monthly aggregates for every month of that quarter"}


def d9_contamination() -> dict:
    from src.round2.checks import touched_target_windows
    t = touched_target_windows()
    return {"earliest_estimation_touched_window": t["earliest_window_start"],
            "computed_in_memory_only_from": t.get("computed_in_memory_only_from"),
            "ruling": t.get("ruling"), "n_saved_files_scanned": t.get("files_scanned")}


def power_by_lever(n_sims: int = 400, seed: int = 20261217) -> list[dict]:
    """Target-free MDEs of the full Round 2 threshold for the design levers of section 5.2, holding the predictor's
    monthly persistence and a three-term core baseline fixed. Cycles: twelve equal LOCO blocks across the scored span
    (a stand-in for dated cycles; the card designs use dated cycles). Family of five."""
    from src.round2.power import R2Design, power_gate
    rows = []
    levers = [
        ("Round 1 like: quarterly 2001-2023, 12-month horizon", 88, 40, 4, 0.68, 4, 6),
        ("monthly 2001-2023, 12-month horizon", 264, 120, 12, 0.9, 12, 6),
        ("monthly 2001-2023, 3-month horizon", 273, 120, 3, 0.9, 3, 6),
        ("monthly 2001-2023, 1-month horizon", 275, 120, 1, 0.9, 1, 6),
        ("monthly 1972-2023, 3-month horizon", 621, 120, 3, 0.9, 3, 12),
        ("monthly 1972-2023, 1-month horizon", 623, 120, 1, 0.9, 1, 12),
    ]
    for name, N, ft, h, rho, step, ncyc in levers:
        span = N - ft
        edges = np.linspace(ft, N, ncyc + 1).astype(int)
        cycles = tuple((int(a), int(b)) for a, b in zip(edges[:-1], edges[1:]))
        thirds = np.linspace(0, N, 4).astype(int)
        d = R2Design(n_origins=N, first_test=ft, horizon=h, predictor_ar1=rho, nonoverlap_step=step, n_baseline=3,
                     baseline_ar1=0.9, baseline_r2=0.3, cycles=cycles, subperiods=tuple(zip(thirds[:-1], thirds[1:])),
                     family_size=5)
        g = power_gate(d, plausible_oos_r2=None, n_sims=n_sims, seed=seed)
        from src.round2.power import beta_for, effect_map, incremental_r2
        one = R2Design(**{**d.__dict__, "horizon": 1, "nonoverlap_step": 1})
        # one-month return in the h-design's DGP: r = (b/h) x + eps, Var(eps) = 1/h; rescaled to unit noise that is
        # the h = 1 design with coefficient b / sqrt(h)
        eq1 = (incremental_r2(beta_for(g["mde_incremental_population_r2"], g["effect_map"]) / np.sqrt(h), effect_map(one))
               if g["mde_reached"] else None)
        last = g["scanned"][-1]
        rows.append({"lever": name, "n_origins": N, "first_test": ft, "horizon": h, "predictor_ar1": rho,
                     "scored_origins": span, "loco_blocks": ncyc, "mde_incremental_population_r2":
                         g["mde_incremental_population_r2"], "mde_median_oos_r2": g["mde_median_oos_r2"],
                     "mde_reached": g["mde_reached"], "scan_stop": last["incremental_population_r2"],
                     "power_at_scan_stop": last["power_all"],
                     "binding_clause_at_scan_stop": min(("wf_cw", "coef_t3", "subperiods", "loco"),
                                                        key=lambda c: last[f"power_{c}"]),
                     "mde_one_month_equivalent_r2": eq1, "n_sims": n_sims,
                     "simplifications": "equal LOCO blocks instead of dated cycles; full-baseline clause off; "
                                        "Gaussian homoskedastic shocks; three core terms and family of five (Round 2 "
                                        "settings, also in the Round 1 like row)"})
    return rows


def main() -> int:
    out = {"wave": "R1", "reads_targets": False,
           "reads_targets_note": "no statistic uses a target; the D9 scan (checks.touched_target_windows) opens saved "
                                 "Round 1 files with rx* columns only to find which dates have values (ruling R1-1: not a "
                                 "trial)", "runs": RUNS,
           "D1_D8_power": {r: d1_d8_power(r) for r in ("C1", "C2")},
           "D2_D3_samples_and_baselines": {r: d2_d3_samples(r) for r in ("C1", "C2")},
           "D4_composition": d4_composition(),
           "D5_regimes": d5_regimes(),
           "D6_target": d6_target(),
           "D7_timing": d7_timing(),
           "D9_contamination": d9_contamination(),
           "power_by_design_lever": power_by_lever()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
