# Statistical referee, script 1: independence and effective N of the wage-gap signal G.
# Run: /home/user/wgt/events/.venv/bin/python -I /home/user/wgt/ref/scripts/independence.py
# Inputs (read only): wage/grid.csv, events/out/nyse_sessions_2003_2023.csv. No prices or returns are used.
import csv, json, math, sys
import numpy as np

W = '/home/user/wgt/'
OUT = W + 'ref/out/'
res = {}

# ---------- sessions and split ----------
sess = [r['date'] for r in csv.DictReader(open(W + 'events/out/nyse_sessions_2003_2023.csv'))]
def nsess(a, b):  # inclusive
    return sum(1 for d in sess if a <= d <= b)
REC_START, REC_END = '2012-03-27', '2022-03-30'
rec_sessions = [d for d in sess if REC_START <= d <= REC_END]
n_rec = len(rec_sessions)
i70 = math.floor(0.70 * n_rec)
DEV_END_EXCL = '2019-03-29'
dev_sessions = [d for d in rec_sessions if d < DEV_END_EXCL]
res['split'] = {
    'recommended_sessions': n_rec,
    'session_at_70pct_index': rec_sessions[i70],
    'dev_sessions_before_2019-03-29': len(dev_sessions),
    'holdout_sessions': n_rec - len(dev_sessions),
    'holdout_share': round((n_rec - len(dev_sessions)) / n_rec, 4),
    'dev_years_252': round(len(dev_sessions) / 252, 3),
    'dev_nonoverlapping_20session_blocks': len(dev_sessions) // 20,
    'dev_sessions_after_purging_last_20': len(dev_sessions) - 20,
}
# where would the prior study's own final-30% boundary have been (strict 757 sessions; lenient 1,952)?
strict = [d for d in sess if ('2016-03-30' <= d <= '2018-03-29') or ('2021-03-31' <= d <= '2022-03-30')]
lenient = [d for d in sess if '2016-03-30' <= d <= '2023-12-29']
res['prior_boundaries_if_final_30pct'] = {
    'strict_sessions': len(strict), 'strict_holdout_first_session': strict[math.floor(0.7 * len(strict))],
    'lenient_sessions': len(lenient), 'lenient_holdout_first_session': lenient[math.floor(0.7 * len(lenient))],
    'new_boundary_2019-03-29_is_earlier_than_both': DEV_END_EXCL < min(strict[math.floor(0.7 * len(strict))], lenient[math.floor(0.7 * len(lenient))]),
}

# ---------- cells ----------
rows = [r for r in csv.DictReader(open(W + 'wage/grid.csv')) if r['eligible_recommended'] == 'True']
for r in rows:
    r['t'] = int(r['vintage'][1:]); r['G'] = float(r['G_recommended'])
vint = sorted({r['t'] for r in rows})
DEV_V = [t for t in vint if t <= 2017]      # M2017 released 2018-03-30, valid to 2019-03-28
HO_V = [t for t in vint if t >= 2018]
inds = sorted({r['industry'] for r in rows})
def sector2(c):
    s = c[:2]
    return {'31': '31-33', '32': '31-33', '33': '31-33', '44': '44-45', '45': '44-45', '48': '48-49', '49': '48-49'}.get(s, s)
cells_by_v = {t: sum(1 for r in rows if r['t'] == t) for t in vint}
n_dev = sum(cells_by_v[t] for t in DEV_V); n_all = len(rows)
# universe upper bound: drop industries the event universe excludes by rule (finance/insurance 52, real estate 531, government 999)
def tradable(c):
    return not (c.startswith('52') or c.startswith('531') or c.startswith('999') or c.startswith('4911'))
