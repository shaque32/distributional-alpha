# Statistical referee, script 2: signal-to-noise (reliability) of G and attenuation of an S*G coefficient.
# Run: /home/user/wgt/events/.venv/bin/python -I /home/user/wgt/ref/scripts/reliability.py
# Inputs (read only): wage/grid.csv. No prices or returns.
import csv, json, math
import numpy as np
W = '/home/user/wgt/'
res = {}
allrows = list(csv.DictReader(open(W + 'wage/grid.csv')))
may = {(r['vintage'], r['industry']): r for r in allrows if r['series'] == 'May annual'}
rec = [r for r in allrows if r['eligible_recommended'] == 'True']
# D cells that belong to recommended chains (same construction as the archivist's analysis.py)
cells = set()
for r in rec:
    codes = r['chain_codes_recommended'].split('>'); t = int(r['vintage'][1:])
    for j, c in enumerate(codes): cells.add((t - 3 + j, c))
D = {(t, c): float(may[('M%d' % t, c)]['D']) for (t, c) in cells if ('M%d' % t, c) in may}
prse = np.array([float(r['mean_prse']) for r in rec if r['mean_prse'] not in ('', 'nan')])
inds = sorted({c for _, c in D}); years = sorted({t for t, _ in D})
M = np.full((len(inds), len(years)), np.nan)
for (t, c), v in D.items(): M[inds.index(c), years.index(t)] = v
res['inputs'] = {'D_cells': len(D), 'industries': len(inds), 'vintages': years,
                 'median_mean_prse_pct': float(np.median(prse)), 'p75_mean_prse_pct': float(np.percentile(prse, 75)), 'p90_mean_prse_pct': float(np.percentile(prse, 90))}

# two-way residual SD of D (check of 0.0287)
R = M.copy()
for _ in range(200):
    R = R - np.nanmean(R, axis=1, keepdims=True); R = R - np.nanmean(R, axis=0, keepdims=True)
res['check_D'] = {'sd_residual_after_industry_and_year': float(np.sqrt(np.nanvar(R, ddof=1)))}

# G (recommended), vintage-demeaned SD (check of 0.0280) and industry+vintage demeaned
Gv = sorted({int(r['vintage'][1:]) for r in rec}); gi = sorted({r['industry'] for r in rec})
G = np.full((len(gi), len(Gv)), np.nan)
for r in rec: G[gi.index(r['industry']), Gv.index(int(r['vintage'][1:]))] = float(r['G_recommended'])
def sd_after(Gm, industry_too):
    X = Gm.copy()
    for _ in range(200):
        X = X - np.nanmean(X, axis=0, keepdims=True)
        if industry_too: X = X - np.nanmean(X, axis=1, keepdims=True)
    return float(np.sqrt(np.nanmean(X ** 2) * X[~np.isnan(X)].size / (X[~np.isnan(X)].size - 1)))
dev_cols = [j for j, t in enumerate(Gv) if t <= 2017]
res['check_G'] = {'sd_G_after_vintage_means_all': sd_after(G, False), 'sd_G_after_vintage_means_dev': sd_after(G[:, dev_cols], False),
                  'sd_G_after_vintage_and_industry_means_all': sd_after(G, True), 'sd_G_after_vintage_and_industry_means_dev': sd_after(G[:, dev_cols], True)}

# ---- variogram of D within industry, after removing the common year effect on each k-difference ----
vario = {}
for k in range(1, 9):
    diffs = []
    for j in range(len(years) - k):
        d = M[:, j + k] - M[:, j]
        d = d[~np.isnan(d)]
        if d.size > 5: diffs.append(d - d.mean())
    d = np.concatenate(diffs)
    mad = 1.4826 * np.median(np.abs(d - np.median(d)))
    vario[k] = {'n': int(d.size), 'var': float(d.var(ddof=1)), 'sd': float(d.std(ddof=1)), 'robust_sd_MAD': float(mad)}
