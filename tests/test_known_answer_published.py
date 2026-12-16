"""Filled-in versions of the placeholder in tests/test_known_answer.py (director decision 18). The protected file keeps its
skipped placeholder; src/run.py runs this file with it before every counted run and refuses on any skip here.
"""
"""Known-answer tests (spec section 7). Must pass, without skips, before any run is recorded (decision 18).

The quant engine (src/evaluation/inference.py) is written by the builder in Wave 4. Until it exists, the
engine tests are skipped, not passed. Published reference values (never typed from memory) are reproduced from
sourced data in tests/data/known_answer/ (README.md there); those tests fail, rather than skip, without the engine.
"""
import bz2
import gzip
import hashlib
import importlib
import lzma
import struct
from pathlib import Path

import numpy as np
import pytest

try:
    inf = importlib.import_module("src.evaluation.inference")
except ModuleNotFoundError:
    inf = None

needs_engine = pytest.mark.skipif(inf is None, reason="src/evaluation/inference.py not built yet (Wave 4)")


def _ar1(n, rho, rng):
    e = rng.standard_normal(n)
    u = np.empty(n)
    u[0] = e[0]
    for t in range(1, n):
        u[t] = rho * u[t - 1] + e[t]
    return u








# ---------------------------------------------------------------------------------------------------------------
# Published reference values (spec section 7: "textbook Newey-West, Hodrick, and Clark-West cases with published
# answers"). The data files are stored byte for byte as distributed upstream in tests/data/known_answer/ (README.md
# there: source URLs, licences); each is checked against its sha256 before use. Every expected number below is copied
# from the fetched source named next to it; the tolerance is half a unit in the last printed decimal (the published
# rounding). These tests are deliberately not skipped when the engine is missing: they fail instead.
# ---------------------------------------------------------------------------------------------------------------
KNOWN_ANSWER_DIR = Path(__file__).resolve().parent / "data" / "known_answer"
KNOWN_ANSWER_SHA256 = {
    "Investment.rda": "3baae1aaaa7bac4cac08ca1d55f103f5e22e7d3c9509bd1d76dd55106780bfe0",
    "PublicSchools.rda": "2ae40eda52847a1b365dba1824fb2237cd281add455b6f90ebf49cfca1577a91",
    "rz2013.rda": "9415cbe8fb6332b7c71ce414829cf6eea4c62e60cced65345664e1b9b60f00bf",
}


