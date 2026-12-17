"""CR2 cluster-robust inference for one coefficient of a weighted least-squares fit, with Satterthwaite
(Bell-McCaffrey / Imbens-Kolesar) degrees of freedom, built once per design so that many outcome vectors can be
tested cheaply (the CR2 adjustment and the df depend on the design and weights only, never on the outcome).

Notation: transformed design Xt = sqrt(w) X, S = (Xt'Xt)^-1, coefficient of interest = column `col`;
z = Xt S e_col so b_hat = z' (sqrt(w) y). For cluster g, A_g = (I - H_gg)^(-1/2) (symmetric; Moore-Penrose on
zero eigenvalues, which arise when a fixed effect is nested in the cluster), a_g = A_g z_g, and
V_CR2 = sum_g (a_g' u_g)^2 with u = M sqrt(w) y. Two-way (A and B): V = V_A + V_B - V_AxB, each CR2-adjusted; if
V <= 0 the larger one-way variance is used. Satterthwaite df: V = e'Be under the working model e ~ N(0, I) with
B = sum_g s_g v_g v_g', v_g = M P_g' a_g; df = tr(B)^2 / tr(B^2). Gram entries v_g'v_h = O_gh - q_g' S q_h with
O_gh = sum over cells in both clusters of a_g a_h and q_g = Xt_g' a_g, so the df needs no n x n matrix.

`cr2_generic` is an independent slow implementation (explicit matrices, any contrast, any number of equations) used
by the tests and the stacked-regression equivalence check.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from scipy import stats


def _inv_sqrt_psd(M: np.ndarray, tol: float = 1e-10) -> np.ndarray:
    lam, V = np.linalg.eigh((M + M.T) / 2)
    inv = np.where(lam > tol, 1 / np.sqrt(np.clip(lam, tol, None)), 0.0)
    return (V * inv) @ V.T


def _labels(x) -> np.ndarray:
    return np.unique(np.asarray(x), return_inverse=True)[1]


class OneWay:
    def __init__(self, Xt: np.ndarray, S: np.ndarray, z: np.ndarray, labels):
        g = _labels(labels)
        self.g = g
        self.G = int(g.max()) + 1
        n = len(g)
        a = np.empty(n)
        order = np.argsort(g, kind="stable")
        bounds = np.searchsorted(g[order], np.arange(self.G + 1))
        sizes = np.diff(bounds)
        single = order[bounds[:-1][sizes == 1]]                 # singleton clusters: vectorised HC2 form
        if len(single):
            h = np.einsum("ik,kl,il->i", Xt[single], S, Xt[single])
            a[single] = np.where(1 - h > 1e-10, z[single] / np.sqrt(np.clip(1 - h, 1e-10, None)), 0.0)
        for k in np.flatnonzero(sizes > 1):
            idx = order[bounds[k]:bounds[k + 1]]
            Xg = Xt[idx]
            H = Xg @ S @ Xg.T
            a[idx] = _inv_sqrt_psd(np.eye(len(idx)) - H) @ z[idx]
        self.a = a
        self.C = sp.csr_matrix((a, (g, np.arange(n))), shape=(self.G, n))
        self.Q = np.asarray(self.C @ Xt).T                      # K x G

    def var(self, U: np.ndarray) -> np.ndarray:
        c = self.C @ U
        return (np.asarray(c) ** 2).sum(0)


def _pair_overlap(A: OneWay, B: OneWay):
    """Sparse O_AB as (gA, gB, value) over pairs of clusters that share cells."""
    key = A.g.astype(np.int64) * B.G + B.g
    uk, inv = np.unique(key, return_inverse=True)
    val = np.bincount(inv, weights=A.a * B.a)
    return uk // B.G, uk % B.G, val


def _block_sq(A: OneWay, B: OneWay, S: np.ndarray, same: bool) -> tuple[float, float]:
    """Returns (sum of squared Gram entries over the A x B block, trace contribution if same)."""
    if same:
        diag = np.bincount(A.g, weights=A.a ** 2, minlength=A.G)
        gA, gB, val = np.arange(A.G), np.arange(A.G), diag
    else:
        gA, gB, val = _pair_overlap(A, B)
    SA = S @ A.Q
    cross = np.einsum("kp,kp->p", SA[:, gA], B.Q[:, gB])        # q_g' S q_h on overlapping pairs
    MA, MB = A.Q @ A.Q.T, B.Q @ B.Q.T
    full = float(np.trace(S @ MA @ S @ MB))
    sq = float((val ** 2).sum() - 2 * (val * cross).sum() + full)
    tr = float((val - cross).sum()) if same else 0.0
    return sq, tr


class CR2Design:
    """clusterings: dict name -> labels (one-way) or ("twoway", labels_a, labels_b)."""

    def __init__(self, X: np.ndarray, w: np.ndarray, clusterings: dict, col: int = 0, df: bool = True):
        w = np.asarray(w, float)
        self.sw = np.sqrt(w)
        Xt = X * self.sw[:, None]
        XtX = Xt.T @ Xt
        self.S = np.linalg.pinv(XtX, rcond=1e-12, hermitian=True)
        self.Xt = Xt
        self.z = Xt @ self.S[:, col]
        self.P = self.S @ Xt.T                                       # K x n, coefficient map
        self.n, self.K = Xt.shape
        self.parts, self.spec = {}, {}
        for name, spec in clusterings.items():
            if isinstance(spec, tuple) and spec[0] == "twoway":
                la, lb = np.asarray(spec[1]), np.asarray(spec[2])
                lab = _labels(la).astype(np.int64) * (int(_labels(lb).max()) + 1) + _labels(lb)
                self.parts[name] = [(+1, self._ow(la)), (+1, self._ow(lb)), (-1, self._ow(lab))]
            else:
                self.parts[name] = [(+1, self._ow(np.asarray(spec)))]
            self.spec[name] = spec
        self.df = {k: self._df(v) for k, v in self.parts.items()} if df else {}
        self.n_clusters = {k: [p.G for _, p in v] for k, v in self.parts.items()}

    def _ow(self, labels) -> OneWay:
        if not hasattr(self, "_cache"):
            self._cache = {}
        key = _labels(labels).tobytes()
        if key not in self._cache:
            self._cache[key] = OneWay(self.Xt, self.S, self.z, labels)
        return self._cache[key]

    def _df(self, parts) -> float:
        tr, sq = 0.0, 0.0
        for i, (si, A) in enumerate(parts):
            for j, (sj, B) in enumerate(parts):
                if j < i:
                    continue
                s, t = _block_sq(A, B, self.S, i == j)
                mult = 1 if i == j else 2
                sq += si * sj * mult * s
                if i == j:
                    tr += si * t
        return tr * tr / sq

    def fit(self, Y: np.ndarray) -> dict:
        """Y: n or n x R outcomes (untransformed). Returns b (R,) and se per clustering (R,)."""
        Y = np.asarray(Y, float)
        one = Y.ndim == 1
        Yt = (Y if not one else Y[:, None]) * self.sw[:, None]
        U = Yt - self.Xt @ (self.P @ Yt)
        out = {"b": self.z @ Yt}
        for name, parts in self.parts.items():
            vs = [s * p.var(U) for s, p in parts]
            v = np.sum(vs, axis=0)
            if len(parts) > 1:
                v = np.where(v > 0, v, np.maximum(vs[0], vs[1]))
            out[f"se_{name}"] = np.sqrt(v)
        if one:
            out = {k: float(v[0]) for k, v in out.items()}
        return out


# ------------------------------------------------------------------------------------------- slow reference
def cr2_generic(X: np.ndarray, w: np.ndarray, y: np.ndarray, clusters, contrast: np.ndarray,
                df: bool = True) -> dict:
    """Explicit-matrix CR2 for contrast'beta (any design), one-way clusters or ("twoway", a, b). For tests."""
    sw = np.sqrt(np.asarray(w, float))
    Xt, yt = X * sw[:, None], y * sw
    S = np.linalg.pinv(Xt.T @ Xt, rcond=1e-12, hermitian=True)
    beta = S @ Xt.T @ yt
    n = len(yt)
    M = np.eye(n) - Xt @ S @ Xt.T
    u = M @ yt
    c = Xt @ S @ contrast

    def comps(labels):
        lab = np.asarray(labels)
        out = []
        for g in np.unique(lab):
            idx = np.flatnonzero(lab == g)
            A = _inv_sqrt_psd(M[np.ix_(idx, idx)])
            ag = np.zeros(n)
            ag[idx] = A @ c[idx]
            out.append(ag)
        return np.array(out)

    if isinstance(clusters, tuple) and clusters[0] == "twoway":
        la, lb = np.asarray(clusters[1]).astype(str), np.asarray(clusters[2]).astype(str)
        sets = [(+1, comps(la)), (+1, comps(lb)), (-1, comps(np.char.add(np.char.add(la, "|"), lb)))]
    else:
        sets = [(+1, comps(clusters))]
    vs = [s * float(((A @ u) ** 2).sum()) for s, A in sets]
    v = sum(vs)
    if len(sets) > 1 and v <= 0:
        v = max(vs[0], vs[1])
    res = {"b": float(contrast @ beta), "se": float(np.sqrt(v))}
    if df:
        B = sum(s * (A @ M).T @ (A @ M) for s, A in sets)
        res["df"] = float(np.trace(B) ** 2 / np.trace(B @ B))
    return res


def t_crit(alpha_one_sided: float, df: float) -> float:
    return float(stats.t.isf(alpha_one_sided, df))
