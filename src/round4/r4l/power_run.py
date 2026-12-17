"""R4-L power gate run, design version 1 (Wave R3 task D). A logged design-version power run on the real predictor.

    python -m src.round4.r4l.power_run [--n-sims 1000] [--workers 4] [--seed 20261217]

Refuses unless require_gate("G_cards", "R4-L") passes. Reads no outcome of the forward test (nothing after 2019Q4
exists in the store). Steps:

1. Design. The forward universe (2027Q1 cells) is proxied by the most recent pre-2020 base, 2017Q1: every cell that
   passes the card's base filter at 2017Q1 (base information only), with the card's weights (base Emp(A03),
   winsorised at p99, 5 percent exposure-unit cap). States not current in R2026Q4 for a long time (AK latest 2016Q2,
   MI latest 2021Q4) are excluded because their 2027Q1 and 2029Q1 cannot be expected. Regressors: exposure
   (lm_aioe_naics4_std, standardised over 244 private units) plus the core baseline.
2. Statistic. The stacked regression of (Y, P) with exposure and baseline fully interacted with the equation
   indicator gives beta_young - beta_placebo = the coefficient of the single regression of D = Y - P on the same
   regressors, with identical CR2 standard errors and identical Satterthwaite df (the stacked CR2 adjustment is
   block-diagonal with two copies of each cluster block; the df Gram matrix doubles, leaving the df ratio
   unchanged). This exact equivalence is shown numerically on a subset (check_equivalence) and in tests.
3. Pass rule (card): under each registered SE (a) two-way exposure unit x state, (b) exposure unit, (c) NAICS3,
   all CR2, t below the 0.00135 quantile of t(df_Satterthwaite) and one-sided p < 0.01; and, dropping in turn each
   of the five exposure units with the largest weighted leverage (share of weighted residual exposure variation),
   t < -2.0 under the most conservative of the three SEs.
4. Noise (registered): unit-block wild bootstrap of real baseline residuals. Each draw takes the D residual vector
   of one randomly chosen historical window (base 2005..2017, residualised on the core baseline WITHOUT exposure,
   src.round4.r4l.calib), matched to the design cells, and multiplies every NAICS3 block (which nests the exposure
   units) by an independent Rademacher sign. This keeps the real within-unit and within-NAICS3 dependence, the real
   heteroskedasticity and window-to-window scale, and makes the noise mean zero (no historical exposure-outcome
   relation enters the power). Design cells with no residual in the drawn window take their own residual from the
   nearest window in which they are observed.
5. Searches (rule 2): plausible effect 0.02 (registered-sign scale; the card's -0.02) and MDE by bisection to
   rules.power.mde_tolerance; required power = 0.8 + MC margin at n_sims. Sensitivity (rule 4), 1,000 draws each.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src.round4.common import head_sha, root, rules, sha256_file, utc_now
from src.round4.power import gate_check, required_power, separate_searches
from src.round4.r4l.cells import (build_window, concordance, design_matrix, exposure_units, load_extracts)
from src.round4.r4l.cr2 import CR2Design, cr2_generic

DESIGN_BASE_YEAR = 2017
EXCLUDE_STATES = {"02": "AK (latest quarter 2016Q2 in R2026Q4)", "26": "MI (latest quarter 2021Q4 in R2026Q4)"}
Q_PASS = 0.00135
P_MAX = 0.01
LOO_T = -2.0
N_LOO = 5
SES = ("twoway", "unit", "naics3")
OUT = "round4/power/R4-L/v1_power.json"
LOG = "round4/power_log.tsv"
CAL_CACHE = "data/cache/r4l/calibration_residuals.parquet"


def clusterings(c: pd.DataFrame) -> dict:
    return {"twoway": ("twoway", c.unit.to_numpy(), c.state.to_numpy()), "unit": c.unit.to_numpy(),
            "naics3": c.naics3.to_numpy()}


def leverage(c: pd.DataFrame, X: np.ndarray) -> pd.Series:
    """Unit shares of weighted residual exposure variation (exposure residualised on the baseline, card weights)."""
    w = c.w.to_numpy()
    sw = np.sqrt(w)
    Z = X[:, 1:] * sw[:, None]
    xt = X[:, 0] * sw
    r = xt - Z @ np.linalg.lstsq(Z, xt, rcond=None)[0]
    contrib = pd.Series(r ** 2, index=c.index).groupby(c.unit).sum()
    return (contrib / contrib.sum()).sort_values(ascending=False)


class Design:
    """Full design plus the five leave-one-unit-out designs for one exposure vector."""

    def __init__(self, cells: pd.DataFrame, df: bool = True):
        self.c = cells.reset_index(drop=True)
        X, self.cols = design_matrix(self.c, with_exposure=True)
        self.X = X
        self.x = X[:, 0]
        w = self.c.w.to_numpy()
        self.full = CR2Design(X, w, clusterings(self.c), df=df)
        self.lev = leverage(self.c, X)
        self.top = list(self.lev.index[:N_LOO])
        self.loo = []
        for u in self.top:
            keep = (self.c.unit != u).to_numpy()
            ck = self.c[keep]
            Xk, _ = design_matrix(ck, with_exposure=True)
            self.loo.append((keep, CR2Design(Xk, ck.w.to_numpy(), clusterings(ck), df=False)))
        self.eff_units = float(1 / (self.lev ** 2).sum())
        if df:
            self.crit = {k: float(stats.t.ppf(Q_PASS, self.full.df[k])) for k in SES}

    def test(self, D: np.ndarray) -> dict:
        """D: n x R outcome matrix. Returns pass flags and estimates."""
        f = self.full.fit(D)
        t = {k: f["b"] / f[f"se_{k}"] for k in SES}
        main = np.all([t[k] < self.crit[k] for k in SES], axis=0)
        pv = np.all([stats.t.cdf(t[k], self.full.df[k]) < P_MAX for k in SES], axis=0)
        loo_ok = np.ones(D.shape[1], bool)
        for keep, d in self.loo:
            g = d.fit(D[keep])
            tmax = np.max([g["b"] / g[f"se_{k}"] for k in SES], axis=0)
            loo_ok &= tmax < LOO_T
        return {"pass": main & pv & loo_ok, "main": main, "p": pv, "loo": loo_ok, "b": f["b"], "t": t}


class Noise:
    def __init__(self, cells: pd.DataFrame, resid: pd.DataFrame, col: str = "rD"):
        key = ["state", "ind_level", "industry"]
        years = sorted(resid.base_year.unique())
        idx = pd.MultiIndex.from_frame(cells[key].astype(str))
        M = np.full((len(cells), len(years)), np.nan)
        for j, y in enumerate(years):
            r = resid[resid.base_year == y].copy()
            r[key] = r[key].astype(str)
            M[:, j] = r.set_index(key)[col].reindex(idx).to_numpy()
        self.observed_share = float(np.isfinite(M).mean())
        self.never = int((~np.isfinite(M)).all(1).sum())
        yrs = np.array(years)
        for i in np.flatnonzero(~np.isfinite(M).all(1)):
            ok = np.flatnonzero(np.isfinite(M[i]))
            if len(ok) == 0:
                continue
            for j in np.flatnonzero(~np.isfinite(M[i])):
                M[i, j] = M[i, ok[np.argmin(np.abs(yrs[ok] - yrs[j]))]]
        if self.never:
            # cells never observed with an end value: residual of a random observed cell of the same unit, same window
            rng = np.random.default_rng(1)
            units = cells.unit.to_numpy()
            for i in np.flatnonzero(~np.isfinite(M).any(1)):
                pool = np.flatnonzero((units == units[i]) & np.isfinite(M).all(1))
                if len(pool) == 0:
                    pool = np.flatnonzero(np.isfinite(M).all(1))
                M[i] = M[rng.choice(pool)]
        self.M = M
        self.years = years
        self.block = pd.factorize(cells.naics3)[0]
        self.nb = int(self.block.max()) + 1

    def draw(self, rng: np.random.Generator, R: int, mult: str = "rademacher", window: int | None = None):
        k = rng.integers(0, self.M.shape[1], R) if window is None else np.full(R, window)
        if mult == "rademacher":
            eta = rng.choice([-1.0, 1.0], size=(self.nb, R))
        elif mult == "t4":
            eta = rng.standard_t(4, size=(self.nb, R)) / math.sqrt(2.0)
        else:
            raise ValueError(mult)
        return self.M[:, k] * eta[self.block]


def power_at(design: Design, noise: Noise, theta: float, n: int, seed: int, mult="rademacher", window=None,
             flip_third: bool = False, batch: int = 250) -> dict:
    rng = np.random.default_rng(seed)
    hits = {"pass": 0, "main": 0, "p": 0, "loo": 0}
    bs = []
    done = 0
    units = design.c.unit.to_numpy()
    uu = np.unique(units)
    while done < n:
        R = min(batch, n - done)
        E = noise.draw(rng, R, mult, window)
        if flip_third:
            sgn = np.ones((len(uu), R))
            for r in range(R):
                sgn[rng.permutation(len(uu))[: len(uu) // 3], r] = -1
            eff = sgn[np.searchsorted(uu, units)]
        else:
            eff = 1.0
        D = -theta * design.x[:, None] * eff + E
        res = design.test(D)
        for k in hits:
            hits[k] += int(res[k].sum())
        bs.append(-res["b"])
        done += R
    bs = np.concatenate(bs)
    return {"power": hits["pass"] / n, "median_effect": float(np.median(bs)), "mean_effect": float(bs.mean()),
            "sd_effect": float(bs.std()), "clause_rates": {k: hits[k] / n for k in ("main", "p", "loo")},
            "n_draws": n}


# ---------------------------------------------------------------------------- predictor bootstrap (rule 4)
def boot_exposure(units: pd.DataFrame, rng) -> pd.Series:
    """Sector-block bootstrap of the residual of unit exposure on unit controls (sector FE, RTI, log wage; OEWS
    employment weights), added back to the fitted part and restandardised over the 244 units."""
    w = units.emp_total.to_numpy(float)
    S = pd.get_dummies(units.sector, dtype=float).to_numpy()
    Z = np.column_stack([S, units.rti, units.log_wage])
    sw = np.sqrt(w)
    x = units.x_std.to_numpy()
    beta = np.linalg.lstsq(Z * sw[:, None], x * sw, rcond=None)[0]
    fit = Z @ beta
    res = x - fit
    secs = units.sector.to_numpy()
    groups = [np.flatnonzero(secs == s) for s in np.unique(secs)]
    pick = rng.integers(0, len(groups), len(groups))
    pool = np.concatenate([res[groups[k]] for k in pick])
    xb = fit + pool[rng.integers(0, len(pool), len(x))]
    mu = np.average(xb, weights=w)
    sd = math.sqrt(np.average((xb - mu) ** 2, weights=w))
    return pd.Series((xb - mu) / sd, index=units.unit.to_numpy())


def _boot_worker(args):
    cells, units, resid, theta, seeds = args
    noise = Noise(cells, resid)
    out = []
    for s in seeds:
        rng = np.random.default_rng(s)
        xb = boot_exposure(units, rng)
        c = cells.copy()
        c["x_std"] = c.unit.map(xb).to_numpy()
        d = Design(c)
        r = power_at(d, noise, theta, 1, s + 1, batch=1)
        out.append((r["power"], r["median_effect"], d.eff_units, d.full.df["twoway"]))
    return out


def boot_predictor_power(cells, units, resid, theta, n, seed, workers):
    seeds = [seed + 7 + 1000 * i for i in range(n)]
    chunks = [seeds[i::workers] for i in range(workers)]
    res = []
    with cf.ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_boot_worker, [(cells, units, resid, theta, ch) for ch in chunks]):
            res.extend(r)
    arr = np.array(res)
    return {"power": float(arr[:, 0].mean()), "n_draws": len(res), "median_effect": float(np.median(arr[:, 1])),
            "eff_units_median": float(np.median(arr[:, 2])), "df_twoway_median": float(np.median(arr[:, 3]))}


# ---------------------------------------------------------------------------- equivalence check
def check_equivalence(cells: pd.DataFrame, resid: pd.DataFrame, n_states: int = 8, n_draws: int = 5,
                      seed: int = 5) -> dict:
    """Stacked (Y, P) regression with full interaction, explicit-matrix CR2 (cr2_generic), against the fast D
    regression (CR2Design), on a subset of states."""
    st = sorted(cells.state.unique())[:n_states]
    c = cells[cells.state.isin(st)].reset_index(drop=True)
    X, _ = design_matrix(c, with_exposure=True)
    w = c.w.to_numpy()
    fast = CR2Design(X, w, clusterings(c))
    nY, nP = Noise(c, resid, "rY"), Noise(c, resid, "rP")
    rng = np.random.default_rng(seed)
    n, K = X.shape
    Xs = np.block([[X, np.zeros_like(X)], [np.zeros_like(X), X]])
    ws = np.concatenate([w, w])
    con = np.zeros(2 * K)
    con[0], con[K] = 1, -1
    cl2 = {"twoway": ("twoway", np.tile(c.unit, 2), np.tile(c.state, 2)), "unit": np.tile(c.unit, 2),
           "naics3": np.tile(c.naics3, 2)}
    maxdiff = {"b": 0.0, **{f"se_{k}": 0.0 for k in SES}, **{f"df_{k}": 0.0 for k in SES}}
    for i in range(n_draws):
        k = int(rng.integers(0, nY.M.shape[1]))
        eta = rng.choice([-1.0, 1.0], nY.nb)[nY.block]
        Y = -0.02 * X[:, 0] + nY.M[:, k] * eta
        P = nP.M[:, k] * eta
        f = fast.fit(Y - P)
        for name in SES:
            g = cr2_generic(Xs, ws, np.concatenate([Y, P]), cl2[name], con, df=(i == 0))
            maxdiff["b"] = max(maxdiff["b"], abs(g["b"] - f["b"]))
            maxdiff[f"se_{name}"] = max(maxdiff[f"se_{name}"], abs(g["se"] / f[f"se_{name}"] - 1))
            if i == 0:
                maxdiff[f"df_{name}"] = abs(g["df"] / fast.df[name] - 1)
    return {"states": st, "n_cells": int(n), "n_draws": n_draws, "max_abs_diff_b": maxdiff["b"],
            "max_rel_diff": {k: v for k, v in maxdiff.items() if k != "b"},
            "agree": bool(maxdiff["b"] < 1e-10 and all(v < 1e-8 for k, v in maxdiff.items() if k != "b"))}


# ---------------------------------------------------------------------------- main
def run(n_sims: int | None, seed: int, workers: int, dev_synthetic: bool = False, dev_sens: int | None = None) -> dict:
    from src.round4.contract import contract_status, refuse_unless_clean
    from src.round4.gate import require_gate
    t0 = time.time()
    rt = root()
    # Refusal, not warning (close-out E11): a record-writing run needs a clean tree; the real check result is stored.
    run_contract = contract_status(rt) if dev_synthetic else refuse_unless_clean(rt)
    R = rules(rt)
    P = R["power"]
    n_sims = n_sims or P["n_sims"]
    gate = require_gate("G_cards", "R4-L", rt)
    units = exposure_units(rt)
    if dev_synthetic:       # code-path test only: random predictor, nothing written to the record or the log
        units["x_std"] = np.random.default_rng(99).standard_normal(len(units))
    conc = concordance(rt)
    q = load_extracts(rt)
    cells, counts = build_window(q, DESIGN_BASE_YEAR, units, conc, states_exclude=set(EXCLUDE_STATES))
    resid = pd.read_parquet(rt / CAL_CACHE)
    excluded_weight = None
    allc, _ = build_window(q, DESIGN_BASE_YEAR, units, conc)
    excluded_weight = float(allc.loc[allc.state.isin(EXCLUDE_STATES), "eA03"].sum() / allc.eA03.sum())
    d = Design(cells)
    noise = Noise(cells, resid)
    req = required_power(P["target"], n_sims, P["mc_confidence"])
    plaus = 0.02
    ev = lambda th: power_at(d, noise, th, n_sims, seed + 2)
    grid = [0.0025, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.04, 0.05, 0.06, 0.08, 0.1, 0.13, 0.16, 0.2, 0.3]
    srch = separate_searches(ev, plaus, req, grid, P["mde_tolerance"])
    th = srch["at_plausible"]["theta"]
    at = {f"{e:.3f}": ev(e) for e in (0.02, 0.03, 0.015)}
    sd = P["sensitivity_draws"] if not (dev_synthetic and dev_sens) else dev_sens
    sens = {}
    sens["registered"] = {**(srch["at_plausible"] if sd == n_sims else ev(th)),
                          "description": "as registered (NAICS3-block Rademacher wild bootstrap of real residuals)"}
    sens["student_t4"] = {**power_at(d, noise, th, sd, seed + 2, mult="t4"),
                          "description": "NAICS3-block multipliers Student t, 4 df, unit variance (fat-tailed block "
                                         "shocks) on the real residuals"}
    sens["block_bootstrap_predictor"] = {**boot_predictor_power(cells, units, resid, th, sd, seed, workers),
                                         "description": "sector-block bootstrap of the residual of the real unit "
                                         "exposure on sector FE, RTI and log wage, added to its fitted part and "
                                         "restandardised; design, df, leverage list and leave-out set rebuilt "
                                         "per draw"}
    sens["persistent_baseline"] = {**power_at(d, noise, th, sd, seed + 2, window=len(noise.years) - 1),
                                   "description": "the most recent real residual cross-section (base 2017Q1 -> "
                                   "2019Q1) persists into the forward window (no window mixing), NAICS3-block "
                                   "Rademacher signs"}
    sens["sign_flip_third"] = {**power_at(d, noise, th, sd, seed + 2, flip_third=True),
                               "description": "effect sign flipped for a random third of exposure units each draw"}
    for k, v in sens.items():
        v["gating"] = k in P["sensitivity_gating"]
    min_p = P["sensitivity_min_power"]
    eq = check_equivalence(cells, resid)
    mde = srch["mde_theta"]
    rec = {
        "card": "R4-L", "design_version": 1, "kind": "r4l_cr2_cross_section", "n_sims": n_sims, "seed": seed,
        "generated_utc": utc_now(), "gate": gate, "elapsed_seconds": None,
        **srch,
        "power_at_effects": at,
        "sensitivity": {"scenarios": sens, "gating": P["sensitivity_gating"], "min_power_non_registered": min_p,
                        "passes": all(sens[s]["power"] >= (req if s == "registered" else min_p)
                                      for s in P["sensitivity_gating"])},
        "effect_units": "theta = effect magnitude in log points per 1 SD of exposure on the registered (negative) "
                        "sign scale; the card's plausible -0.02 is theta 0.02",
        "design": {"proxy": "2017Q1 base cells and weights as proxy for the 2027Q1 universe (base filter only)",
                   "states_excluded": EXCLUDE_STATES, "excluded_states_share_of_base_A03": excluded_weight,
                   **counts, "n_cells": int(len(cells)), "n_regressors": int(d.X.shape[1]),
                   "clusters": {k: v for k, v in d.full.n_clusters.items()},
                   "satterthwaite_df": d.full.df, "t_crit_0.00135": d.crit,
                   "effective_independent_units": d.eff_units,
                   "effective_units_rule": "1 / sum of squared exposure-unit shares of weighted residual exposure "
                                           "variation (exposure residualised on the core baseline, card weights)",
                   "top_leverage_units": [{"unit": u, "title": units.set_index("unit").NAICS_TITLE[u],
                                           "share": float(d.lev[u])} for u in d.lev.index[:10]],
                   "leave_out_units": d.top,
                   "max_unit_weight_share": float(cells.groupby("unit").w.sum().max() / cells.w.sum())},
        "noise": {"method": "NAICS3-block wild (Rademacher) bootstrap of real D residuals from a random historical "
                            "window (base 2005..2017), residualised on the core baseline without exposure",
                  "windows": noise.years, "observed_share": noise.observed_share,
                  "cells_never_observed": noise.never, "calibration": "round4/power/R4-L/calibration.json"},
        "statistic_equivalence": {"claim": "stacked (Y,P) fully interacted regression == regression of D = Y - P "
                                           "(coefficient, CR2 SEs and Satterthwaite df identical)", **eq},
        "pass_rule": {"t_quantile": Q_PASS, "p_one_sided": P_MAX, "loo_t": LOO_T, "n_loo": N_LOO, "ses": SES},
        "forward": {"periods_needed_quarters": 8, "base": "2027Q1", "end": "2029Q1",
                    "publication_lag": "three quarters (QWI 101); 2029Q1 expected in R2029Q4 (Oct-Dec 2029)",
                    "verdict_date_if_t_reg_2026_12_17": "2029-12-10",
                    "release_facts": "round4/facts/qwi_release_lags.json"},
        "inputs_sha256": {p: sha256_file(rt / p) for p in (
            "round4/cards/R4-L.yaml", "round4/exposure/industry_exposure_naics4.csv",
            "round4/exposure/concordance_oews2022_naics4_to_qwi.csv", "round4/power/R4-L/qwi_manifest.json",
            "round4/power/R4-L/calibration.json", CAL_CACHE, "round4/rules.yaml", "uv.lock",
            "src/round4/r4l/power_run.py", "src/round4/r4l/cr2.py", "src/round4/r4l/cells.py",
            "src/round4/r4l/calib.py", "src/round4/power.py")},
        "commit_at_run": head_sha(rt),
        "run_contract": run_contract,
    }
    if dev_synthetic:
        rec["DEV_SYNTHETIC_PREDICTOR"] = True
        (Path("/tmp") / "r4l_dev_power.json").write_text(json.dumps(rec, indent=1, default=str))
        return rec
    chk = gate_check(rec, R)
    rec["gate_check"] = chk
    rec["passes"] = chk["passes"]
    rec["elapsed_seconds"] = round(time.time() - t0, 1)
    (rt / OUT).write_text(json.dumps(rec, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
                          + "\n")
    log = rt / LOG
    if not log.exists():
        log.write_text("utc\tcard\tdesign_version\tkind\trecord\tn_sims\tseed\tpower_at_plausible\trequired_power\t"
                       "mde\tpasses\tcommit\tnote\n")
    with open(log, "a") as f:
        f.write("\t".join(map(str, [rec["generated_utc"], "R4-L", 1, rec["kind"], OUT, n_sims, seed,
                                    round(rec["power_at_plausible"], 4), round(req, 4),
                                    None if mde is None else round(mde, 4), rec["passes"], rec["commit_at_run"],
                                    f"real predictor; clean tree checked at start (commit {run_contract['commit'][:10]})"])) + "\n")
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-sims", type=int)
    ap.add_argument("--seed", type=int, default=20261217)
    ap.add_argument("--dev-synthetic-x", action="store_true",
                    help="random predictor; code-path test only, writes /tmp/r4l_dev_power.json, logs nothing")
    ap.add_argument("--dev-sens-draws", type=int)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2)))
    a = ap.parse_args(argv)
    if a.dev_sens_draws and not a.dev_synthetic_x:
        raise SystemExit("--dev-sens-draws only with --dev-synthetic-x")
    rec = run(a.n_sims, a.seed, a.workers, a.dev_synthetic_x, a.dev_sens_draws)
    print(json.dumps({k: rec.get(k) for k in ("power_at_plausible", "required_power", "mde_theta", "passes",
                                          "power_at_effects")}, indent=1, default=str))
    print(json.dumps({k: v["power"] for k, v in rec["sensitivity"]["scenarios"].items()}))
    print(json.dumps(rec["design"], indent=1, default=str)[:3000])
    print(json.dumps(rec["statistic_equivalence"], default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
