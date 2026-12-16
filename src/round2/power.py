"""Round 2 power gate (spec v4 section 5.1): simulate the FULL registered promotion threshold, not only Clark-West.

No target values are read anywhere in this module. A design is fixed from dates, the predictor's persistence, the
core baseline's size and persistence, and the predictor's spanning by the baseline (all target-free).

Data-generating process (one-period form, so overlapping h-period targets are exact sums, as Hodrick 1B assumes):
    x_t      AR(1) with coefficient rho_x and unit innovation variance            (registered predictor)
    B_t      n_baseline AR(1) regressors (rho_b), the first one correlated with x so that the population R-squared
             of x on B equals baseline_r2 (the spanning gate's statistic); true coefficients zero
    r_{s}    = (b / h) x_s + eps_{s+1},  eps iid N(0, 1/h)  (correlation innov_corr with the x innovation)
    y_t      = r_t + ... + r_{t+h-1} = b z_t + e_t,   z_t = mean(x_t .. x_{t+h-1}),  Var(e_t) = 1
The effect is reported as the INCREMENTAL population R-squared of x over the core baseline in the h-period
regression, R2(y | 1, B, x) - R2(y | 1, B), computed from a long simulated path (effect_map).

Clauses simulated for every replication (spec v3 section 7 and v4 section 5.5):
  wf_cw      walk-forward (expanding OLS, training origins s <= t - h - 1) Clark-West t above the size-adjusted
             critical value at the Holm first-step level alpha / family_size, and OOS R-squared > 0
  coef_t3    full-sample OLS of y on [1, B, x]; one-sided p for b > 0 by Newey-West (ceil(1.5 h) lags, Bartlett),
             Hodrick 1B (demeaned null) and the non-overlapping regression (every h-th origin, classic SE, Student t),
             plus the IVX conservative directional p when rho_x > 0.9 (spec section 7); the normal-equivalent t of the
             LARGEST p must exceed t_promotion (3.0). This also implies the Holm level for the sign p.
  subperiods point estimate of b > 0 in every registered subperiod
  loco       for every registered cycle: deleting its origins (they keep their place in time) the walk-forward keeps
             OOS R-squared > 0 and Clark-West t above the size-adjusted critical value of the reduced design at alpha,
             and the full-sample OLS of the reduced data keeps b > 0
Detection = all clauses. The Holm clause is the alpha / family_size level of wf_cw (Holm's first step, the most a
single hypothesis can face) together with coef_t3 (p < 0.00135 < alpha / family_size for family_size <= 37).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field

import numpy as np
from scipy import stats

from src.evaluation.inference import _bartlett_weights, _cw_t, ivx_wald, stambaugh_bias_correction

GRID = [0.0025, 0.005, 0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
CLAUSES = ("wf_cw", "coef_t3", "subperiods", "loco", "full_baseline")


@dataclass
class R2Design:
    n_origins: int                 # monthly (or quarterly) origins with realized targets in the development sample
    first_test: int                # grid position of the first scored origin (registered first-origin rule)
    horizon: int                   # target horizon in origin periods
    predictor_ar1: float
    nonoverlap_step: int           # REQUIRED: spacing of the non-overlapping regression; the Round 2 runner
                                   # (src/round2/engine.py) uses the same value from the registered card
    n_baseline: int = 3            # core baseline terms besides the constant (spec v4 section 5.4: at most three)
    baseline_ar1: float = 0.9
    baseline_r2: float = 0.0       # spanning: population R-squared of the predictor on the core baseline
    cycles: tuple = ()             # LOCO cycles: (start, end) grid positions, end exclusive; every origin whose
                                   # target window [t, t + h) meets the cycle is deleted (run.py drop="window")
    subperiods: tuple = ()         # sign-stability subperiods: (start, end) grid positions, end exclusive
    family_size: int = 5           # Holm family Round 2 will face: C1 and C2 plus at most three Round 2 tests
    n_full_extra: int = 0          # full-baseline terms beyond the core (the Round 1 control set, robustness clause)
    full_extra_ar1: float = 0.9
    full_extra_r2: float = 0.0     # population R-squared of the predictor on the extra full-baseline terms
    min_train: int | None = None   # first-origin rule: scored origins need >= min_train included training origins
                                   # (None: the full design's first_test fixes it, deletions re-apply that count)
    alpha: float = 0.05
    t_promotion: float = 3.0
    innov_corr: float = 0.0
    nonoverlap_offset: int = 0     # first origin of the non-overlapping regression (registered)
    ivx: bool | None = None        # None: required when predictor_ar1 > 0.9
    cycle_names: tuple = ()
    subperiod_names: tuple = ()
    notes: dict = field(default_factory=dict)

    def validate(self) -> None:
        if int(self.nonoverlap_step) < self.horizon:
            raise ValueError("nonoverlap_step must be >= horizon (targets must not overlap)")
        if self.family_size < 2:
            raise ValueError("family_size: the Holm family includes C1 and C2, so at least 2")
        if self.n_baseline > 3:
            raise ValueError("core baseline: at most three terms (spec v4 section 5.4)")
        if not (0 < self.first_test < self.n_origins):
            raise ValueError("first_test must be inside the sample")
        if self.first_test - self.horizon < self.n_baseline + 3:
            raise ValueError("too few training origins before the first forecast")
        if not (-1 < self.predictor_ar1 < 1 and -1 < self.baseline_ar1 < 1 and 0 <= self.baseline_r2 < 1):
            raise ValueError("bad persistence or spanning parameter")
        if self.baseline_r2 > 0 and self.n_baseline < 1:
            raise ValueError("baseline_r2 > 0 needs a baseline term")
        for a, b in list(self.cycles) + list(self.subperiods):
            if not (0 <= a < b <= self.n_origins):
                raise ValueError(f"segment ({a}, {b}) outside the grid")

    @property
    def use_ivx(self) -> bool:
        return self.predictor_ar1 > 0.9 if self.ivx is None else bool(self.ivx)

    @property
    def nw_lags(self) -> int:
        return int(math.ceil(1.5 * self.horizon))


# ---------------------------------------------------------------------------------------------------------------
# simulation
# ---------------------------------------------------------------------------------------------------------------
def simulate_panel(d: R2Design, rng: np.random.Generator, S: int) -> dict:
    """S replications of the DGP over the n_origins grid. Returns x, z, e (S, N), r1_eps (S, N + h) one-period
    shocks, and the regressor panels Xr (constant + baseline) and Xu (Xr + x), shape (S, N, k)."""
    N, h, rho = d.n_origins, d.horizon, d.predictor_ar1
    L = N + h + 1
    v = rng.standard_normal((S, L))
    x = np.empty((S, L))
    x[:, 0] = v[:, 0] / math.sqrt(1 - rho ** 2)
    for t in range(1, L):
        x[:, t] = rho * x[:, t - 1] + v[:, t]
    eta = rng.standard_normal((S, L))
    # eps[:, s] is the shock realized between s and s+1, contemporaneous with the innovation of x[s+1]
    eps = np.empty((S, L))
    eps[:, :-1] = (d.innov_corr * v[:, 1:] + math.sqrt(1 - d.innov_corr ** 2) * eta[:, :-1]) / math.sqrt(h)
    eps[:, -1] = eta[:, -1] / math.sqrt(h)
    cx = np.concatenate([np.zeros((S, 1)), np.cumsum(x, axis=1)], axis=1)
    ce = np.concatenate([np.zeros((S, 1)), np.cumsum(eps, axis=1)], axis=1)
    t = np.arange(N)
    z = (cx[:, t + h] - cx[:, t]) / h          # mean of x_t .. x_{t+h-1}
    e = ce[:, t + h] - ce[:, t]                # eps_t .. eps_{t+h-1}
    cols = [np.ones((S, N))]
    if d.n_baseline:
        rb = d.baseline_ar1
        vb = rng.standard_normal((S, N, d.n_baseline))
        B = np.empty_like(vb)
        B[:, 0] = vb[:, 0] / math.sqrt(1 - rb ** 2)
        for i in range(1, N):
            B[:, i] = rb * B[:, i - 1] + vb[:, i]
        if d.baseline_r2 > 0:
            c = math.sqrt(d.baseline_r2)
            sx, sb = 1 / math.sqrt(1 - rho ** 2), 1 / math.sqrt(1 - rb ** 2)
            B[:, :, 0] = c * sb * x[:, :N] / sx + math.sqrt(1 - c ** 2) * B[:, :, 0]
        cols += [B[:, :, j] for j in range(d.n_baseline)]
    Xr = np.stack(cols, axis=2)
    Xu = np.concatenate([Xr, x[:, :N, None]], axis=2)
    out = {"x": x[:, :N], "x_ext": x, "z": z, "e": e, "eps": eps[:, :N + h], "Xr": Xr, "Xu": Xu}
    if d.n_full_extra:
        rf = d.full_extra_ar1
        vf = rng.standard_normal((S, N, d.n_full_extra))
        F = np.empty_like(vf)
        F[:, 0] = vf[:, 0] / math.sqrt(1 - rf ** 2)
        for i in range(1, N):
            F[:, i] = rf * F[:, i - 1] + vf[:, i]
        if d.full_extra_r2 > 0:
            c = math.sqrt(d.full_extra_r2)
            sx, sf = 1 / math.sqrt(1 - rho ** 2), 1 / math.sqrt(1 - rf ** 2)
            F[:, :, 0] = c * sf * x[:, :N] / sx + math.sqrt(1 - c ** 2) * F[:, :, 0]
        XrF = np.concatenate([Xr, F], axis=2)
        out.update({"XrF": XrF, "XuF": np.concatenate([XrF, x[:, :N, None]], axis=2)})
    return out


def first_scored(d: R2Design, include: np.ndarray) -> int:
    """First-origin rule re-applied to a reduced design: the first included origin t >= first_test whose training
    prefix (included origins s <= t - h - 1) holds at least min_train origins (default: the full design's count)."""
    need = d.min_train if d.min_train is not None else d.first_test - d.horizon
    cum = np.concatenate([[0], np.cumsum(include.astype(int))])
    for t in range(d.first_test, d.n_origins):
        if include[t] and t - d.horizon >= 0 and cum[t - d.horizon] >= need:
            return t
    raise ValueError("no scored origin")


def _wf_pieces(P: dict, d: R2Design, include: np.ndarray, panels=("Xu", "Xr")):
    """Walk-forward forecast loadings for the inclusion mask (excluded origins neither train nor score but keep
    their place in time). Returns (pieces for inference._cw_t, scored grid positions)."""
    N, h = d.n_origins, d.horizon
    f0 = first_scored(d, include)
    pos = np.arange(f0, N)
    pos = pos[include[f0:]]
    last = pos - h - 1                          # training origins s <= t - h - 1
    w = include.astype(float)[None, :, None]
    z, e = P["z"], P["e"]

    def loadings(Xm):
        k = Xm.shape[2]
        Xw = Xm * w
        A = np.cumsum(Xw[:, :, :, None] * Xw[:, :, None, :], axis=1)[:, last]
        rhs = np.stack([np.cumsum(Xw * z[:, :, None], axis=1)[:, last],
                        np.cumsum(Xw * e[:, :, None], axis=1)[:, last]], axis=3)
        G = np.linalg.solve(A + 1e-10 * np.eye(k), rhs)
        Xt = Xm[:, pos]
        return np.einsum("spk,spk->sp", Xt, G[..., 0]), np.einsum("spk,spk->sp", Xt, G[..., 1])

    a_u, c_u = loadings(P[panels[0]])
    a_r, c_r = loadings(P[panels[1]])
    return (z[:, pos], e[:, pos], a_u, c_u, a_r, c_r), pos


def _ols_batch(X: np.ndarray, y: np.ndarray):
    """Batched OLS: X (S, n, k), y (S, n). Returns beta (S, k), residuals (S, n), bread (S, k, k)."""
    XtX = np.einsum("snk,snl->skl", X, X)
    bread = np.linalg.inv(XtX)
    beta = np.einsum("skl,sl->sk", bread, np.einsum("snk,sn->sk", X, y))
    u = y - np.einsum("snk,sk->sn", X, beta)
    return beta, u, bread


def _coef_pvalues(P: dict, d: R2Design, b: float, ivx_ok: bool = True) -> dict:
    """One-sided p-values for b > 0 on the full sample by each registered method (arrays over replications)."""
    X, y = P["Xu"], b * P["z"] + P["e"]
    S, N, k = X.shape
    beta, u, bread = _ols_batch(X, y)
    # Newey-West
    g = X * u[:, :, None]
    Sh = np.einsum("snk,snl->skl", g, g)
    for lag, wgt in zip(range(1, d.nw_lags + 1), _bartlett_weights(d.nw_lags)):
        G = np.einsum("snk,snl->skl", g[:, lag:], g[:, :-lag])
        Sh += wgt * (G + np.transpose(G, (0, 2, 1)))
    cov = np.einsum("skl,slm,smn->skn", bread, Sh, bread)
    t_nw = beta[:, -1] / np.sqrt(cov[:, -1, -1])
    p = {"newey_west": stats.norm.sf(t_nw)}
    # Hodrick 1B with the demeaned null; one-period outcomes r_s = (b/h) x_s + eps_s, s = 0 .. N+h-2
    h = d.horizon
    if h > 1:
        T = N + h - 1
        r1 = b / h * P["x_ext"][:, :T] + P["eps"][:, :T]
        uu = r1 - r1.mean(axis=1, keepdims=True)
        c = np.concatenate([np.zeros((S, 1, k)), np.cumsum(X, axis=1)], axis=1)
        s = np.arange(T)
        hi = np.minimum(s, N - 1) + 1
        lo = np.maximum(0, s - h + 1)
        R = c[:, hi] - c[:, lo]
        gh = R * uu[:, :, None]
        covh = np.einsum("skl,slm,smn->skn", bread, np.einsum("snk,snl->skl", gh, gh), bread)
        p["hodrick_1b"] = stats.norm.sf(beta[:, -1] / np.sqrt(covh[:, -1, -1]))
    # non-overlapping regression, classic SE, Student t
    sel = np.arange(d.nonoverlap_offset, N, int(d.nonoverlap_step))
    Xs, ys = X[:, sel], y[:, sel]
    bs, us, brs = _ols_batch(Xs, ys)
    dof = sel.size - k
    se = np.sqrt(brs[:, -1, -1] * np.sum(us ** 2, axis=1) / dof)
    p["nonoverlap"] = stats.t.sf(bs[:, -1] / se, dof)
    if d.use_ivx and ivx_ok:
        r1 = b / h * P["x"] + P["eps"][:, :N]
        p["ivx"] = np.array([ivx_wald(r1[i], P["x"][i], horizon=h)["p_sign_positive"] for i in range(S)])
        # Stambaugh bias-corrected sign (run.py _persistence): a corrected coefficient <= 0 counts as p = 1
        bc = np.array([stambaugh_bias_correction(y[i], P["x"][i], h)["beta_corrected"] for i in range(S)])
        p["stambaugh_sign"] = np.where(np.isfinite(bc) & (bc > 0), 0.0, 1.0)
    return p, beta[:, -1]


def _segment_sign(P: dict, b: float, mask: np.ndarray, panel: str = "Xu") -> np.ndarray:
    X, y = P[panel][:, mask], (b * P["z"] + P["e"])[:, mask]
    beta, _, _ = _ols_batch(X, y)
    return beta[:, -1] > 0


class FullThresholdSim:
    """Common random numbers: the panel and every walk-forward's loadings are drawn once and reused for all effects
    (forecasts are linear in b). Critical values are size-adjusted from the same draws at b = 0."""

    def __init__(self, d: R2Design, n_sims: int = 1000, seed: int = 0, batch: int = 100):
        d.validate()
        self.d, self.n_sims, self.seed = d, int(n_sims), int(seed)
        rng = np.random.default_rng(seed)
        N = d.n_origins
        self.masks = {"full": np.ones(N, bool)}
        names = d.cycle_names or tuple(f"cycle_{i}" for i in range(len(d.cycles)))
        for nm, (a, b) in zip(names, d.cycles):
            m = np.ones(N, bool)
            m[max(0, a - d.horizon):b] = False          # run.py drop="window": t <= end and target_end(t) = t + h >= start
            try:
                f0 = first_scored(d, m)
            except ValueError:
                f0 = N
            if m[f0:].sum() < 12:
                raise ValueError(f"deleting {nm} leaves too few scored origins")
            self.masks[nm] = m
        self.batches = []
        left = self.n_sims
        while left > 0:
            s = min(batch, left)
            P = simulate_panel(d, rng, s)
            wf = {nm: _wf_pieces(P, d, m) for nm, m in self.masks.items()}
            if d.n_full_extra:
                wf["_full_baseline"] = _wf_pieces(P, d, self.masks["full"], panels=("XuF", "XrF"))
            self.batches.append((P, wf))
            left -= s
        self.crit = {}
        a_full = d.alpha / d.family_size
        for nm in self.masks:
            t0, r0 = self._cw(nm, 0.0)
            level = a_full if nm == "full" else d.alpha
            self.crit[nm] = _size_adjusted_crit(t0, r0, level)
        self.crit["full"]["holm_family_size"] = d.family_size
        self._ivx_cache: dict = {}

    def _cw(self, nm: str, b: float):
        ts, rs = [], []
        for _P, wf in self.batches:
            pieces, pos = wf[nm]
            t, r = _cw_t(b, pieces, self.d.nw_lags, pos)
            ts.append(t)
            rs.append(r)
        return np.concatenate(ts), np.concatenate(rs)

    def clauses(self, b: float, with_ivx: bool = True) -> dict:
        d = self.d
        out = {}
        t, r = self._cw("full", b)
        out["wf_cw"] = np.isfinite(t) & (np.nan_to_num(t, nan=-np.inf) > self.crit["full"]["used"]) & (r > 0)
        out["oos_r2"] = r
        ps, signs = [], []
        for P, _wf in self.batches:
            p, bhat = _coef_pvalues(P, d, b, ivx_ok=with_ivx)
            ps.append(np.max(np.vstack(list(p.values())), axis=0))
        pmax = np.concatenate(ps)
        out["coef_p_max"] = pmax
        out["coef_t3"] = stats.norm.isf(np.clip(pmax, 1e-300, 1.0)) > d.t_promotion
        sp = np.ones(self.n_sims, bool)
        for a, c in d.subperiods:
            m = np.zeros(d.n_origins, bool)
            m[a:c] = True
            sp &= np.concatenate([_segment_sign(P, b, m) for P, _ in self.batches])
        out["subperiods"] = sp
        loco = np.ones(self.n_sims, bool)
        per = {}
        for nm, m in self.masks.items():
            if nm == "full":
                continue
            t, r = self._cw(nm, b)
            ok = np.isfinite(t) & (np.nan_to_num(t, nan=-np.inf) > self.crit[nm]["used"]) & (r > 0)
            ok &= np.concatenate([_segment_sign(P, b, m) for P, _ in self.batches])
            per[nm] = float(ok.mean())
            loco &= ok
        out["loco"] = loco
        out["loco_by_cycle"] = per
        if d.n_full_extra:
            t, r = self._cw("_full_baseline", b)
            fb = (r >= 0) & np.concatenate([_segment_sign(P, b, self.masks["full"], "XuF") for P, _ in self.batches])
        else:
            fb = np.ones(self.n_sims, bool)
        out["full_baseline"] = fb
        out["all"] = out["wf_cw"] & out["coef_t3"] & out["subperiods"] & out["loco"] & out["full_baseline"]
        return out


def _size_adjusted_crit(t0: np.ndarray, r0: np.ndarray, alpha: float) -> dict:
    """As inference.size_adjusted_cw_p: p = max(normal p, (1 + #{t0 >= t}) / (1 + n)) over ALL null draws, so the
    critical value is the smallest t with both p's below alpha (never below the nominal value)."""
    nominal = float(stats.norm.isf(alpha))
    t0f = np.where(np.isfinite(t0), t0, -np.inf)
    n = t0f.size
    size_nom = float(np.mean(t0f > nominal))
    srt = np.sort(t0f)[::-1]
    # p_sim(t) < alpha  <=>  #{t0 >= t} < alpha (1 + n) - 1; take t just above the k-th largest null draw
    k = int(math.ceil(alpha * (1 + n) - 1)) - 1
    crit = np.inf if k < 0 else (nominal if k >= n else max(nominal, float(srt[k])))
    size_used = float((np.isfinite(t0) & (np.nan_to_num(t0, nan=-np.inf) > crit) & (r0 > 0)).mean())
    return {"alpha": alpha, "nominal": nominal, "used": crit, "size_nominal": size_nom, "size_used": size_used,
            "size_adjusted": crit > nominal}


# ---------------------------------------------------------------------------------------------------------------
# effect mapping
# ---------------------------------------------------------------------------------------------------------------
def effect_map(d: R2Design, T: int = 200_000, seed: int = 7) -> dict:
    """Population moments from one long path (no targets): incremental R-squared(b) = b^2 q / (b^2 Vz + 1), with
    q = Var(P_[1,B,x] z) - Var(P_[1,B] z) and Vz = Var(z) (e independent of z when innov_corr = 0; with innov_corr
    the cross moment is included)."""
    dl = R2Design(**{**asdict(d), "n_origins": T, "first_test": T // 2, "cycles": (), "subperiods": ()})
    P = simulate_panel(dl, np.random.default_rng(seed), 1)
    z, e, Xr, Xu = P["z"][0], P["e"][0], P["Xr"][0], P["Xu"][0]

    def proj_var(X, v):
        bb, *_ = np.linalg.lstsq(X, v, rcond=None)
        f = X @ bb
        return f

    fz_u, fz_r = proj_var(Xu, z), proj_var(Xr, z)
    fe_u, fe_r = proj_var(Xu, e), proj_var(Xr, e)
    return {"Vz": float(np.var(z)), "Ve": float(np.var(e)), "Cze": float(np.cov(z, e)[0, 1]),
            "qz_u": float(np.var(fz_u)), "qz_r": float(np.var(fz_r)),
            "qze_u": float(np.cov(fz_u, fe_u)[0, 1]), "qze_r": float(np.cov(fz_r, fe_r)[0, 1]),
            "qe_u": float(np.var(fe_u)), "qe_r": float(np.var(fe_r)), "T": T, "seed": seed}


def incremental_r2(b: float, m: dict) -> float:
    vy = b * b * m["Vz"] + 2 * b * m["Cze"] + m["Ve"]
    expl_u = b * b * m["qz_u"] + 2 * b * m["qze_u"] + m["qe_u"]
    expl_r = b * b * m["qz_r"] + 2 * b * m["qze_r"] + m["qe_r"]
    return (expl_u - expl_r) / vy


def max_incremental_r2(m: dict) -> float:
    """Supremum of incremental_r2(b) as b grows: (qz_u - qz_r) / Vz (the share of z's variance that x adds)."""
    return (m["qz_u"] - m["qz_r"]) / m["Vz"]


def beta_for(r2: float, m: dict) -> float:
    if r2 <= 0:
        return 0.0
    lo, hi = 0.0, 1.0
    while incremental_r2(hi, m) < r2:
        hi *= 2
        if hi > 1e6:
            raise ValueError("effect not reachable")
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if incremental_r2(mid, m) < r2 else (lo, mid)
    return (lo + hi) / 2


# ---------------------------------------------------------------------------------------------------------------
# the gate
# ---------------------------------------------------------------------------------------------------------------
def power_gate(d: R2Design, plausible_oos_r2: float, power: float = 0.8, n_sims: int = 1000, seed: int = 20261216,
               mc_confidence: float = 0.95, grid=GRID, tol: float = 2e-3) -> dict:
    """Full-threshold power at the card's plausible effect, MDE at 80 percent power, and the equivalence bound.

    plausible_oos_r2 is the card's plausible incremental OUT-OF-SAMPLE R-squared over the core baseline (spec v4
    section 5.1 item 1). It is mapped to the population effect whose median simulated walk-forward OOS R-squared
    equals it (OOS R-squared is below the population R-squared because of estimation noise), and power is evaluated
    there. The MDE is the smallest incremental population R-squared whose simulated full-threshold power reaches
    `power` plus the Monte Carlo margin; the grid runs to 0.9 (spec item 3). The equivalence bound is the MDE: a fail
    of this design rules out effects at or above it with at least 80 percent probability (spec item 5).
    """
    sim = FullThresholdSim(d, n_sims=n_sims, seed=seed)
    m = effect_map(d)
    top = min(0.9, 0.995 * max_incremental_r2(m))
    grid = [g for g in grid if g < top] + [round(top, 4)]
    z = float(stats.norm.ppf(mc_confidence))
    target = min(power + z * math.sqrt(power * (1 - power) / n_sims), 1 - 1 / n_sims)
    cache: dict = {}

    def at(r2: float) -> dict:
        if r2 in cache:
            return cache[r2]
        b = beta_for(r2, m)
        c = sim.clauses(b)
        row = {"incremental_population_r2": r2, "beta": b,
               "power_all": float(c["all"].mean()),
               **{f"power_{k}": float(c[k].mean()) for k in CLAUSES},
               "median_oos_r2": float(np.median(c["oos_r2"])), "mean_oos_r2": float(np.mean(c["oos_r2"])),
               "loco_by_cycle": c["loco_by_cycle"]}
        cache[r2] = row
        return row

    null = at(0.0)
    scanned, lo, hi = [null], 0.0, None
    for g in grid:
        r = at(g)
        scanned.append(r)
        if r["power_all"] >= target:
            hi = g
            break
        lo = g
    mde = None
    if hi is not None:
        while hi - lo > tol:
            mid = (lo + hi) / 2
            if at(mid)["power_all"] >= target:
                hi = mid
            else:
                lo = mid
        mde = at(hi)
    # map the plausible OOS R-squared to a population effect (median OOS R-squared is increasing in the effect)
    plaus = None
    if plausible_oos_r2 is not None:
        a, c = 0.0, grid[-1]
        if at(c)["median_oos_r2"] < plausible_oos_r2:
            plaus = {"note": "plausible OOS R-squared above what the design produces at the top of the grid"}
        else:
            for _ in range(14):
                mid = (a + c) / 2
                if at(mid)["median_oos_r2"] < plausible_oos_r2:
                    a = mid
                else:
                    c = mid
            plaus = at(c)
    # pass decision uses the same Monte Carlo margin as the MDE (audit R0 finding 10); also report the conservative
    # bound: power at a POPULATION incremental R-squared equal to the plausible OOS R-squared (finding 11)
    passes = bool(plaus is not None and "power_all" in plaus and plaus["power_all"] >= target)
    conservative = None if plausible_oos_r2 is None or plausible_oos_r2 >= grid[-1] else at(float(plausible_oos_r2))
    return {
        "design": asdict(d), "n_sims": n_sims, "seed": seed, "power_target": power,
        "power_target_mc_adjusted": target, "mc_confidence": mc_confidence,
        "critical_values": sim.crit, "effect_map": m,
        "plausible_oos_r2": plausible_oos_r2, "at_plausible": plaus,
        "power_at_plausible": None if not plaus or "power_all" not in plaus else plaus["power_all"],
        "passes_power_gate": passes,
        "pass_rule": "power at the plausible effect >= power_target_mc_adjusted",
        "power_at_population_r2_equal_to_plausible": None if conservative is None else conservative["power_all"],
        "mde": mde, "mde_incremental_population_r2": None if mde is None else mde["incremental_population_r2"],
        "mde_median_oos_r2": None if mde is None else mde["median_oos_r2"],
        "mde_reached": mde is not None, "grid_top": grid[-1],
        "equivalence_bound_incremental_population_r2": None if mde is None else mde["incremental_population_r2"],
        "equivalence_bound_median_oos_r2": None if mde is None else mde["median_oos_r2"],
        "size_full_threshold": null["power_all"], "scanned": scanned,
        "labels": {
            "incremental_population_r2": "R2(y | 1, core baseline, x) - R2(y | 1, core baseline) in the population",
            "median_oos_r2": "median simulated walk-forward OOS R-squared against the nested core baseline",
            "equivalence_bound": "the MDE: a fail rules out effects at or above it with probability >= 0.8"},
        "limitations": ["Gaussian homoskedastic shocks", "baseline terms have zero true coefficients",
                        "IVX enters for rho_x > 0.9 on the univariate one-period form (as in Round 1)"],
    }