res['cells'] = {
    'cells_with_G_recommended': n_all, 'distinct_industries': len(inds), 'by_vintage': cells_by_v,
    'dev_vintages': DEV_V, 'dev_cells': n_dev, 'dev_share': round(n_dev / n_all, 4),
    'holdout_vintages': HO_V, 'holdout_cells': n_all - n_dev,
    'dev_distinct_industries': len({r['industry'] for r in rows if r['t'] in DEV_V}),
    'dev_cells_outside_finance_realestate_government (upper bound on cells that can hold an eligible issuer)':
        sum(1 for r in rows if r['t'] in DEV_V and tradable(r['industry'])),
    'dev_sectors_2digit': len({sector2(r['industry']) for r in rows if r['t'] in DEV_V}),
    'dev_subsectors_3digit': len({r['industry'][:3] for r in rows if r['t'] in DEV_V}),
}

# ---------- panel-weight theory ----------
def gweights(shift=0):
    w = {}
    for k in range(2 * shift - 5, 2 * shift + 1): w[k] = w.get(k, 0) + 1 / 6
    for j in (1, 2, 3):
        for k in range(2 * (shift - j) - 5, 2 * (shift - j) + 1): w[k] = w.get(k, 0) - 1 / 18
    return w
w0 = gweights(0)
v0 = sum(v * v for v in w0.values())
rho_noise = {}
for k in range(0, 7):
    wk = gweights(k)
    rho_noise[k] = sum(w0.get(p, 0) * wk.get(p, 0) for p in set(w0) | set(wk)) / v0
# random-walk signal: G_t = e_t + (2/3)e_{t-1} + (1/3)e_{t-2}
c = [1, 2 / 3, 1 / 3]
rw_var = sum(x * x for x in c)
rho_rw = {k: (sum(c[i] * c[i + k] for i in range(3 - k)) / rw_var if k < 3 else 0.0) for k in range(0, 7)}
res['theory'] = {
    'VarG_over_VarD_noise_only': v0 / (6 * (1 / 6) ** 2),
    'noise_autocorr_of_G_by_lag': {k: round(v, 4) for k, v in rho_noise.items()},
    'VarG_over_innovation_var_random_walk_signal': rw_var,
    'randomwalk_signal_autocorr_of_G_by_lag': {k: round(v, 4) for k, v in rho_rw.items()},
}

# ---------- empirical dependence of G ----------
def zmatrix(vs, demean_by_vintage):
    ii = {c: i for i, c in enumerate(inds)}; tt = {t: j for j, t in enumerate(vs)}
    Z = np.full((len(inds), len(vs)), np.nan)
    for r in rows:
        if r['t'] in tt: Z[ii[r['industry']], tt[r['t']]] = r['G']
    if demean_by_vintage:
        Z = Z - np.nanmean(Z, axis=0, keepdims=True)
    else:
        Z = Z - np.nanmean(Z)
    Z = Z / np.sqrt(np.nanmean(Z ** 2))
    return Z
sec2 = np.array([sector2(c) for c in inds]); sec3 = np.array([c[:3] for c in inds])
def dep(Z, sec, maxlag):
    """mean cross-products of standardized G: same industry, same sector (other industry), other sector, by lag"""
    out = {}
    same_sec = (sec[:, None] == sec[None, :]); np.fill_diagonal(same_sec, False)
    other = ~(sec[:, None] == sec[None, :])
    T = Z.shape[1]
    for k in range(0, maxlag + 1):
        s_own = n_own = s_sec = n_sec = s_oth = n_oth = 0.0
        for t in range(T - k):
            a, b = Z[:, t], Z[:, t + k]
            ok_a, ok_b = ~np.isnan(a), ~np.isnan(b)
            a0, b0 = np.where(ok_a, a, 0.0), np.where(ok_b, b, 0.0)
            both = ok_a & ok_b
            if k > 0:
                s_own += (a0 * b0)[both].sum(); n_own += both.sum()
            P = np.outer(a0, b0); M = np.outer(ok_a, ok_b)
            s_sec += P[same_sec & M].sum(); n_sec += (same_sec & M).sum()
            s_oth += P[other & M].sum(); n_oth += (other & M).sum()
        out[k] = {'own': (s_own / n_own if n_own else 1.0), 'n_own': int(n_own),
                  'same_sector': s_sec / n_sec, 'n_same_sector': int(n_sec),
                  'other_sector': s_oth / n_oth, 'n_other_sector': int(n_oth)}
    return out
