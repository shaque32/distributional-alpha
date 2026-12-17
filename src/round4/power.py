"""Round 4 power gate (SPEC_R4 s5.3), wrapping the Round 3 panel simulator without changing it.

Fixes and additions:
  rule 2  `separate_searches`: power at the plausible effect and the MDE come from two searches. The plausible scan
          keeps going until the MEDIAN simulated effect reaches the plausible value, then bisects; it never stops at
          the first passing grid point (Round 3 correction C1). The MDE is bisected to rules.power.mde_tolerance
          (correction C2). If the scan runs out of grid, `at_plausible` carries a note and `gate_check` refuses.
  rule 4  sensitivity scenarios (registered, student_t4, block_bootstrap_predictor, persistent_baseline,
          sign_flip_third), 1,000 draws each from rules.yaml; pass needs the required power in the registered
          scenario and >= rules.power.sensitivity_min_power under student_t4 and block_bootstrap_predictor.
  rule 6  `realised_upper_bound`: one-sided 95% upper bound on the registered-sign effect under each registered
          standard error, mapped to effect units.
  panel   `PanelSimR4` (Round 3 PanelSim plus shock distribution, predictor bootstrap, persistent baselines and a
          sign flip) and `panel_power_gate`.
  cross   `LongDiffDesign` / `LongDiffSim` / `longdiff_power_gate`: stacked cross-sectional long differences
          (cells = industry x state, windows = forward-window start dates), predictor assigned at the industry
          level, time (or state x time) fixed effects, two-way clustered SE (industry and time) and industry-
          clustered SE; effective independent units = number of industries.
  rule 3  `return_spread_power` / `years_for_power`: a monthly spread simulated in calendar time with a factor
          structure taken from a covariance matrix of (spread, factors) passed in; no exposure input.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field, replace

import numpy as np
from scipy import stats

from src.round3.panel_power import CLAUSES, GRID, PanelDesign, PanelSim, _ar1_filter

GATING_DEFAULT = ("registered", "student_t4", "block_bootstrap_predictor")
SCENARIOS = ("registered", "student_t4", "block_bootstrap_predictor", "persistent_baseline", "sign_flip_third")


def required_power(target: float, n_sims: int, mc_confidence: float) -> float:
    z = float(stats.norm.ppf(mc_confidence))
    return min(target + z * math.sqrt(target * (1 - target) / n_sims), 1 - 1 / n_sims)


def _draw(rng: np.random.Generator, shape, dist: str) -> np.ndarray:
    if dist == "normal":
        return rng.standard_normal(shape)
    if dist == "t4":
        return rng.standard_t(4, shape) / math.sqrt(2.0)       # unit variance
    raise ValueError(dist)


# =============================================================================================== rule 2 searches
def separate_searches(evaluate, plausible: float, required: float, grid, mde_tol: float,
                      plausible_tol: float | None = None, max_iter: int = 60) -> dict:
    """evaluate(theta) -> dict with 'power' and 'median_effect' (median simulated effect in the plausible units).
    theta is the population effect parameter, increasing in effect. Returns the two searches separately."""
    grid = sorted(float(g) for g in grid if g > 0)
    plausible_tol = mde_tol / 10 if plausible_tol is None else plausible_tol
    cache: dict = {}

    def at(th):
        th = round(float(th), 10)
        if th not in cache:
            cache[th] = {"theta": th, **evaluate(th)}
        return cache[th]

    # ---- plausible: scan until median effect >= plausible, then bisect on the median effect
    lo, hi, scanned = 0.0, None, []
    for g in grid:
        pt = at(g)
        scanned.append(g)
        if pt["median_effect"] >= plausible:
            hi = g
            break
        lo = g
    if hi is None:
        plaus = {**at(grid[-1]), "note": "median simulated effect did not reach the plausible value within the grid"}
        p_search = {"converged": False, "scanned": scanned}
    else:
        it = 0
        while hi - lo > plausible_tol and it < max_iter:
            mid = (lo + hi) / 2
            if at(mid)["median_effect"] < plausible:
                lo = mid
            else:
                hi = mid
            it += 1
        plaus = dict(at(hi))
        p_search = {"converged": hi - lo <= plausible_tol, "lo": lo, "hi": hi, "tol": plausible_tol,
                    "iterations": it, "scanned": scanned,
                    "median_effect_lo": at(lo)["median_effect"] if lo > 0 else None}
    # ---- MDE: scan until power >= required, then bisect on power to mde_tol
    lo, hi, scanned = 0.0, None, []
    for g in grid:
        pt = at(g)
        scanned.append(g)
        if pt["power"] >= required:
            hi = g
            break
        lo = g
    if hi is None:
        mde, m_search = None, {"converged": False, "scanned": scanned, "grid_top": grid[-1],
                               "note": "required power not reached within the grid: MDE above grid top"}
    else:
        it = 0
        while hi - lo > mde_tol and it < max_iter:
            mid = (lo + hi) / 2
            if at(mid)["power"] >= required:
                hi = mid
            else:
                lo = mid
            it += 1
        mde = dict(at(hi))
        m_search = {"converged": hi - lo <= mde_tol, "lo": lo, "hi": hi, "tol": mde_tol, "iterations": it,
                    "scanned": scanned, "power_at_lo": at(lo)["power"] if lo > 0 else None}
    curve = sorted(cache.values(), key=lambda r: r["theta"])
    mono = all(a["power"] <= b["power"] + 1e-12 for a, b in zip(curve, curve[1:]))
    return {"plausible": plausible, "required_power": required, "at_plausible": plaus,
            "power_at_plausible": plaus["power"], "plausible_search": p_search, "mde": mde,
            "mde_theta": mde["theta"] if mde else None, "mde_search": m_search, "curve": curve,
            "power_monotone_on_curve": mono}


def gate_check(rec: dict, R: dict | None = None) -> dict:
    """Code check of a Round 4 power record. A record whose at_plausible carries a note is invalid (C1)."""
    probs = []
    P = (R or {}).get("power", {})
    ap = rec.get("at_plausible") or {}
    if "note" in ap:
        probs.append("at_plausible carries a note: " + str(ap["note"]))
    if not rec.get("plausible_search", {}).get("converged"):
        probs.append("plausible search did not converge")
    if ap and ap.get("median_effect", -math.inf) < rec.get("plausible", math.inf):
        probs.append("median simulated effect at the reported point is below the plausible value")
    ms = rec.get("mde_search", {})
    if rec.get("mde_theta") is not None and not ms.get("converged"):
        probs.append("MDE not bisected to tolerance")
    if P and ms.get("tol") is not None and ms["tol"] > P.get("mde_tolerance", math.inf):
        probs.append("MDE tolerance looser than rules.power.mde_tolerance")
    if P and rec.get("n_sims", 0) < P.get("n_sims", 0):
        probs.append("fewer simulations than rules.power.n_sims")
    req = rec.get("required_power")
    pw = rec.get("power_at_plausible")
    if req is None or pw is None or pw < req:
        probs.append("power at plausible below required")
    sens = rec.get("sensitivity")
    if not sens:
        probs.append("no sensitivity block (rule 4)")
    else:
        need = P.get("sensitivity_draws", 0)
        min_p = P.get("sensitivity_min_power", 0.70)
        for sc in P.get("sensitivity_scenarios", SCENARIOS):
            row = sens.get("scenarios", {}).get(sc)
            if row is None:
                probs.append(f"sensitivity scenario {sc} missing")
                continue
            if row.get("n_draws", 0) < need:
                probs.append(f"sensitivity scenario {sc} has fewer than {need} draws")
        for sc in P.get("sensitivity_gating", GATING_DEFAULT):
            row = sens.get("scenarios", {}).get(sc)
            if row is None:
                continue
            thr = req if sc == "registered" else min_p
            if req is None or row["power"] < thr:
                probs.append(f"sensitivity {sc} power {row['power']} below {thr}")
    if rec.get("kind") == "return_spread" and P:
        if rec.get("horizon_months", 0) > P.get("max_horizon_months", 36):
            probs.append("horizon above the programme maximum")
    return {"passes": not probs, "problems": probs, "required_power": req, "power_at_plausible": pw}


# =============================================================================================== rule 6 bound
def realised_upper_bound(coef: float, ses: dict, conf: float = 0.95, df: int | None = None, to_effect=None) -> dict:
    """coef on the registered-sign scale (positive = registered direction). One-sided upper bound per SE."""
    q = float(stats.t.ppf(conf, df)) if df else float(stats.norm.ppf(conf))
    out = {}
    for name, se in ses.items():
        ub = coef + q * se
        out[name] = {"se": se, "quantile": q, "upper_bound_coef": ub,
                     "upper_bound_effect": (to_effect(ub) if to_effect else ub)}
    return out


# =============================================================================================== panel (Round 3 sim)
class PanelSimR4(PanelSim):
    """Round 3 PanelSim with scenario options. Behaviour equals PanelSim for scenario 'registered'."""

    def __init__(self, x, d: PanelDesign, seed: int = 20261217, shock: str = "normal", flip: np.ndarray | None = None):
        super().__init__(x, d, seed)
        self.x_raw = np.array(x, dtype=float)
        self.shock = shock
        self.flip = np.ones(self.T) if flip is None else np.asarray(flip, float)

    def errors(self) -> np.ndarray:
        if self.shock == "normal":
            return super().errors()
        d, T, N, h = self.d, self.T, self.N, self.d.horizon
        TT = T + h
        dr = lambda shape: _draw(self.rng, shape, self.shock)
        lam = self.rng.standard_normal(N)
        f = _ar1_filter(dr((TT, 1)), d.rho) * lam[None, :]
        D = _ar1_filter(dr((TT, len(self.div_codes))), d.rho)[:, self.div_idx]
        u = _ar1_filter(dr((TT, N)), d.rho)
        g, dd = d.g_common, d.d_division
        eps = math.sqrt(g) * f + math.sqrt(dd) * D + math.sqrt(1 - g - dd) * u
        m_eps = np.vstack([self.mask, np.repeat(self.mask[-1:], h, 0)])
        eps = eps - (eps * m_eps).sum(1, keepdims=True) / np.maximum(m_eps.sum(1, keepdims=True), 1)
        c = np.cumsum(np.vstack([np.zeros((1, N)), eps]), axis=0)
        e = c[1 + h: 1 + h + T] - c[1: 1 + T]
        e = np.where(self.mask, e * self.het_scale, 0.0)
        return e / math.sqrt((e[self.mask] ** 2).mean())

    def clauses(self, b: float, crit: dict) -> dict:
        r = self.rep(b * self.flip[:, None], self.errors())
        ok = {
            "wf_cw": bool(np.isfinite(r["cw"]) and r["cw"] > crit["crit"] and r["oos"] > 0),
            "coef_t3": bool(r["coef_ok"]),
            "subperiods": bool(r["sub_ok"]),
            "loco": bool(r["loco_sign"] and all(np.isfinite(cw) and cw > cl and o > 0
                                                for (cw, o), cl in zip(r["loco"], crit["crit_loco"]))),
            "loro": bool(r["loro_ok"]),
        }
        return {"ok": ok, "oos": r["oos"]}


def _block_bootstrap_rows(x: np.ndarray, rng: np.random.Generator, block: int) -> np.ndarray:
    T = x.shape[0]
    starts = rng.integers(0, max(T - block + 1, 1), size=math.ceil(T / block))
    idx = np.concatenate([np.arange(s, min(s + block, T)) for s in starts])[:T]
    return x[idx]


def _panel_power(make_sim, r2: float, n: int, crit: dict, seed: int, per_rep_sim: bool = False) -> dict:
    hits = {c: 0 for c in CLAUSES}
    allhit, oos = 0, []
    sim = make_sim(0) if not per_rep_sim else None
    if sim is not None:
        sim.rng = np.random.default_rng(seed)
    b = PanelSim.b_for(r2, make_sim.spanning) if r2 > 0 else 0.0
    for i in range(n):
        s = make_sim(i + 1) if per_rep_sim else sim
        r = s.clauses(b, crit)
        for c in CLAUSES:
            hits[c] += r["ok"][c]
        allhit += all(r["ok"].values())
        oos.append(r["oos"])
    return {"r2_incremental_population": r2, "b": b, "power": allhit / n,
            "clause_rates": {c: hits[c] / n for c in CLAUSES}, "median_effect": float(np.nanmedian(oos)),
            "n_draws": n}


def panel_power_gate(x: np.ndarray, d: PanelDesign, plausible_oos_r2: float, R: dict, n_sims: int | None = None,
                     sens_draws: int | None = None, seed: int = 20261217, grid=None, block: int | None = None,
                     persistent: dict | None = None) -> dict:
    """Rule 2 searches plus rule 4 sensitivity for a Round 3 style panel card (plausible = incremental OOS R2)."""
    P = R["power"]
    n_sims = n_sims or P["n_sims"]
    sens_draws = sens_draws or P["sensitivity_draws"]
    req = required_power(P["target"], n_sims, P["mc_confidence"])
    base = PanelSimR4(x, d, seed)
    crit = base.null_crit(n_sims)
    top = 0.995 * (1 - d.spanning)
    grid = [g for g in (grid or GRID) if g < top]

    def factory(shock="normal", flip=None, design=None, xb=None, sd=seed):
        def mk(i):
            xx = x if xb is None else xb(i)
            return PanelSimR4(xx, design or d, sd + 1000 * i, shock=shock, flip=flip)
        mk.spanning = (design or d).spanning
        return mk

    reg = factory()
    srch = separate_searches(lambda r2: _panel_power(reg, r2, n_sims, crit, seed + 2), plausible_oos_r2, req, grid,
                             P["mde_tolerance"])
    th = srch["at_plausible"]["theta"]
    blk = block or max(2 * d.horizon, 12)
    rng_b = np.random.default_rng(seed + 7)
    xs = np.array(x, float)
    boots = {}

    def xb(i):
        if i not in boots:
            boots[i] = _block_bootstrap_rows(xs, rng_b, blk)
        return boots[i]
    flip = np.ones(base.T)
    flip[base.T // 3: 2 * base.T // 3] = -1
    pers = persistent or {"baseline_ar1": 0.95, "rho": 0.7}
    scen = {
        "registered": (factory(), False, "as registered"),
        "student_t4": (factory(shock="t4"), False, "all shock components Student t, 4 df, unit variance"),
        "block_bootstrap_predictor": (factory(xb=xb), True,
                                      f"moving-block bootstrap of the real predictor panel over time, block {blk}"),
        "persistent_baseline": (factory(design=replace(d, **pers)), False, f"design overrides {pers}"),
        "sign_flip_third": (factory(flip=flip), False, "coefficient sign flipped for the middle third of periods"),
    }
    sens = {}
    for name, (mk, per_rep, desc) in scen.items():
        if name == "registered" and sens_draws == n_sims:
            row = {k: v for k, v in srch["at_plausible"].items()}
        else:
            row = _panel_power(mk, th, sens_draws, crit, seed + 2, per_rep_sim=per_rep)
        sens[name] = {"power": row["power"], "n_draws": row["n_draws"], "clause_rates": row["clause_rates"],
                      "description": desc, "gating": name in P["sensitivity_gating"]}
    return _assemble("panel", srch, sens, req, n_sims, seed, P,
                     {"design": {**asdict(d), "T": base.T, "N": base.N, "n_obs": int(base.mask.sum())},
                      "null": crit, "effect_units": "theta = incremental population R2; plausible = median OOS R2"})


def _assemble(kind, srch, sens, req, n_sims, seed, P, extra) -> dict:
    gating = P["sensitivity_gating"]
    min_p = P["sensitivity_min_power"]
    sens_pass = all(sens[s]["power"] >= (req if s == "registered" else min_p) for s in gating if s in sens)
    rec = {"kind": kind, "n_sims": n_sims, "seed": seed, **srch, **extra,
           "sensitivity": {"scenarios": sens, "gating": list(gating), "min_power_non_registered": min_p,
                           "passes": sens_pass}}
    rec["passes"] = gate_check(rec, {"power": P})["passes"]
    return rec


# =============================================================================================== long differences
@dataclass
class LongDiffDesign:
    industry: list                     # industry index of each cell (len C)
    state: list                        # state index of each cell (len C)
    n_windows: int                     # stacked forward windows (time clusters)
    sign: int = -1                     # registered sign (R4-L: negative)
    ind_share: float = 0.2             # industry x window shock variance share
    state_share: float = 0.1           # state x window shock
    common_share: float = 0.05         # national window shock with random industry loadings
    cell_share: float = 0.1            # persistent cell component (same in every window)
    rho_window: float = 0.5            # AR(1) across windows of the window-level shocks (overlapping windows)
    rho_industry: float = 0.5          # AR(1) across windows of the industry shock
    state_time_fe: bool = True         # state x window fixed effects (else window fixed effects)
    alpha: float = 0.01                # slot alpha (one-sided)
    z_min: float | None = 3.0          # registered minimum z under the most conservative SE
    ses: tuple = ("twoway", "industry")
    weights: list | None = None        # cell weights (e.g. frozen employment), else equal

    @property
    def idio_share(self) -> float:
        return 1 - self.ind_share - self.state_share - self.common_share - self.cell_share


class LongDiffSim:
    """y[w, c] = b * x[ind(c)] * flip[w] + shocks; outcome in residual-sd units, x standardised (times sign)."""

    def __init__(self, x_industry, d: LongDiffDesign, seed: int = 20261217, shock: str = "normal",
                 flip: np.ndarray | None = None):
        if d.idio_share < 0:
            raise ValueError("variance shares exceed 1")
        self.d, self.shock, self.seed = d, shock, seed
        self.ind = np.asarray(d.industry, int)
        self.st = np.asarray(d.state, int)
        self.J, self.S, self.C, self.T = int(self.ind.max()) + 1, int(self.st.max()) + 1, len(self.ind), d.n_windows
        xj = np.asarray(x_industry, float)
        if len(xj) != self.J or xj.std() == 0:
            raise ValueError("x_industry must have one varying value per industry")
        self.xj_raw = xj
        self.w = np.ones(self.C) if d.weights is None else np.asarray(d.weights, float)
        self.flip = np.ones(self.T) if flip is None else np.asarray(flip, float)
        self.OJ = np.zeros((self.C, self.J))
        self.OJ[np.arange(self.C), self.ind] = 1.0
        self.set_x(xj)

    def _fe(self, a: np.ndarray) -> np.ndarray:
        """Weighted demeaning within window (and state) groups; a has shape (..., T, C)."""
        w = self.w
        if self.d.state_time_fe:
            OS = np.zeros((self.C, self.S))
            OS[np.arange(self.C), self.st] = 1.0
            num = (a * w) @ OS
            den = w @ OS
            return a - (num / np.maximum(den, 1e-300)) @ OS.T
        return a - ((a * w).sum(-1, keepdims=True) / w.sum())

    def set_x(self, xj):
        z = (xj - xj.mean()) / xj.std() * self.d.sign
        self.xc = z[self.ind]
        self.xt = self._fe(np.tile(self.xc, (self.T, 1)))      # registered regressor (a sign flip is in the DGP only)
        self.sxx = float((self.w * self.xt ** 2).sum())
        if self.sxx <= 0:
            raise ValueError("no exposure variation left after fixed effects")

    def _ar(self, z: np.ndarray, rho: float) -> np.ndarray:
        """AR(1) along axis 1 (windows) with unit variance; z shape (R, T, ...)."""
        if rho == 0:
            return z
        out = np.empty_like(z)
        out[:, 0] = z[:, 0]
        s = math.sqrt(1 - rho * rho)
        for t in range(1, z.shape[1]):
            out[:, t] = rho * out[:, t - 1] + s * z[:, t]
        return out

    def draw(self, rng, R: int, b: float) -> np.ndarray:
        d, T, C = self.d, self.T, self.C
        dr = lambda shape: _draw(rng, shape, self.shock)
        e = math.sqrt(d.idio_share) * self._ar(dr((R, T, C)), d.rho_window)
        if d.ind_share:
            e += math.sqrt(d.ind_share) * self._ar(dr((R, T, self.J)), d.rho_industry)[:, :, self.ind]
        if d.state_share:
            e += math.sqrt(d.state_share) * self._ar(dr((R, T, self.S)), d.rho_window)[:, :, self.st]
        if d.cell_share:
            e += math.sqrt(d.cell_share) * dr((R, 1, C))
        if d.common_share:
            lam = rng.standard_normal((R, 1, self.J))[:, :, self.ind]
            e += math.sqrt(d.common_share) * self._ar(dr((R, T, 1)), d.rho_window) * lam
        return b * self.flip[None, :, None] * self.xc[None, None, :] + e

    def estimate(self, y: np.ndarray) -> dict:
        """y (R, T, C). Returns b_hat and the registered SEs per replication."""
        yt = self._fe(y)
        bh = (self.w * self.xt * yt).sum((1, 2)) / self.sxx
        u = yt - bh[:, None, None] * self.xt
        s = self.w * self.xt * u                                     # (R, T, C)
        S_jt = s @ self.OJ                                           # (R, T, J)
        S_j = S_jt.sum(1)
        S_t = s.sum(2)
        J, T = self.J, self.T
        mj = (S_j ** 2).sum(1) * J / max(J - 1, 1)
        mt = (S_t ** 2).sum(1) * T / max(T - 1, 1)
        mjt = (S_jt ** 2).sum((1, 2)) * (J * T) / max(J * T - 1, 1)
        two = mj + mt - mjt if T > 1 else mj
        two = np.where(two > 0, two, np.maximum(mj, mt))
        out = {"b": bh, "se_industry": np.sqrt(mj) / self.sxx, "se_twoway": np.sqrt(two) / self.sxx,
               "se_time": np.sqrt(mt) / self.sxx}
        return out

    @property
    def df(self) -> int:
        return max(min(self.J, self.T if self.T > 1 else self.J) - 1, 1)

    def crit(self) -> float:
        c = float(stats.t.isf(self.d.alpha, self.df))
        return max(c, self.d.z_min) if self.d.z_min is not None else c

    def power(self, b: float, n: int, seed: int, batch: int | None = None) -> dict:
        rng = np.random.default_rng(seed)
        batch = batch or max(1, int(4e6 // (self.T * self.C)))
        cr = self.crit()
        hits, bs, tmin = 0, [], []
        done = 0
        while done < n:
            R = min(batch, n - done)
            est = self.estimate(self.draw(rng, R, b))
            ts = np.stack([est["b"] / est[f"se_{s}"] for s in self.d.ses])   # (n_se, R)
            t_cons = ts.min(0)
            hits += int((t_cons > cr).sum())
            bs.append(est["b"])
            tmin.append(t_cons)
            done += R
        bs = np.concatenate(bs)
        return {"b": b, "power": hits / n, "median_effect": float(np.median(bs)), "mean_b_hat": float(bs.mean()),
                "crit": cr, "df": self.df, "n_draws": n}


def longdiff_power_gate(x_industry, d: LongDiffDesign, plausible_b: float, R: dict, n_sims: int | None = None,
                        sens_draws: int | None = None, seed: int = 20261217, grid=None,
                        sector_of_industry: list | None = None, persistent: dict | None = None) -> dict:
    """Plausible effect b in outcome residual-sd units per exposure sd, on the registered sign scale (positive =
    registered direction)."""
    P = R["power"]
    n_sims = n_sims or P["n_sims"]
    sens_draws = sens_draws or P["sensitivity_draws"]
    req = required_power(P["target"], n_sims, P["mc_confidence"])
    sim = LongDiffSim(x_industry, d, seed)
    grid = grid or [plausible_b * f for f in (0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1, 1.5, 2, 3, 5, 8, 12, 20)]
    srch = separate_searches(lambda b: sim.power(b, n_sims, seed + 2), plausible_b, req, grid, P["mde_tolerance"])
    th = srch["at_plausible"]["theta"]
    xj = np.asarray(x_industry, float)
    sec = np.asarray(sector_of_industry if sector_of_industry is not None else np.arange(len(xj)))
    flip = np.ones(d.n_windows)
    flip[d.n_windows // 3: 2 * d.n_windows // 3] = -1
    pers = persistent or {"rho_industry": 0.95, "rho_window": 0.9}

    def boot_power(n):
        rng = np.random.default_rng(seed + 7)
        groups = [np.flatnonzero(sec == g) for g in np.unique(sec)]
        hits, bs = 0, []
        for i in range(n):
            # cluster (sector-block) bootstrap of the real industry exposure cross-section
            pick = rng.integers(0, len(groups), len(groups))
            pool = np.concatenate([xj[groups[k]] for k in pick])
            xb = pool[rng.integers(0, len(pool), len(xj))] if len(pool) != len(xj) else pool
            if np.std(xb) == 0:
                continue
            s = LongDiffSim(xb, d, seed)
            r = s.power(th, 1, seed + 2 + 1000 * i, batch=1)
            hits += r["power"]
            bs.append(r["median_effect"])
        return {"power": hits / n, "n_draws": n, "median_effect": float(np.median(bs))}

    scen = {
        "registered": (lambda n: srch["at_plausible"] if n == n_sims else sim.power(th, n, seed + 2), "as registered"),
        "student_t4": (lambda n: LongDiffSim(xj, d, seed, shock="t4").power(th, n, seed + 2),
                       "all shock components Student t, 4 df, unit variance"),
        "block_bootstrap_predictor": (boot_power, "sector-block bootstrap of the real industry exposure vector"),
        "persistent_baseline": (lambda n: LongDiffSim(xj, replace(d, **pers), seed).power(th, n, seed + 2),
                                f"design overrides {pers}"),
        "sign_flip_third": (lambda n: LongDiffSim(xj, d, seed, flip=flip).power(th, n, seed + 2),
                            "coefficient sign flipped for the middle third of windows"),
    }
    sens = {}
    for name, (fn, desc) in scen.items():
        row = fn(sens_draws)
        sens[name] = {"power": row["power"], "n_draws": row.get("n_draws", sens_draws), "description": desc,
                      "gating": name in P["sensitivity_gating"]}
    return _assemble("longdiff", srch, sens, req, n_sims, seed, P,
                     {"design": asdict(d) | {"n_industries": sim.J, "n_states": sim.S, "n_cells": sim.C},
                      "effective_independent_units": sim.J, "effective_units_note":
                      "exposure is assigned by industry: independent units = number of industries",
                      "effect_units": "theta = b, outcome residual sd per exposure sd, registered-sign scale",
                      "crit": sim.crit(), "df": sim.df})


# =============================================================================================== return spread
def factor_structure(cov: np.ndarray) -> dict:
    """cov: covariance of (spread, factor_1..k), monthly. Returns loadings and residual variance of the spread."""
    cov = np.asarray(cov, float)
    if cov.ndim != 2 or cov.shape[0] != cov.shape[1]:
        raise ValueError("cov must be square")
    if cov.shape[0] == 1:
        return {"beta": np.zeros(0), "factor_cov": np.zeros((0, 0)), "resid_var": float(cov[0, 0])}
    Sff, sfs = cov[1:, 1:], cov[1:, 0]
    beta = np.linalg.solve(Sff, sfs)
    return {"beta": beta, "factor_cov": Sff, "resid_var": float(cov[0, 0] - sfs @ beta)}


def _spread_paths(alpha_monthly, cov, Tm, n_sims, shock, seed, factor_means=None):
    fs = factor_structure(cov)
    k = len(fs["beta"])
    rng = np.random.default_rng(seed)
    mu_f = np.zeros(k) if factor_means is None else np.asarray(factor_means, float)
    if k:
        Lf = np.linalg.cholesky(fs["factor_cov"])
        F = _draw(rng, (n_sims, Tm, k), shock) @ Lf.T + mu_f
    else:
        F = np.zeros((n_sims, Tm, 0))
    e = _draw(rng, (n_sims, Tm), shock) * math.sqrt(fs["resid_var"])
    return F, alpha_monthly + F @ fs["beta"] + e, fs


def _power_from_paths(F, r, T, z_crit) -> float:
    n_sims, _, k = F.shape
    if T <= k + 2:
        return 0.0
    X = np.concatenate([np.ones((n_sims, T, 1)), F[:, :T]], axis=2)
    XtX = np.einsum("rti,rtj->rij", X, X)
    Xty = np.einsum("rti,rt->ri", X, r[:, :T])
    bh = np.linalg.solve(XtX, Xty[..., None])[..., 0]
    res = r[:, :T] - np.einsum("rti,ri->rt", X, bh)
    s2 = (res ** 2).sum(1) / (T - k - 1)
    z = bh[:, 0] / np.sqrt(s2 * np.linalg.inv(XtX)[:, 0, 0])
    return float((z > z_crit).mean())


def return_spread_power(alpha_monthly: float, cov, months: list[int] | int, n_sims: int = 1000,
                        z_crit: float = 3.0, shock: str = "normal", seed: int = 20261217,
                        factor_means=None) -> dict:
    """Power of the registered one-sided test (intercept z > z_crit, OLS of the spread on the factors; the raw mean
    if no factors) after `months` months, in calendar time. Paths of the longest length are drawn once and truncated
    (common random numbers across horizons). cov is the monthly covariance of (spread, factor_1..k)."""
    months = [months] if isinstance(months, int) else list(months)
    F, r, fs = _spread_paths(alpha_monthly, cov, max(months), n_sims, shock, seed, factor_means)
    out = {T: _power_from_paths(F, r, T, z_crit) for T in months}
    return {"alpha_monthly": alpha_monthly, "n_sims": n_sims, "z_crit": z_crit, "shock": shock,
            "power_by_months": out, "resid_sharpe_annual": alpha_monthly / math.sqrt(fs["resid_var"]) * math.sqrt(12),
            "n_factors": len(fs["beta"])}


def analytic_years(sharpe_annual: float, z_crit: float = 3.0, power: float = 0.8) -> float:
    """Years for a mean (or alpha) test with one-sided z > z_crit to reach `power` (normal approximation):
    ((z_crit + z_power) / SR)^2. At z 3.0 and 80% this is 14.76 / SR^2."""
    return ((z_crit + stats.norm.ppf(power)) / sharpe_annual) ** 2


def years_for_power(alpha_monthly: float, cov, target: float = 0.8, z_crit: float = 3.0, n_sims: int = 1000,
                    seed: int = 20261217, max_years: int = 200, shock: str = "normal",
                    horizon_months: int = 36) -> dict:
    """Smallest whole number of months at which simulated power reaches target (bisection on CRN paths)."""
    fs = factor_structure(cov)
    sr = alpha_monthly / math.sqrt(fs["resid_var"]) * math.sqrt(12)
    ana = analytic_years(sr, z_crit, target) if sr > 0 else math.inf
    hi_m = int(min(max_years * 12, max(24, math.ceil(2.5 * ana * 12)) if math.isfinite(ana) else max_years * 12))
    F, r, _ = _spread_paths(alpha_monthly, cov, max(hi_m, horizon_months), n_sims, shock, seed)
    pw = lambda T: _power_from_paths(F, r, T, z_crit)
    p_hi = pw(hi_m)
    at_h = pw(horizon_months)
    if p_hi < target:
        return {"years_needed": None, "note": f"power {p_hi} below target at {hi_m} months", "analytic_years": ana,
                "resid_sharpe_annual": sr, "power_at_horizon": at_h, "horizon_months": horizon_months}
    lo, hi = max(fs["beta"].size + 3, 1), hi_m
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pw(mid) >= target:
            hi = mid
        else:
            lo = mid
    return {"months_needed": hi, "years_needed": hi / 12, "analytic_years": ana, "resid_sharpe_annual": sr,
            "power_at_horizon": at_h, "horizon_months": horizon_months, "target": target, "z_crit": z_crit,
            "n_sims": n_sims}
