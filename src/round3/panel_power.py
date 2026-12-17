"""Round 3 panel power gate (round3/SPEC_R3.md section 4): simulate the FULL registered panel promotion threshold
before any outcome is loaded.

Conditioning design. The predictor panel x[t, i] is the REAL registered predictor (built from predictor series only,
cross-sectionally demeaned per period, standardized over the panel). Everything that involves the outcome is
simulated:
    eps[t, i]  one-period outcome shocks: a common shock with heterogeneous unit loadings (share g), a Census-division
               shock (share d) and an idiosyncratic shock, each AR(1) with coefficient rho; demeaned across units per
               period (the time fixed effect); the h-period target error is the sum of h one-period shocks
    B[k][t, i] n_baseline core baseline terms (true coefficient zero), AR(1) panels with coefficient baseline_ar1;
               the first one is correlated with x so that the population R-squared of x on B equals `spanning`
    y[t, i]    = b x[t, i] + e[t, i],  Var(e) = 1
Effect unit: incremental population R-squared of x over the core baseline, R2_inc = b^2 (1 - s) / (b^2 + 1).

Clauses simulated for every replication (all must hold; SPEC_R3 section 4.2):
  wf_cw     walk-forward pooled OLS (expanding; training uses periods t' <= t - h) from the registered first scored
            period; Clark-West statistic on the per-period cross-sectional mean of the CW loss differential, Newey-West
            with ceil(1.5 h) lags, above the size-adjusted critical value at alpha / family_size (the larger of the
            normal and the simulated-null critical value); pooled OOS R-squared of the full over the core model > 0
  coef_t3   full-sample pooled OLS; one-sided p for the registered sign by Driscoll-Kraay (Newey-West on per-period
            score sums, ceil(1.5 h) lags) and by the non-overlapping regression (every h-th period, period-clustered,
            Student t with n_periods - k df); the normal-equivalent z of the LARGER p must exceed 3.0
  subperiods sign kept in every registered subperiod (pooled OLS)
  loco      for every registered national cycle window: deleting its periods (t < end and t + h >= start), the walk
            forward keeps OOS R-squared > 0 and CW above the reduced design's size-adjusted critical value at alpha,
            and the pooled OLS keeps the sign
  loro      dropping each Census region's units in turn, the pooled OLS keeps the sign
Errors are heteroskedastic: het_share of the error variance scales with the period's cross-sectional predictor
dispersion (registered after the card adversary showed homoskedastic errors favour passing by 2 to 3 times).
Every effect size uses the same error draws (common random numbers), so the power curve is smooth in the effect.
Not simulated (stated as deviations in the report): the full-baseline robustness clause, non-Gaussian shocks.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np
from scipy import stats

GRID = [0.001, 0.0025, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 0.7, 0.9]
CLAUSES = ("wf_cw", "coef_t3", "subperiods", "loco", "loro")


@dataclass
class PanelDesign:
    horizon: int                       # target horizon in periods
    first_test: int                    # first scored period (registered first-origin rule)
    division: list                     # Census division code per unit (len N)
    region: list                       # Census region code per unit (len N)
    n_baseline: int = 3
    baseline_ar1: float = 0.6
    spanning: float = 0.3              # assumed (no outcome loaded): R-squared of x on the core baseline
    g_common: float = 0.15             # residual variance share from heterogeneous loading on a national shock
    d_division: float = 0.25           # residual variance share from a Census-division shock
    rho: float = 0.3                   # AR(1) of each one-period shock component
    cycles: tuple = ()                 # (start, end) period positions, end exclusive
    subperiods: tuple = ()             # (start, end) period positions
    family_size: int = 5
    alpha: float = 0.05
    t_promotion: float = 3.0
    coef_only: bool = False            # report-only variant: coefficient clause alone (never the gate)
    sign: int = 1                      # registered sign of b
    het_share: float = 0.5             # share of error variance that scales with the predictor's cross-sectional
                                       # dispersion in that period (SPEC_R3 4.3; unfavourable to passing)


def _ar1_filter(z: np.ndarray, rho: float) -> np.ndarray:
    """AR(1) along axis 0 with unit stationary variance (z iid N(0,1))."""
    if rho == 0:
        return z
    out = np.empty_like(z)
    out[0] = z[0]
    s = math.sqrt(1 - rho * rho)
    for t in range(1, z.shape[0]):
        out[t] = rho * out[t - 1] + s * z[t]
    return out


def _nw_var_mean(d: np.ndarray, L: int) -> float:
    n = len(d)
    u = d - d.mean()
    v = u @ u / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (u[l:] @ u[:-l]) / n
    return max(v, 1e-300) / n


def _nw_omega(G: np.ndarray, L: int) -> np.ndarray:
    """G (n, k) score sums per period; Bartlett NW long-run sum (not divided by n)."""
    om = G.T @ G
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        c = G[l:].T @ G[:-l]
        om += w * (c + c.T)
    return om


class PanelSim:
    def __init__(self, x: np.ndarray, d: PanelDesign, seed: int = 20261217):
        """x (T, N) real predictor panel, NaN where missing; demeaned per period and standardized here."""
        self.d = d
        self.rng = np.random.default_rng(seed)
        x = np.array(x, dtype=float)
        mask = np.isfinite(x)
        xm = np.where(mask, x, 0.0)
        cnt = mask.sum(1, keepdims=True)
        mu = np.divide(xm.sum(1, keepdims=True), np.maximum(cnt, 1))
        xm = np.where(mask, xm - mu, 0.0)
        sd = math.sqrt((xm[mask] ** 2).mean())
        if not np.isfinite(sd) or sd <= 0 or x.shape[1] < 2:
            raise ValueError("panel power needs at least two units and a predictor that varies across units")
        self.x = xm / sd * d.sign            # simulate on the registered sign: detection means b > 0
        self.mask = mask
        self.T, self.N = x.shape
        self.L = math.ceil(1.5 * d.horizon)
        div = np.asarray(d.division)
        self.div_codes = {c: k for k, c in enumerate(sorted(set(div)))}
        self.div_idx = np.array([self.div_codes[c] for c in div])
        self.regions = sorted(set(d.region))
        self.reg = np.asarray(d.region)
        # baseline panels (fixed across replications; true coefficient zero)
        B = []
        for k in range(d.n_baseline):
            w = _ar1_filter(self.rng.standard_normal((self.T, self.N)), d.baseline_ar1)
            w = w - w.mean(1, keepdims=True)
            w /= w.std()
            if k == 0:
                w = math.sqrt(d.spanning) * self.x + math.sqrt(1 - d.spanning) * w
            B.append(np.where(mask, w, 0.0))
        X = np.stack([mask.astype(float)] + B + [self.x], axis=2)    # (T, N, k): const, B..., x
        self.X = X * mask[..., None]
        self.k = X.shape[2]
        self.S = np.einsum("tni,tnj->tij", self.X, self.X)           # per-period X'X
        self.nt = mask.sum(1)
        self._crit_cache: dict = {}
        self.seed = seed
        # heteroskedastic scale: per-period error s.d. multiplier, mean variance 1
        disp = (self.x ** 2).sum(1) / np.maximum(self.nt, 1)
        rel = disp / disp[self.nt > 0].mean()
        self.het_scale = np.sqrt((1 - d.het_share) + d.het_share * rel)[:, None]
        self.loco_keep = [self._cycle_keep(c) for c in d.cycles]

    # ---------------------------------------------------------------------------------------------------------
    def _cycle_keep(self, c) -> np.ndarray:
        t = np.arange(self.T)
        return ~((t < c[1]) & (t + self.d.horizon >= c[0]))

    def errors(self) -> np.ndarray:
        d, T, N, h = self.d, self.T, self.N, self.d.horizon
        TT = T + h
        lam = self.rng.standard_normal(N)
        f = _ar1_filter(self.rng.standard_normal((TT, 1)), d.rho) * lam[None, :]
        D = _ar1_filter(self.rng.standard_normal((TT, len(self.div_codes))), d.rho)[:, self.div_idx]
        u = _ar1_filter(self.rng.standard_normal((TT, N)), d.rho)
        g, dd = d.g_common, d.d_division
        eps = math.sqrt(g) * f + math.sqrt(dd) * D + math.sqrt(1 - g - dd) * u
        m_eps = np.vstack([self.mask, np.repeat(self.mask[-1:], h, 0)])
        eps = eps - (eps * m_eps).sum(1, keepdims=True) / np.maximum(m_eps.sum(1, keepdims=True), 1)
        c = np.cumsum(np.vstack([np.zeros((1, N)), eps]), axis=0)
        e = c[1 + h: 1 + h + T] - c[1: 1 + T]          # sum of eps[t+1 .. t+h]
        e = np.where(self.mask, e * self.het_scale, 0.0)
        return e / math.sqrt((e[self.mask] ** 2).mean())

    @staticmethod
    def b_for(r2: float, s: float) -> float:
        return math.sqrt(r2 / ((1 - s) - r2))

    # ---------------------------------------------------------------------------------------------------------
    def _ols_periods(self, y: np.ndarray, keep_t: np.ndarray, keep_i: np.ndarray | None = None):
        X = self.X if keep_i is None else self.X[:, keep_i]
        yy = y if keep_i is None else y[:, keep_i]
        Xk, yk = X[keep_t], yy[keep_t]
        A = np.einsum("tni,tnj->ij", Xk, Xk)
        c = np.einsum("tni,tn->i", Xk, yk)
        beta = np.linalg.solve(A, c)
        return beta, A, Xk, yk

    def coef_clause(self, y):
        h, k = self.d.horizon, self.k
        allt = np.ones(self.T, bool)
        beta, A, Xk, yk = self._ols_periods(y, allt)
        u = (yk - np.einsum("tni,i->tn", Xk, beta)) * self.mask
        G = np.einsum("tni,tn->ti", Xk, u)[self.nt > 0]
        Ai = np.linalg.inv(A)
        V = Ai @ _nw_omega(G, self.L) @ Ai
        z_dk = beta[-1] / math.sqrt(max(V[-1, -1], 1e-300))
        p_dk = stats.norm.sf(z_dk)
        # non-overlapping: every h-th period, period-clustered
        no = np.zeros(self.T, bool)
        no[:: h] = True
        no &= self.nt > 0
        b2, A2, X2, y2 = self._ols_periods(y, no)
        u2 = (y2 - np.einsum("tni,i->tn", X2, b2)) * self.mask[no]
        G2 = np.einsum("tni,tn->ti", X2, u2)
        A2i = np.linalg.inv(A2)
        n_p = int(no.sum())
        V2 = A2i @ (G2.T @ G2) * (n_p / max(n_p - k, 1)) @ A2i
        t_no = b2[-1] / math.sqrt(max(V2[-1, -1], 1e-300))
        p_no = stats.t.sf(t_no, df=max(n_p - k, 1))
        p = max(p_dk, p_no)
        z = stats.norm.isf(p) if p > 0 else 99.0
        return z > self.d.t_promotion, beta[-1], z

    def wf(self, y, keep_t: np.ndarray | None = None):
        """Walk-forward pooled OLS. Returns (cw_t, oos_r2_inc) or (nan, nan) if nothing scored."""
        h, T, k = self.d.horizon, self.T, self.k
        keep = np.ones(T, bool) if keep_t is None else keep_t
        S = self.S * keep[:, None, None]
        s = np.einsum("tni,tn->ti", self.X, y) * keep[:, None]
        CS, cs = np.cumsum(S, 0), np.cumsum(s, 0)
        ts = np.arange(self.d.first_test, T)
        ts = ts[keep[ts] & (ts - h >= 0) & (self.nt[ts] > 0)]
        if len(ts) < 10:
            return float("nan"), float("nan")
        A, c = CS[ts - h], cs[ts - h]
        bu = np.linalg.solve(A + 1e-10 * np.eye(k), c[..., None])[..., 0]
        Ar, cr = A[:, :-1, :-1], c[:, :-1]
        br = np.linalg.solve(Ar + 1e-10 * np.eye(k - 1), cr[..., None])[..., 0]
        Xs, ys, ms = self.X[ts], y[ts], self.mask[ts]
        fu = np.einsum("tni,ti->tn", Xs, bu)
        fr = np.einsum("tni,ti->tn", Xs[..., :-1], br)
        eu, er = (ys - fu) * ms, (ys - fr) * ms
        f = er ** 2 - (eu ** 2 - (fr - fu) ** 2 * ms)
        dbar = f.sum(1) / np.maximum(ms.sum(1), 1)
        cw = dbar.mean() / math.sqrt(_nw_var_mean(dbar, self.L))
        oos = 1 - (eu ** 2).sum() / (er ** 2).sum()
        return cw, oos

    def sign_on(self, y, keep_t=None, keep_i=None) -> float:
        kt = np.ones(self.T, bool) if keep_t is None else keep_t
        beta, *_ = self._ols_periods(y, kt, keep_i)
        return beta[-1]

    # ---------------------------------------------------------------------------------------------------------
    def rep(self, b: float, e: np.ndarray) -> dict:
        y = (b * self.x + e) * self.mask
        out = {}
        cw, oos = self.wf(y)
        out["cw"], out["oos"] = cw, oos
        c_ok, bh, z = self.coef_clause(y)
        out["coef_ok"], out["z"] = c_ok, z
        out["sub_ok"] = all(self.sign_on(y, self._range(a, bnd)) > 0 for a, bnd in self.d.subperiods)
        out["loco"] = [self.wf(y, kk) for kk in self.loco_keep]
        out["loco_sign"] = all(self.sign_on(y, kk) > 0 for kk in self.loco_keep)
        out["loro_ok"] = all(self.sign_on(y, None, self.reg != r) > 0 for r in self.regions)
        return out

    def _range(self, a, bnd):
        m = np.zeros(self.T, bool)
        m[a:bnd] = True
        return m

    def null_crit(self, n_sims: int) -> dict:
        if n_sims in self._crit_cache:
            return self._crit_cache[n_sims]
        t0, tl = [], []
        self.rng = np.random.default_rng(self.seed + 1)
        for _ in range(n_sims):
            e = self.errors()
            y = e * self.mask
            t0.append(self.wf(y)[0])
            tl.append([self.wf(y, kk)[0] for kk in self.loco_keep])
        t0 = np.array(t0)
        a_f = self.d.alpha / self.d.family_size
        crit = max(stats.norm.isf(a_f), float(np.nanquantile(t0, 1 - a_f)))
        crit_loco = [max(stats.norm.isf(self.d.alpha), float(np.nanquantile(np.array(tl)[:, j], 1 - self.d.alpha)))
                     for j in range(len(self.loco_keep))]
        size_nominal = float(np.nanmean(t0 > stats.norm.isf(a_f)))
        res = {"crit": crit, "crit_loco": crit_loco, "null_rejection_at_normal_crit": size_nominal}
        self._crit_cache[n_sims] = res
        return res

    def power(self, r2: float, n_sims: int, crit: dict) -> dict:
        b = self.b_for(r2, self.d.spanning) if r2 > 0 else 0.0
        hits = {c: 0 for c in CLAUSES}
        allhit = coef_hit = 0
        oos_list = []
        self.rng = np.random.default_rng(self.seed + 2)     # common random numbers across effect sizes
        for _ in range(n_sims):
            r = self.rep(b, self.errors())
            ok = {
                "wf_cw": bool(np.isfinite(r["cw"]) and r["cw"] > crit["crit"] and r["oos"] > 0),
                "coef_t3": bool(r["coef_ok"]),
                "subperiods": bool(r["sub_ok"]),
                "loco": bool(r["loco_sign"] and all(np.isfinite(cw) and cw > cl and o > 0
                                                    for (cw, o), cl in zip(r["loco"], crit["crit_loco"]))),
                "loro": bool(r["loro_ok"]),
            }
            for c in CLAUSES:
                hits[c] += ok[c]
            allhit += all(ok.values())
            coef_hit += ok["coef_t3"]
            oos_list.append(r["oos"])
        return {"r2_incremental_population": r2, "b": b, "power": allhit / n_sims,
                "power_coef_only": coef_hit / n_sims,
                "clause_rates": {c: hits[c] / n_sims for c in CLAUSES},
                "median_oos_r2": float(np.nanmedian(oos_list))}


def power_gate(x: np.ndarray, d: PanelDesign, plausible_oos_r2: float, target: float = 0.8, n_sims: int = 1000,
               seed: int = 20261217, mc_confidence: float = 0.95) -> dict:
    """Power at the card's plausible effect, MDE on GRID (extends to 0.9), pass or fail. Same conventions as the
    Round 2 gate (src/round2/power.py): the plausible effect is an incremental OUT-OF-SAMPLE R-squared, mapped to the
    population effect whose median simulated walk-forward OOS R-squared equals it; the gate needs power at least
    target plus a one-sided Monte Carlo margin."""
    sim = PanelSim(x, d, seed)
    crit = sim.null_crit(n_sims)
    z = float(stats.norm.ppf(mc_confidence))
    required = min(target + z * math.sqrt(target * (1 - target) / n_sims), 1 - 1 / n_sims)
    top = 0.995 * (1 - d.spanning)
    cache: dict = {}

    def at(r2):
        r2 = round(float(r2), 6)
        if r2 not in cache:
            cache[r2] = sim.power(r2, n_sims, crit)
        return cache[r2]

    curve, mde = [at(0.0)], None
    for r2 in [g for g in GRID if g < top] + [round(min(0.9, top), 4)]:
        pt = at(r2)
        curve.append(pt)
        if pt["power"] >= required:
            mde = pt
            break
    # plausible OOS R-squared -> population effect (median OOS R-squared increases with the effect)
    lo, hi = 0.0, curve[-1]["r2_incremental_population"]
    if at(hi)["median_oos_r2"] < plausible_oos_r2:
        plaus = {"note": "plausible OOS R-squared above what the scanned grid produced", **at(hi)}
    else:
        for _ in range(10):
            mid = (lo + hi) / 2
            if at(mid)["median_oos_r2"] < plausible_oos_r2:
                lo = mid
            else:
                hi = mid
        plaus = at(hi)
    return {
        "design": {**asdict(d), "T": sim.T, "N": sim.N, "n_obs": int(sim.mask.sum())},
        "n_sims": n_sims, "seed": seed, "required_power": required, "target_power": target,
        "null": crit, "plausible_oos_r2": plausible_oos_r2, "at_plausible": plaus,
        "power_at_plausible": plaus["power"],
        "curve": sorted(cache.values(), key=lambda r: r["r2_incremental_population"]),
        "mde_incremental_population_r2": mde["r2_incremental_population"] if mde else None,
        "mde_median_oos_r2": mde["median_oos_r2"] if mde else None,
        "equivalence_bound_incremental_population_r2": mde["r2_incremental_population"] if mde else None,
        "grid_top_reached": None if mde else curve[-1]["r2_incremental_population"],
        "passes": bool(plaus["power"] >= required),
    }