def build_R(vs, d, sec):
    cells = [(r['industry'], r['t']) for r in rows if r['t'] in vs]
    idx = {c: i for i, c in enumerate(inds)}
    ind = np.array([idx[c[0]] for c in cells]); tv = np.array([c[1] for c in cells])
    lag = np.abs(tv[:, None] - tv[None, :])
    same_i = ind[:, None] == ind[None, :]
    same_s = sec[ind][:, None] == sec[ind][None, :]
    maxlag = max(d)
    R = np.zeros((len(cells), len(cells)))
    for k in range(0, maxlag + 1):
        m = lag == k
        R[m & same_i] = d[k]['own'] if k > 0 else 1.0
        R[m & same_s & ~same_i] = d[k]['same_sector']
        R[m & ~same_s] = d[k]['other_sector']
    return R
def neff(R):
    # participation count (trace R)^2 / trace(R^2): number of equally weighted independent directions in the G panel.
    # The mean-based count N^2 / 1'R1 is not reported: G is a deviation from its own trailing mean, so its long-lag
    # autocorrelations are negative and 1'R1 is near zero or negative (the count is undefined, not large).
    n = R.shape[0]
    return {'N': n, 'sum_R': float(R.sum()), 'neff_participation (N^2 / sum R^2)': float(n * n / (R ** 2).sum())}
emp = {}
for label, vs in (('dev', DEV_V), ('all', vint)):
    Zr = zmatrix(vs, False); Zd = zmatrix(vs, True)
    L = len(vs) - 1
    d_raw2 = dep(Zr, sec2, L); d_dm2 = dep(Zd, sec2, L); d_raw3 = dep(Zr, sec3, L)
    emp[label] = {
        'own_autocorr_raw_by_lag': {k: round(v['own'], 4) for k, v in d_raw2.items() if k > 0},
        'own_autocorr_after_vintage_means_by_lag': {k: round(v['own'], 4) for k, v in d_dm2.items() if k > 0},
        'same_2digit_sector_other_industry_corr_by_lag': {k: round(v['same_sector'], 4) for k, v in d_raw2.items()},
        'same_3digit_subsector_other_industry_corr_by_lag': {k: round(v['same_sector'], 4) for k, v in d_raw3.items()},
        'other_sector_corr_by_lag': {k: round(v['other_sector'], 4) for k, v in d_raw2.items()},
        'pairs_own_lag1': d_raw2[1]['n_own'], 'pairs_same_sector_lag0': d_raw2[0]['n_same_sector'],
    }
    n = sum(cells_by_v[t] for t in vs); T = len(vs)
    # (a) common year effect only: Kish with vintage clusters, rho = other-sector same-vintage correlation
    rho_y = d_raw2[0]['other_sector']
    mbar = n / T
    # (b) serial dependence only (within industry), empirical autocorrelation
    acf = [d_raw2[k]['own'] for k in range(1, T)]
    Teff_emp = T / (1 + 2 * sum((1 - k / T) * acf[k - 1] for k in range(1, T)))
    Teff_noise = T / (1 + 2 * sum((1 - k / T) * rho_noise.get(k, 0) for k in range(1, T)))
    Teff_rw = T / (1 + 2 * sum((1 - k / T) * rho_rw.get(k, 0) for k in range(1, T)))
    # (c) full structure
    R2 = build_R(vs, d_raw2, sec2); R3 = build_R(vs, d_raw3, sec3)
    # serial only matrix
    d_ser = {k: {'own': d_raw2[k]['own'], 'same_sector': 0.0, 'other_sector': 0.0} for k in d_raw2}
    Rser = build_R(vs, d_ser, sec2)
    d_noise = {k: {'own': rho_noise.get(k, 0.0), 'same_sector': 0.0, 'other_sector': 0.0} for k in d_raw2}
    Rnoise = build_R(vs, d_noise, sec2)
    emp[label]['effective_N'] = {
        'nominal_cells': n, 'vintages_T': T, 'industries': int((~np.isnan(Zr)).any(axis=1).sum()),
        'a_year_effect_only: Kish n/(1+(m-1)rho), rho=other-sector same-vintage corr': {'rho': round(rho_y, 4), 'm_per_vintage': round(mbar, 1), 'neff': round(n / (1 + (mbar - 1) * max(rho_y, 0)), 1)},
        'b_serial_only_per_industry_T_eff': {'empirical_acf': round(Teff_emp, 2), 'panel_noise_acf_theory': round(Teff_noise, 2), 'random_walk_signal_theory': round(Teff_rw, 2)},
        'b_serial_only_cells (empirical acf)': neff(Rser), 'b_serial_only_cells (panel-noise acf theory)': neff(Rnoise),
        'abc_full_2digit_sector': neff(R2), 'abc_full_3digit_subsector': neff(R3),
        'cluster_counts (hard caps for cluster-robust inference)': {'vintages': T, 'sectors_2digit': len({sector2(r['industry']) for r in rows if r['t'] in vs}),
                                                                   'subsectors_3digit': len({r['industry'][:3] for r in rows if r['t'] in vs}),
                                                                   'industries': int((~np.isnan(Zr)).any(axis=1).sum())},
    }