res['variogram_D'] = vario
# model: random-walk signal (innovation var tau2 per year) + panel noise (var sig2, shared panels 4/6, 2/6, 0):
#   V(k) = k*tau2 + 2*sig2*min(k,3)/3
def fit(key, K):
    ks = np.arange(1, K + 1); V = np.array([vario[k][key] ** (2 if key != 'var' else 1) for k in ks])
    A = np.column_stack([ks, 2 * np.minimum(ks, 3) / 3])
    coef, *_ = np.linalg.lstsq(A, V, rcond=None)
    tau2, sig2 = coef
    out = {'tau2': float(tau2), 'sig2': float(sig2), 'sd_noise_D': float(math.sqrt(sig2)) if sig2 > 0 else None,
           'sd_signal_innovation': float(math.sqrt(tau2)) if tau2 > 0 else None}
    if tau2 > 0 and sig2 > 0:
        vs, vn = 14 / 9 * tau2, 28 / 27 * sig2
        out.update({'implied_var_G': vs + vn, 'implied_sd_G': math.sqrt(vs + vn), 'reliability_G': vs / (vs + vn)})
    return out
res['variogram_fit_randomwalk_plus_panel_noise'] = {'classical_var_lags1-6': fit('var', 6), 'classical_var_lags1-8': fit('var', 8),
                                                   'robust_MAD_lags1-6': fit('robust_sd_MAD', 6), 'robust_MAD_lags1-8': fit('robust_sd_MAD', 8)}

# ---- reliability from the published-RSE proxy, with a multiplier k on the proxy noise SD ----
sdG = res['check_G']['sd_G_after_vintage_means_all']; sdG_dev = res['check_G']['sd_G_after_vintage_means_dev']
sdGw_dev = res['check_G']['sd_G_after_vintage_and_industry_means_dev']; sdGw = res['check_G']['sd_G_after_vintage_and_industry_means_all']
base = math.sqrt(2) * float(np.median(prse)) / 100          # 0.01414: P10 and P50 each with RSE = mean RSE, independent
# noise autocorrelation of G implied by the panel weights
def gw(s):
    w = {}
    for p in range(2 * s - 5, 2 * s + 1): w[p] = w.get(p, 0) + 1 / 6
    for j in (1, 2, 3):
        for p in range(2 * (s - j) - 5, 2 * (s - j) + 1): w[p] = w.get(p, 0) - 1 / 18
    return w
w0 = gw(0); v0 = sum(v * v for v in w0.values())
rho = [sum(w0.get(p, 0) * gw(k).get(p, 0) for p in range(-11, 2 * k + 1)) / v0 for k in range(0, 10)]
def within_factor(T):
    # share of noise variance of G that survives removing the industry mean over T consecutive vintages
    C = np.array([[rho[abs(i - j)] for j in range(T)] for i in range(T)])
    return float(1 - C.mean())
tab = []
for k in (1.0, 1.25, 1.5, 1.75, 1.9465):
    sn = k * base; vn = 28 / 27 * sn ** 2
    rel = 1 - vn / sdG ** 2
    rel_dev = 1 - vn / sdG_dev ** 2
    # within-industry (after B's industry slopes on S absorb the industry mean of G): 7 dev vintages
    vn_w = vn * within_factor(7)
    rel_w = 1 - vn_w / sdGw_dev ** 2
    tab.append({'noise_multiplier_k': k, 'sd_noise_D': round(sn, 5), 'sd_noise_G': round(math.sqrt(vn), 5),
                'reliability_G_all': round(rel, 3), 'reliability_G_dev': round(rel_dev, 3),
                'reliability_G_within_industry_dev_T7': round(rel_w, 3),
                'coefficient_attenuation_factor': round(max(rel_dev, 0), 3),
                'sample_inflation_needed_1_over_reliability': (round(1 / rel_dev, 2) if rel_dev > 0 else None)})
res['reliability_from_RSE_proxy'] = {'base_sd_noise_D_k1': base, 'noise_within_industry_survival_factor_T7': within_factor(7),
                                    'sd_G_dev': sdG_dev, 'sd_G_within_industry_dev': sdGw_dev, 'table': tab,
                                    'k_at_which_all_of_var_G_is_noise': sdG / (math.sqrt(28 / 27) * base)}
