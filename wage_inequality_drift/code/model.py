"""Frozen B / C / diagnostic designs and expanding-window ridge (closed form)."""
import numpy as np, pandas as pd

LAMBDA = 10.0      # frozen penalty on standardized slopes; intercepts unpenalized
WARMUP = 250       # completed outcomes before the first forecast

def design(df, model):
    X = pd.DataFrame(index=df.index)
    X["S"], X["W"], X["SxW"] = df.S, df.W, df.S * df.W
    for c in ["labor_intensity", "log_size", "momentum", "first_reaction"]:
        X[c] = df[c]
    inds = sorted(df.industry.unique())
    for k in inds[1:]:
        X[f"ind_{k}"] = (df.industry == k).astype(float)
    for k in inds:
        X[f"Sxind_{k}"] = df.S * (df.industry == k)
    if model in ("C", "diag"):
        X["G"] = df.G
    if model == "C":
        X["SxG"] = df.S * df.G
    return X

def ridge_fit(X, y, lam=LAMBDA):
    mu, sd = X.mean(axis=0), X.std(axis=0).replace(0, 1.0)
    Z = (X - mu) / sd
    Z = np.column_stack([np.ones(len(Z)), Z.values])
    P = lam * np.eye(Z.shape[1]); P[0, 0] = 0
    beta = np.linalg.solve(Z.T @ Z + P, Z.T @ y.values)
    return mu, sd, beta

def ridge_predict(fit, X):
    mu, sd, beta = fit
    Z = np.column_stack([np.ones(len(X)), ((X - mu) / sd).values])
    return Z @ beta

def expanding_forecasts(df, model, y_col="excess_ret"):
    """df sorted by signal_frozen_close; train only on rows whose exit (label) completed before the forecast date."""
    df = df.sort_values("signal_frozen_close").reset_index(drop=True)
    X = design(df.fillna({"first_reaction": 0.0}), model)
    preds = np.full(len(df), np.nan)
    for i in range(len(df)):
        done = df.exit_close < df.signal_frozen_close[i]
        if done.sum() < WARMUP:
            continue
        fit = ridge_fit(X[done], df.loc[done, y_col])
        preds[i] = ridge_predict(fit, X.iloc[[i]])[0]
    return preds

def residual_sxg_share(df):
    """Share of S*G variance not explained by the B design (computed on inputs only, no outcomes)."""
    XB = design(df, "B"); sxg = df.S * df.G
    Z = np.column_stack([np.ones(len(XB)), XB.values])
    b, *_ = np.linalg.lstsq(Z, sxg.values, rcond=None)
    r = sxg.values - Z @ b
    return float(r.var() / sxg.var())