res['empirical'] = emp

# ---------- "1,000 independent bets" route ----------
K, H = 16, 20
def cap(n): return K * (n // H)
bets = {'dev_nominal_capacity_K16': cap(len(dev_sessions)), 'all_recommended_nominal_capacity_K16': cap(n_rec),
        'dev_blocks': len(dev_sessions) // H, 'all_blocks': n_rec // H,
        'synthetic_bunching_utilisation_from_events_demo (308/592)': round(308 / 592, 3)}
for rho in (0.0, 0.027, 0.05, 0.1, 0.2, 0.3):
    breadth = K / (1 + (K - 1) * rho)
    bets['rho=%.3f' % rho] = {'effective_breadth_per_block': round(breadth, 2),
                              'dev_effective_bets': round(breadth * (len(dev_sessions) // H), 0),
                              'all_effective_bets': round(breadth * (n_rec // H), 0)}
bets['max_rho_for_1000_effective_in_dev'] = round((cap(len(dev_sessions)) / 1000 - 1) / (K - 1), 4)
bets['max_rho_for_1000_effective_in_all'] = round((cap(n_rec) / 1000 - 1) / (K - 1), 4)
res['bets_route'] = bets

# ---------- non-overlapping G observations (pure counting, no estimates) ----------
# G(t) uses D vintages t-3..t, i.e. survey panels over six years. Two G values of one industry share no D input if
# they are >= 4 vintages apart, and share no survey panel if they are >= 6 vintages apart.
def max_spaced(ts, gap):
    n = 0; last = None
    for t in sorted(ts):
        if last is None or t - last >= gap: n += 1; last = t
    return n
by_ind = {}
for r in rows: by_ind.setdefault(r['industry'], []).append(r['t'])
non = {}
for label, vs in (('dev', set(DEV_V)), ('all', set(vint))):
    non[label] = {'cells_sharing_no_D_input (>=4 vintages apart)': sum(max_spaced([t for t in ts if t in vs], 4) for ts in by_ind.values()),
                  'cells_sharing_no_survey_panel (>=6 vintages apart)': sum(max_spaced([t for t in ts if t in vs], 6) for ts in by_ind.values()),
                  'release_dates_sharing_no_D_input': max_spaced(vs, 4), 'release_dates_sharing_no_survey_panel': max_spaced(vs, 6)}
res['non_overlapping_G'] = non
res['bets_route']['utilisation_needed_for_1000_nominal_in_dev'] = round(1000 / cap(len(dev_sessions)), 3)
res['bets_route']['dev_nominal_at_synthetic_utilisation_0.52'] = round(cap(len(dev_sessions)) * 308 / 592)
json.dump(res, open(OUT + 'independence.json', 'w'), indent=1)
print(json.dumps({k: res[k] for k in ('split','non_overlapping_G','bets_route')}, indent=1)); print(json.dumps({k: v['effective_N'] for k, v in res['empirical'].items()}, indent=1))
