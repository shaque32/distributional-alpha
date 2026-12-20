"""Ridge (unpenalised intercept), LOO-CV lambda, expanding window, Model C sign restriction."""
from __future__ import annotations
import numpy as np

LAMBDA_GRID = (0.1, 1.0, 10.0)
MIN_TRAIN = 12


def fit_ridge(X, y, lam):
    """Standardise with training moments; intercept unpenalised. Returns dict."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    mu = X.mean(0); sd = X.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    Z = (X - mu) / sd
    ybar = y.mean()
    p = Z.shape[1]
    beta = np.linalg.solve(Z.T @ Z + lam * np.eye(p), Z.T @ (y - ybar))
    return {"mu": mu, "sd": sd, "intercept": ybar, "beta": beta, "lam": lam}


def predict(m, X):
    X = np.atleast_2d(np.asarray(X, float))
    return m["intercept"] + ((X - m["mu"]) / m["sd"]) @ m["beta"]


def loo_cv_lambda(X, y, grid=LAMBDA_GRID):
    """Leave-one-event-out CV (refit incl. standardisation per fold). Ties -> smaller lambda."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    n = len(y); best, best_err = None, np.inf
    for lam in grid:
        err = 0.0
        for i in range(n):
            keep = np.arange(n) != i
            m = fit_ridge(X[keep], y[keep], lam)
            err += (y[i] - predict(m, X[i])[0]) ** 2
        if err < best_err - 1e-15:
            best, best_err = lam, err
    return best


def fit_model_b(X, y, grid=LAMBDA_GRID):
    lam = loo_cv_lambda(X, y, grid)
    return fit_ridge(X, y, lam)


def fit_model_c(X, y, d_col=-1, grid=LAMBDA_GRID):
    """X includes dD in column d_col. Returns dict with 'model' (restricted; beta_D=0 and others
    refit without D if fitted beta_D>0), 'beta_D_unrestricted' (standardised units), 'restricted' flag.
    Predict with predict_c."""
    X = np.asarray(X, float)
    d_col = d_col % X.shape[1]
    unr = fit_model_b(X, y, grid)
    bD = float(unr["beta"][d_col])
    if bD <= 0:
        return {"model": unr, "d_col": d_col, "keep": None, "beta_D_unrestricted": bD,
                "beta_D": bD, "restricted": False}
    keep = [j for j in range(X.shape[1]) if j != d_col]
    red = fit_model_b(X[:, keep], y, grid)
    return {"model": red, "d_col": d_col, "keep": keep, "beta_D_unrestricted": bD,
            "beta_D": 0.0, "restricted": True}


def predict_c(fit, X):
    X = np.atleast_2d(np.asarray(X, float))
    if fit["keep"] is not None:
        X = X[:, fit["keep"]]
    return predict(fit["model"], X)


def expanding_forecasts(X, y, exit_times, decision_times, kind="B", min_train=MIN_TRAIN,
                        grid=LAMBDA_GRID):
    """For each event k: train only on events j with exit_times[j] < decision_times[k]
    (strictly), require >= min_train, else NaN. Rows with NaN features are skipped for training
    and give NaN forecasts. Returns (forecasts, info list)."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    n = len(y); f = np.full(n, np.nan); info = []
    ok = ~np.isnan(X).any(1) & ~np.isnan(y)
    for k in range(n):
        tr = np.array([ok[j] and exit_times[j] < decision_times[k] for j in range(n)])
        info.append({"k": k, "n_train": int(tr.sum()), "train_idx": list(np.where(tr)[0])})
        if tr.sum() < min_train or np.isnan(X[k]).any():
            continue
        if kind == "B":
            m = fit_model_b(X[tr][:, :-1], y[tr], grid)
            f[k] = predict(m, X[k, :-1])[0]
        else:
            c = fit_model_c(X[tr], y[tr], -1, grid)
            f[k] = predict_c(c, X[k])[0]
            info[-1]["beta_D_unrestricted"] = c["beta_D_unrestricted"]
            info[-1]["restricted"] = c["restricted"]
    return f, info