def _read_rdata(name: str) -> dict:
    """The one object in an R save() file, as {column name: float array}, after checking the file's sha256.

    Minimal reader of R's XDR serialization (formats 2 and 3; gzip, bzip2 or xz), enough for the reference files: a
    numeric matrix or time series with dimnames, or a data frame of numeric columns. Anything else raises. An R integer
    NA becomes NaN (R's numeric NA is already a NaN)."""
    raw = (KNOWN_ANSWER_DIR / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == KNOWN_ANSWER_SHA256[name], f"{name} differs from the stored reference"
    b = (gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else bz2.decompress(raw) if raw[:3] == b"BZh"
         else lzma.decompress(raw))
    if b[:5] not in (b"RDX2\n", b"RDX3\n") or b[5:7] != b"X\n":
        raise ValueError(f"{name}: not an XDR R save file")
    pos, refs = 7, []

    def i32() -> int:
        nonlocal pos
        pos += 4
        return struct.unpack(">i", b[pos - 4:pos])[0]

    def item():
        nonlocal pos
        flags = i32()
        kind, has_attr, has_tag = flags & 0xFF, flags & (1 << 9), flags & (1 << 10)
        if kind == 254:                                   # NULL
            return None
        if kind == 255:                                   # reference to an earlier symbol
            return refs[(flags >> 8 or i32()) - 1]
        if kind == 1:                                     # symbol
            sym = ("symbol", item())
            refs.append(sym)
            return sym
        if kind == 2:                                     # pairlist (attributes, the saved objects)
            out = {}
            while True:
                if has_attr:
                    item()
                tag = item() if has_tag else None
                out[tag[1] if tag else len(out)] = item()
                flags = i32()
                kind, has_attr, has_tag = flags & 0xFF, flags & (1 << 9), flags & (1 << 10)
                if kind == 254:
                    return out
                if kind != 2:
                    raise ValueError(f"{name}: unexpected pairlist tail type {kind}")
        if kind == 9:                                     # string
            n = i32()
            if n == -1:
                return None
            pos += n
            return b[pos - n:pos].decode("utf-8", errors="replace")
        if kind in (10, 13, 14, 16, 19):                  # logical, integer, double, character, list
            n = i32()
            if kind == 14:
                value = np.frombuffer(b, dtype=">f8", count=n, offset=pos).astype(float)
                pos += 8 * n
            elif kind in (10, 13):
                ints = np.frombuffer(b, dtype=">i4", count=n, offset=pos)
                value = np.where(ints == np.iinfo(np.int32).min, np.nan, ints.astype(float))
                pos += 4 * n
            else:
                value = [item() for _ in range(n)]
            return {"value": value, "attr": item() if has_attr else {}}
        raise ValueError(f"{name}: R serialization type {kind} not supported by this reader")

    version = i32()
    i32(), i32()
    if version == 3:
        n_enc = i32()                                     # native encoding name
        pos += n_enc
    (obj,) = item().values()
    attr = obj["attr"]
    if "dim" in attr:                                     # matrix / multivariate time series, column-major
        nrow, ncol = (int(v) for v in attr["dim"]["value"])
        names = attr["dimnames"]["value"][1]["value"]
        cols = np.asarray(obj["value"]).reshape(ncol, nrow)
        out = dict(zip(names, cols))
        if "tsp" in attr:
            out["__tsp__"] = attr["tsp"]["value"]
        return out
    names = attr["names"]["value"]
    return {n: np.asarray(c["value"], dtype=float) for n, c in zip(names, obj["value"])}


def _check_published(got, published, decimals, what):
    """got must round to the published figure: |got - published| <= half a unit in the last printed decimal."""
    got, published = np.atleast_1d(np.asarray(got, dtype=float)), np.atleast_1d(np.asarray(published, dtype=float))
    tol = 0.5 * 10.0 ** (-decimals) + 1e-12
    bad = np.abs(got - published) > tol
    assert not bad.any(), f"{what}: computed {got[bad]} vs published {published[bad]} (tolerance {tol:g})"


# Zeileis, A. (2004), "Econometric Computing with HC and HAC Covariance Matrix Estimators", Journal of Statistical
# Software 11(10), doi:10.18637/jss.v011.i10, in the version shipped as the vignette of the R package sandwich 3.1-3,
# fetched from https://github.com/cran/sandwich/blob/7d3468d34fdaeaab40b64759ed6a953f69c0b3fb/inst/doc/sandwich.pdf
# (sha256 bd6edc7747e13f33664ac8824bbbc9977b31e9017e5599cba53301386e50e27d).
# Section 4.2 "Testing coefficients in time-series data", page 11: output of
#   fm.inv <- lm(RealInv ~ RealGNP + RealInt, data = Investment)
#   coeftest(fm.inv, df = Inf, vcov = NeweyWest(fm.inv, lag = 4, prewhite = FALSE))
# Rows (Intercept), RealGNP, RealInt; columns Estimate, Std. Error, z value.
NW_INVESTMENT_PUBLISHED = {"estimate": ([-12.5336, 0.1691, -1.0014], 4),
                           "std_error": ([18.9583, 0.0168, 3.3424], 4),
                           "z": ([-0.66, 10.10, -0.30], 2)}
# Same vignette, Section 4.1 "Testing coefficients in cross-sectional data", page 10: output of
#   ps <- na.omit(PublicSchools); ps$Income <- ps$Income * 0.0001
#   fm.ps <- lm(Expenditure ~ Income + I(Income^2), data = ps)
#   coeftest(fm.ps, df = Inf, vcov = vcovHC(fm.ps, type = "HC0"))
# Rows (Intercept), Income, I(Income^2); columns Estimate, Std. Error, z value.
HC0_PUBLIC_SCHOOLS_PUBLISHED = {"estimate": ([833, -1834, 1587], 0),
                                "std_error": ([461, 1243, 830], 0),
                                "z": ([1.81, -1.48, 1.91], 2)}
# forecastdom 0.1.1 (CRAN, 2026-11-01) vignette "Replicating Rapach & Zhou (2013)", fetched from
# https://github.com/cran/forecastdom/blob/4a93368af7df9bad3c712b456071dcf4f386a4b0/inst/doc/rz2013-cw-macro.html
# (sha256 b4e3cc3416de7ebfe4c5fb387eafb08b240b33345e88b6ea35bb9c0929fb568a), table under "Macro predictors":
# run_cw(rz2013, c("DP", "EP", "NTIS", "TBL", "INFL_lag"), R = 241), printed with digits = 3.
# predictor: (R2_OS in percent, CW stat, p-value). Printed output of an independent R implementation (cw_test), not a
# value from a peer-reviewed paper.
CW_RZ2013_PUBLISHED = {"DP": (0.129, 1.621, 0.053), "EP": (-1.452, 1.469, 0.071), "NTIS": (-0.761, 0.311, 0.378),
                       "TBL": (-0.043, 1.308, 0.095), "INFL_lag": (-0.086, 0.047, 0.481)}


def _published_newey_west_investment():
    """Newey-West (1987), Bartlett kernel, lag 4, no prewhitening, no small-sample adjustment (sandwich's NeweyWest
    default adjust = FALSE): the estimator newey_west_cov implements. Greene (1993) Table 15.1 data; 1963 has no
    RealInt (it is a first difference) and is dropped, as lm does, leaving 19 annual observations."""
    d = _read_rdata("Investment.rda")
    assert list(d["__tsp__"]) == [1963.0, 1982.0, 1.0]
    y, gnp, rint = d["RealInv"], d["RealGNP"], d["RealInt"]
    ok = np.isfinite(y) & np.isfinite(gnp) & np.isfinite(rint)
    assert ok.sum() == 19 and not ok[0]
    X = np.column_stack([np.ones(ok.sum()), gnp[ok], rint[ok]])
    beta = np.linalg.lstsq(X, y[ok], rcond=None)[0]
    se = np.sqrt(np.diag(inf.newey_west_cov(X, y[ok] - X @ beta, lags=4)))
    for key, got in (("estimate", beta), ("std_error", se), ("z", beta / se)):
        _check_published(got, *NW_INVESTMENT_PUBLISHED[key], what=f"Newey-West Investment {key}")


def _public_schools_design():
    d = _read_rdata("PublicSchools.rda")
    e, income = d["Expenditure"], d["Income"]
    ok = np.isfinite(e) & np.isfinite(income)
    assert ok.size == 51 and ok.sum() == 50               # one NA (Wisconsin) omitted, as na.omit does
    x = income[ok] * 0.0001
    return np.column_stack([np.ones(x.size), x, x ** 2]), e[ok]


def _published_white_hc0_public_schools():
    """White (1980) HC0 = newey_west_cov with lags = 0 (its docstring)."""
    X, y = _public_schools_design()
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    se = np.sqrt(np.diag(inf.newey_west_cov(X, y - X @ beta, lags=0)))
    for key, got in (("estimate", beta), ("std_error", se), ("z", beta / se)):
        _check_published(got, *HC0_PUBLIC_SCHOOLS_PUBLISHED[key], what=f"HC0 PublicSchools {key}")


def _vignette_recursive_forecasts(y, x, R):
    """The vignette's recursive_forecasts(y, x, R), 0-based: for each target y[k], k = R..N-1, the benchmark is
    mean(y[:k]) and the alternative the OLS fit of y[t] on (1, x[t-1]) over t = 1..k-1, evaluated at x[k-1]."""
    P = y.size - R
    f_bench, f_model = np.empty(P), np.empty(P)
    for j in range(P):
        k = R + j
        f_bench[j] = y[:k].mean()
        a, b = np.linalg.lstsq(np.column_stack([np.ones(k - 1), x[:k - 1]]), y[1:k], rcond=None)[0]
        f_model[j] = a + b * x[k - 1]
    return y[R:], f_bench, f_model


def _published_clark_west_rz2013():
    """Clark-West (2007) MSPE-adjusted statistic, one-step recursive forecasts, out-of-sample 1947-01 to 2010-12.

    Convention: the vignette's cw_test takes the t value of lm(adj ~ 1), whose variance of the mean divides the sum of
    squared deviations by (P - 1) P; clark_west with lags = 0 divides it by P^2 (Newey-West with no lags and no
    small-sample correction, its docstring). So t_lm = t_engine * sqrt((P - 1) / P) exactly, and the published one-sided
    p-value is 1 - Phi(t_lm). The conversion is applied to the engine's output, not fitted."""
    from scipy import stats

    d = _read_rdata("rz2013.rda")
    dates = np.datetime64("1970-01-01") + d["date"].astype("int64").astype("timedelta64[D]")
    R = 241
    assert dates.size == 1009 and str(dates[0]) == "1926-12-01"
    assert str(dates[R - 1]) == "1946-12-01" and str(dates[R]) == "1947-01-01" and str(dates[-1]) == "2010-12-01"
    y = d["eq_prem"]
    for pred, (r2_pub, t_pub, p_pub) in CW_RZ2013_PUBLISHED.items():
        x = d[pred]
        assert np.all(np.isfinite(y)) and np.all(np.isfinite(x))
        yo, f_bench, f_model = _vignette_recursive_forecasts(y, x, R)
        res = inf.clark_west(yo, f_bench, f_model, lags=0)
        P = res["n"]
        assert P == 768
        t_lm = res["t_stat"] * np.sqrt((P - 1) / P)
        _check_published(100 * inf.oos_r2(yo, f_model, f_bench), r2_pub, 3, f"R2_OS {pred}")
        _check_published(t_lm, t_pub, 3, f"Clark-West statistic {pred}")
        _check_published(stats.norm.sf(t_lm), p_pub, 3, f"Clark-West p-value {pred}")
        assert res["p_value"] == pytest.approx(stats.norm.sf(res["t_stat"]))
        assert res["mspe_unrestricted"] == pytest.approx(np.mean((yo - f_model) ** 2))


@pytest.mark.parametrize("case", ["newey_west_lag4_investment", "white_hc0_public_schools",
                                  "clark_west_rz2013_macro"])
def test_published_reference_values(case):
    {"newey_west_lag4_investment": _published_newey_west_investment,
     "white_hc0_public_schools": _published_white_hc0_public_schools,
     "clark_west_rz2013_macro": _published_clark_west_rz2013}[case]()


def test_hodrick_1b_known_answers():
    """Hodrick (1992) estimator 1B (inference.hodrick_1b).

    NO PUBLISHED NUMERIC VALUE ON FREELY OBTAINABLE DATA WAS FOUND.

    Searched on 2026-12-16: a web search for implementations of Hodrick (1992) 1B standard errors with example output
    (R, Stata or Python); the sources of the R packages sandwich 3.1-3 and forecastdom 0.1.1 (no Hodrick estimator);
    Wei and Wright, "Reverse regressions and long-horizon forecasting", FEDS 2009-27
    (https://www.federalreserve.gov/pubs/feds/2009/200927/200927pap.pdf), whose Tables 5 to 9 report Hodrick standard
    errors, but on CRSP value-weighted returns and the CRSP Fama-Bliss one-month rate, which are licensed data, so the
    published figures cannot be reproduced here. No reference value is invented. Instead, three checks:

    1. Published anchor for the h = 1 case. With horizon 1 the rolled-back regressor R_s is x_s itself, and with
       null_resid = "ols" the residuals are the one-period OLS residuals, so 1B is exactly White's HC0. It must
       reproduce the published HC0 output of Zeileis (2004), Section 4.1, page 10 (HC0_PUBLIC_SCHOOLS_PUBLISHED;
       the data are a cross-section, for which the h = 1 formula needs no time ordering).
    2. Exact closed form. Constant regressor only (X = 1), T even, r1[t] = (-1)^t, so mean(r1) = 0 and u_t = r1[t],
       u_t^2 = 1. With n = T - h + 1 origins and n >= h, R_s (the number of regression origins t with
       t <= s <= t + h - 1) is s + 1 for s < h - 1, h for h - 1 <= s <= n - 1 and T - s for s >= n, hence
           Var_1B(b) = (1 / n^2) sum_s R_s^2 = [(h - 1) h (2h - 1) / 3 + (n - h + 1) h^2] / n^2.
       This is also the exact variance of the mean of the h-period sums when the one-period shocks are independent
       with unit variance (shock s enters R_s of the n overlapping sums), i.e. the estimator evaluated at the true
       shock variance returns the true finite-sample variance. The coefficient is the mean of the h-period sums: 0 for
       even h; for odd h the sums alternate +1, -1 from t = 0, so b = 1 / n for odd n and 0 for even n.
    3. Independent brute force. The overlapping target is y_h = A r1 with the n x T indicator matrix
       A[t, s] = 1 if t <= s <= t + h - 1; the 1B covariance is B X' A diag(u^2) A' X B with B = (X'X)^-1 (X the
       regression origins), built here from A directly rather than from the engine's cumulative sums. Interior rows of
       A'X are Hodrick's x_s + x_{s-1} + ... + x_{s-h+1}.
    """
    # 1. h = 1 reduces to White HC0: the published values
    X, y = _public_schools_design()
    res = inf.hodrick_1b(X, y, 1, null_resid="ols")
    for key, got in (("estimate", res["beta"]), ("std_error", res["se"]), ("z", res["t_stat"])):
        _check_published(got, *HC0_PUBLIC_SCHOOLS_PUBLISHED[key], what=f"Hodrick 1B (h = 1) PublicSchools {key}")

    # 2. closed form
    T = 48
    r1 = np.where(np.arange(T) % 2 == 0, 1.0, -1.0)
    for h in (1, 2, 3, 6, 12):
        n = T - h + 1
        assert n >= h
        res = inf.hodrick_1b(np.ones((T, 1)), r1, h)
        var = ((h - 1) * h * (2 * h - 1) / 3 + (n - h + 1) * h ** 2) / n ** 2
        b = (1.0 / n if n % 2 else 0.0) if h % 2 else 0.0
        assert res["n"] == n
        assert res["cov"][0, 0] == pytest.approx(var, rel=1e-12)
        assert res["se"][0] == pytest.approx(np.sqrt(var), rel=1e-12)
        assert res["beta"][0] == pytest.approx(b, abs=1e-12)

    # 3. brute force on a persistent regressor
    rng = np.random.default_rng(1992)
    T = 150
    x = np.empty(T)
    x[0] = rng.standard_normal()
    for t in range(1, T):
        x[t] = 0.9 * x[t - 1] + rng.standard_normal()
    X = np.column_stack([np.ones(T), x, rng.standard_normal(T)])
    r1 = 0.2 + 0.1 * x + rng.standard_normal(T)
    for h in (1, 4, 12):
        n = T - h + 1
        A = np.zeros((n, T))
        for t in range(n):
            A[t, t:t + h] = 1.0
        np.testing.assert_allclose(A @ r1, inf.long_horizon_sum(r1, h), rtol=0, atol=1e-12)
        Xr = X[:n]
        rolled = A.T @ Xr
        for s in range(h - 1, n):
            np.testing.assert_allclose(rolled[s], X[s - h + 1:s + 1].sum(axis=0), rtol=0, atol=1e-12)
        B = np.linalg.inv(Xr.T @ Xr)
        beta = B @ Xr.T @ (A @ r1)
        for null_resid, u in (("demean", r1 - r1.mean()),
                              ("ols", r1 - X @ np.linalg.lstsq(X, r1, rcond=None)[0])):
            cov = B @ (rolled.T @ (u[:, None] ** 2 * rolled)) @ B
            res = inf.hodrick_1b(X, r1, h, null_resid=null_resid)
            np.testing.assert_allclose(res["beta"], beta, rtol=1e-10, atol=1e-12)
            np.testing.assert_allclose(res["cov"], cov, rtol=1e-10, atol=1e-14)
            np.testing.assert_allclose(res["se"], np.sqrt(np.diag(cov)), rtol=1e-10)