# heterogeneity: reliability by published mean RSE of the cell (noise sd = sqrt(2)*prse) vs constant signal variance
pr = np.array([float(r['mean_prse']) if r['mean_prse'] not in ('', 'nan') else np.nan for r in rec])
gv = np.array([float(r['G_recommended']) for r in rec])
tv = np.array([int(r['vintage'][1:]) for r in rec])
gd = gv.copy()
for t in set(tv): gd[tv == t] -= gv[tv == t].mean()
ok = ~np.isnan(pr)
q = np.nanpercentile(pr, [0, 25, 50, 75, 100])
het = []
for a, b in zip(q[:-1], q[1:]):
    m = ok & (pr >= a) & ((pr < b) if b < q[-1] else (pr <= b))
    if m.sum() > 10:
        het.append({'mean_prse_range_pct': [float(a), float(b)], 'n': int(m.sum()), 'sd_G': float(gd[m].std(ddof=1)),
                    'proxy_sd_noise_G': float(math.sqrt(28 / 27) * math.sqrt(2) * np.mean(pr[m]) / 100)})
res['sd_G_by_published_RSE_quartile'] = het
res['corr_absG_with_mean_prse'] = float(np.corrcoef(np.abs(gd[ok]), pr[ok])[0, 1])
# employment size: small industries (more sampling error) vs large
emp = np.array([float(r['tot_emp']) if r['tot_emp'] not in ('', 'nan') else np.nan for r in rec])
ok2 = ~np.isnan(emp)
qs = np.nanpercentile(emp, [0, 25, 50, 75, 100]); bysize = []
for a, b in zip(qs[:-1], qs[1:]):
    m = ok2 & (emp >= a) & ((emp < b) if b < qs[-1] else (emp <= b))
    bysize.append({'tot_emp_range': [float(a), float(b)], 'n': int(m.sum()), 'sd_G': float(gd[m].std(ddof=1))})
res['sd_G_by_employment_quartile'] = bysize

# ---- cell-specific proxy noise (each cell's own published mean RSE) instead of the median ----
okp = ~np.isnan(pr)
nv = 28 / 27 * 2 * (pr[okp] / 100) ** 2
devm = tv[okp] <= 2017
res['reliability_cell_specific_proxy'] = {
    'mean_proxy_noise_var_G_all': float(nv.mean()), 'var_G_after_vintage_means_all': float(gd[okp].var(ddof=1)),
    'reliability_all': float(1 - nv.mean() / gd[okp].var(ddof=1)),
    'mean_proxy_noise_var_G_dev': float(nv[devm].mean()), 'var_G_after_vintage_means_dev': float(gd[okp][devm].var(ddof=1)),
    'reliability_dev': float(1 - nv[devm].mean() / gd[okp][devm].var(ddof=1)),
    'share_of_cells_where_proxy_noise_sd_exceeds_sd_G_dev': float((np.sqrt(nv[devm]) > gd[okp][devm].std(ddof=1)).mean()),
    'reliability_dev_excluding_top_RSE_quartile': float(1 - nv[devm & (pr[okp] < 1.7)].mean() / gd[okp][devm & (pr[okp] < 1.7)].var(ddof=1)),
    'note': 'noise var per cell = (28/27)*2*(mean_prse/100)^2: P10 and P50 each given the RSE of the mean wage, independent; a caution, not a measured percentile error'}

top = okp & (pr >= 1.7)
res['top_RSE_quartile_share'] = {'share_of_cells_all': float(top.sum() / okp.sum()), 'share_of_sum_G2_all': float((gd[top] ** 2).sum() / (gd[okp] ** 2).sum()),
    'share_of_cells_dev': float((top & (tv <= 2017)).sum() / (okp & (tv <= 2017)).sum()),
    'share_of_sum_G2_dev': float((gd[top & (tv <= 2017)] ** 2).sum() / (gd[okp & (tv <= 2017)] ** 2).sum())}
json.dump(res, open(W + 'ref/out/reliability.json', 'w'), indent=1)
print(json.dumps({k: res[k] for k in ('check_D','check_G','reliability_cell_specific_proxy','top_RSE_quartile_share')}, indent=1))
