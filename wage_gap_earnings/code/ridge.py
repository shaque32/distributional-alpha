"""Ridge estimator and model designs P, B, C, C0 (PROTOCOL.md section 3). Library module, no CLI.

Objective: minimize (1/n)||y - a - Zb||^2 + 0.001 ||b||^2, intercept a unpenalized, where Z holds the design
columns standardized with TRAINING means and population SDs (ddof=0). Interactions (S x W, S x G, industry x S)
are formed on the raw scale BEFORE standardization. Columns with zero training variance are dropped.
Because Z is centred on the training data, the solution is a = mean(y), b = (Z'Z/n + lambda I)^-1 Z'(y - a)/n.

Categorical handling: FULL one-hot coding (no reference category) for the fiscal-quarter indicators Q1..Q4 and
for the four-digit industry indicators of industries seen in training. The ridge penalty makes the system
well-posed despite the collinearity with the intercept.

Unseen industries: for a prediction row whose industry did not appear in training, the standardized values of
every industry-indicator and industry x S column are set to 0, so those terms contribute exactly zero to
a + Zb (the row receives the intercept and the common S slope, i.e. no industry-specific effect).

Model P has no fit: Yhat = S.

Protocol v2 additions (referee items 2 and 10, fixed before scoring):
* At each refit S, margin and growth are winsorized at the 1st and 99th percentiles of that refit's training rows
  BEFORE interactions are formed; the same bounds are applied to the rows predicted with that fit. The training
  target is winsorized at its own training 1st/99th percentiles. Scoring always uses the raw target. P = raw S.
* An industry receives its own indicator and S slope only with >= 30 training rows at that refit; seen industries
  below the floor share one pooled "other" indicator and slope. Industries unseen in training get zero effects.
"""
import numpy as np
import pandas as pd

from common import LAMBDA

BASE = ["S", "margin", "growth", "size"]
WINSOR = ["S", "margin", "growth"]
IND_FLOOR = 30
OTHER = "other"
MODELS = ("P", "B", "C", "C0")


def design(df, model, train_industries, ind_group=None):
    """Raw (unscaled) design matrix for model B, C or C0. Industry columns only for `train_industries`.
    ind_group: optional dict industry -> column label (pooled small industries map to OTHER)."""
    if model not in ("B", "C", "C0"):
        raise ValueError(model)
    S = df["S"].astype(float).to_numpy()
    cols = {c: df[c].astype(float).to_numpy() for c in BASE}
    pos = df["pos"].astype(int).to_numpy()
    for q in (1, 2, 3, 4):
        cols[f"fq{q}"] = (pos == q).astype(float)
    ind = df["industry"].astype(str)
    if ind_group is not None:
        ind = ind.map(ind_group).fillna("__unseen__")
    ind = ind.to_numpy()
    for k in train_industries:
        d = (ind == k).astype(float)
        cols[f"ind_{k}"] = d
        cols[f"indS_{k}"] = d * S
    W = df["W"].astype(float).to_numpy()
    cols["W"] = W
    cols["SxW"] = S * W
    if model in ("C", "C0"):
        G = df["G"].astype(float).to_numpy()
        cols["G"] = G
        if model == "C":
            cols["SxG"] = S * G
    return pd.DataFrame(cols, index=df.index)


def ridge_fit(X, y, lam=LAMBDA):
    """X: (n,p) raw array, y: (n,). Returns dict(mean, sd, keep, a, b)."""
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    n = len(y)
    mu = X.mean(axis=0)
    sd = X.std(axis=0)                  # population SD of the training rows
    keep = sd > 1e-12                   # zero-variance columns dropped
    Z = (X[:, keep] - mu[keep]) / sd[keep]
    a = y.mean()
    p = Z.shape[1]
    b = np.linalg.solve(Z.T @ Z / n + lam * np.eye(p), Z.T @ (y - a) / n) if p else np.zeros(0)
    return {"mean": mu, "sd": sd, "keep": keep, "a": a, "b": b}


def ridge_predict(fit, X, zero_mask=None):
    """zero_mask: optional (n, p) boolean array; masked standardized entries are set to 0 (zero contribution)."""
    X = np.asarray(X, float)
    k = fit["keep"]
    Z = (X[:, k] - fit["mean"][k]) / fit["sd"][k]
    if zero_mask is not None:
        Z = np.where(np.asarray(zero_mask)[:, k], 0.0, Z)
    return fit["a"] + Z @ fit["b"]


def clip_frame(df, bounds):
    out = df.copy()
    for c, (lo, hi) in bounds.items():
        out[c] = out[c].astype(float).clip(lo, hi)
    return out


class FittedModel:
    def __init__(self, model, train_df, y, lam=LAMBDA):
        self.model = model
        self.bounds = {c: tuple(np.percentile(train_df[c].astype(float), [1, 99])) for c in WINSOR}
        tr = clip_frame(train_df, self.bounds)
        ylo, yhi = np.percentile(np.asarray(y, float), [1, 99])
        y = np.clip(np.asarray(y, float), ylo, yhi)
        counts = tr["industry"].astype(str).value_counts()
        self.seen = set(counts.index)
        self.ind_group = {k: (k if n >= IND_FLOOR else OTHER) for k, n in counts.items()}
        self.industries = sorted(set(self.ind_group.values()))
        X = design(tr, model, self.industries, self.ind_group)
        self.columns = list(X.columns)
        self.fit = ridge_fit(X.to_numpy(), y, lam)

    def predict(self, df):
        df = clip_frame(df, self.bounds)
        X = design(df, self.model, self.industries, self.ind_group)
        assert list(X.columns) == self.columns
        unseen = ~df["industry"].astype(str).isin(self.seen).to_numpy()
        ind_cols = np.array([c.startswith("ind_") or c.startswith("indS_") for c in self.columns])
        mask = np.outer(unseen, ind_cols)
        return ridge_predict(self.fit, X.to_numpy(), mask)


def fit_and_predict(model, train_df, y, pred_df):
    if model == "P":
        return pred_df["S"].astype(float).to_numpy()
    return FittedModel(model, train_df, y).predict(pred_df)
