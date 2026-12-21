# Statistical referee, script 3: power of the paired C-minus-B test, the directive's 0.51% / $16 arithmetic,
# cost hurdles, and threshold accounting.  No outcomes are used: return SDs, correlations and forecast R2 are
# ASSUMPTIONS (ranges), not evidence.
# Run: /home/user/wgt/events/.venv/bin/python -I /home/user/wgt/ref/scripts/power.py
import csv, json, math
import numpy as np
from scipy import stats
W = '/home/user/wgt/'; OUT = W + 'ref/out/'
res = {}
SLOTS, BUDGET, HOLD, ACCOUNT = 16, 250.0, 20, 3500.0
SLOT = BUDGET / SLOTS                     # 15.625
DEV_SESS = 1762 - HOLD                    # dev sessions before 2019-03-29, minus positions crossing the boundary
Y = DEV_SESS / 252
Z80 = stats.norm.ppf(0.80)

# ---- 1. the prior illustration: "0.51% detectable edge worth $16 per year" ----
edge = 2.00 * 0.08 / math.sqrt(1000)
pos_per_year = SLOTS * 252 / HOLD
res['prior_illustration'] = {
    'inferred_assumptions': 'one-sample t=2.00 (50% power), 1,000 independent bets, 8% SD per 20-session position, $250 deployed in 16 equal slots all year, no costs',
    'edge_per_position = 2*0.08/sqrt(1000)': edge,
    'positions_per_year = 16*252/20': pos_per_year,
    'dollars_per_year = edge*15.625*201.6 (= edge*250*12.6)': edge * SLOT * pos_per_year,
    'years_to_complete_1000_positions_at_full_use': 1000 / pos_per_year,
    'same_with_80pct_power: edge': (2.00 + Z80) * 0.08 / math.sqrt(1000),
    'same_with_80pct_power: dollars_per_year': (2.00 + Z80) * 0.08 / math.sqrt(1000) * SLOT * pos_per_year,
    'as_share_of_3500_account': edge * SLOT * pos_per_year / ACCOUNT,
}

# ---- 2. assumption-free statement: t = IR * sqrt(years) ----
ir = {}
for thr in (2.00, 2.33, 2.58):
    ir['t>=%.2f' % thr] = {'annualised_ratio_needed_to_cross': thr / math.sqrt(Y), 'for_80pct_power': (thr + Z80) / math.sqrt(Y)}
res['information_ratio_needed'] = {'dev_sessions_used': DEV_SESS, 'dev_years': Y, **ir,
                                   'with_2yr_training_burn_in (years=%.2f)' % (Y - 2): {'cross_2.00': 2 / math.sqrt(Y - 2), 'power80_2.00': (2 + Z80) / math.sqrt(Y - 2)}}

# ---- 3. paired C-minus-B: closed form ----
# d_t = sum over positions held by exactly one of C, B of sign_i * 15.625 * r_it.   n_c changed decisions per year,
# Poisson arrivals, 20-session holds, per-position 20-session return SD sigma, pairwise correlation rho between the
# signed daily P&L of concurrently open changed positions.  mean concurrency mu = n_c*20/252.
#   Var(sum d) = 15.625^2 sigma^2 m (1 + rho*mu),  m = n_c * Y.
#   delta (mean signed net return per changed decision) to cross t:  t * sigma * sqrt((1+rho*mu)/m)
def need(nc, sigma, rho, thr, years=Y, power=None):
    mu = nc * HOLD / 252; m = nc * years
    z = thr + (stats.norm.ppf(power) if power else 0.0)
    delta = z * sigma * math.sqrt((1 + rho * mu) / m)
    return delta, delta * nc * SLOT
rows = []
for nc in (5, 10, 25, 50, 100, 200, 400):
    for sigma in (0.08, 0.12, 0.16, 0.20):
        for rho in (0.0, 0.1, 0.3):
            d2, usd2 = need(nc, sigma, rho, 2.00); d80, usd80 = need(nc, sigma, rho, 2.00, power=0.80)
            d233, usd233 = need(nc, sigma, rho, 2.33); d233p, usd233p = need(nc, sigma, rho, 2.33, power=0.80)
            rows.append({'changed_decisions_per_year': nc, 'sd_20session_return_ASSUMED': sigma, 'corr_ASSUMED': rho,
                         'changed_decisions_in_dev': round(nc * Y, 1), 'mean_concurrent_changed_positions': round(nc * HOLD / 252, 2),
                         'edge_per_changed_decision_to_cross_t2.00': round(d2, 5), 'usd_per_year_to_cross_t2.00': round(usd2, 2),
                         'edge_per_changed_decision_80pct_power_t2.00': round(d80, 5), 'usd_per_year_80pct_power_t2.00': round(usd80, 2),
                         'edge_per_changed_decision_to_cross_t2.33': round(d233, 5), 'usd_per_year_to_cross_t2.33': round(usd233, 2),
                         'edge_per_changed_decision_80pct_power_t2.33': round(d233p, 5), 'usd_per_year_80pct_power_t2.33': round(usd233p, 2)})
with open(OUT + 'paired_power_grid.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
pick = [r for r in rows if r['corr_ASSUMED'] == 0.0 and r['sd_20session_return_ASSUMED'] in (0.08, 0.12, 0.20) and r['changed_decisions_per_year'] in (10, 50, 200)]
res['paired_examples_rho0'] = pick
usd = [r['usd_per_year_to_cross_t2.00'] for r in rows]; usd8 = [r['usd_per_year_80pct_power_t2.00'] for r in rows]
res['paired_range_over_grid'] = {'usd_per_year_to_cross_t2.00_min_max': [min(usd), max(usd)], 'usd_per_year_80pct_power_min_max': [min(usd8), max(usd8)],
                                 'ratio_power80_to_crossing': (2.00 + Z80) / 2.00}

# ---- 4. Monte Carlo check of the closed form (daily paired differences, idle days included) ----
def mc(nc, sigma, rho, delta, T=DEV_SESS, reps=4000, seed=7):
    rng = np.random.default_rng(seed); hits = 0; ts = []
    lam = nc / 252; sd_d = sigma / math.sqrt(HOLD)
    for _ in range(reps):
        starts = rng.poisson(lam, T)
        k = np.convolve(starts, np.ones(HOLD, dtype=int))[:T]          # concurrent changed positions per day
        f = rng.standard_normal(T)
        # sum of k idiosyncratic normals is N(0,k)
        d = SLOT * (k * delta / HOLD + sd_d * (math.sqrt(rho) * k * f + math.sqrt(1 - rho) * np.sqrt(k) * rng.standard_normal(T)))
        t = d.mean() / (d.std(ddof=1) / math.sqrt(T)); ts.append(t); hits += t >= 2.00
    return hits / reps, float(np.mean(ts))
mcres = []
for nc, sigma, rho in ((50, 0.12, 0.0), (50, 0.12, 0.3), (200, 0.20, 0.1), (10, 0.08, 0.0)):
    d2, _ = need(nc, sigma, rho, 2.00); d80, _ = need(nc, sigma, rho, 2.00, power=0.80)
    p0, t0 = mc(nc, sigma, rho, 0.0); p2, t2 = mc(nc, sigma, rho, d2); p8, t8 = mc(nc, sigma, rho, d80)
    mcres.append({'n_c': nc, 'sigma': sigma, 'rho': rho, 'P(t>=2)|no_edge': p0, 'P(t>=2)|crossing_edge': p2, 'mean_t|crossing_edge': round(t2, 3),
                  'P(t>=2)|80pct_edge': p8, 'mean_t|80pct_edge': round(t8, 3)})
res['monte_carlo_check'] = mcres

# ---- 5. claim "C earns money above cash": dollars needed on the $250 book ----
c1 = []
for sigma in (0.08, 0.12, 0.20):
    for rho in (0.1, 0.2, 0.3):
        sd_block = BUDGET * sigma * math.sqrt((1 + (SLOTS - 1) * rho) / SLOTS)       # fully invested, 16 names
        sd_year = sd_block * math.sqrt(252 / HOLD)
        c1.append({'sd_20session_ASSUMED': sigma, 'corr_ASSUMED': rho, 'usd_sd_per_year': round(sd_year, 2),
                   'usd_per_year_to_cross_t2.00': round(2 * sd_year / math.sqrt(Y), 2), 'usd_per_year_80pct_power': round((2 + Z80) * sd_year / math.sqrt(Y), 2),
                   'as_pct_of_250_per_year_to_cross': round(100 * 2 * sd_year / math.sqrt(Y) / BUDGET, 1)})
res['claim1_C_above_cash_fully_invested'] = c1

# ---- 6. cost hurdle: how often can a ridge forecast exceed the stressed round-trip cost on a $15.625 ticket? ----
hur = []
for label, fee in (('Pro Fixed min $1.00/order', 1.00), ('Pro Tiered min $0.35/order', 0.35), ('zero commission', 0.0)):
    for spread_rt in (0.002, 0.01):
        cost = 1.5 * (2 * fee / SLOT + spread_rt)
        for r2 in (0.0025, 0.01, 0.04):
            for sigma in (0.08, 0.12, 0.20):
                sd_f = math.sqrt(r2) * sigma
                p = stats.norm.sf(cost / sd_f)
                hur.append({'fee_schedule (2026 snapshot, not historical)': label, 'round_trip_spread_ASSUMED': spread_rt, 'stressed_round_trip_cost': round(cost, 4),
                            'forecast_R2_ASSUMED': r2, 'sd_20session_ASSUMED': sigma, 'sd_of_forecast': round(sd_f, 4),
                            'P(forecast_exceeds_cost)': p, 'expected_triggers_per_year_at_15640_events_upper_bound': p * 15640})
with open(OUT + 'cost_hurdle_grid.csv', 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(hur[0])); wr.writeheader(); wr.writerows(hur)
res['cost_hurdle_examples'] = [h for h in hur if h['round_trip_spread_ASSUMED'] == 0.002 and h['forecast_R2_ASSUMED'] == 0.01 and h['sd_20session_ASSUMED'] == 0.12]
res['fee_as_pct_of_slot'] = {'$1.00': 1.0 / SLOT, '$0.35': 0.35 / SLOT, 'round_trip_x1.5 at $1.00': 1.5 * 2 / SLOT, 'round_trip_x1.5 at $0.35': 1.5 * 0.7 / SLOT}
res['fractional_shares'] = {'IBKR_fractional_launch (rights auditor, secondary source)': '2019-11-25', 'dev_end': '2019-03-28',
                            'dev_sessions_with_fractional_trading': 0}

# ---- 7. thresholds and trial accounting ----
thr = {}
for t, kmax in ((2.00, 1), (2.33, 5), (2.58, 10)):
    p = stats.norm.sf(t)
    thr['t>=%.2f' % t] = {'one_sided_normal_p': p, 'max_versions_in_bracket': kmax, 'bonferroni_familywise_at_max': min(1, p * kmax)}
thr['t_needed_for_one_sided_p_of_t2.00_normal, by_degrees_of_freedom'] = {
    'df=6 (7 dev vintages as clusters)': float(stats.t.isf(stats.norm.sf(2.0), 6)), 'df=19 (20 sectors)': float(stats.t.isf(stats.norm.sf(2.0), 19)),
    'df=87 (88 dev 20-session blocks)': float(stats.t.isf(stats.norm.sf(2.0), 87))}
thr['one_sided_p_of_t=2.00_under_t_dist'] = {'df=6': float(stats.t.sf(2.0, 6)), 'df=19': float(stats.t.sf(2.0, 19)), 'df=87': float(stats.t.sf(2.0, 87))}
res['thresholds'] = thr
# joint requirement: both claims must pass; and later holdout same sign with t>=1
ho_years = 758 / 252
res['holdout_later_stage'] = {'holdout_years': ho_years,
    'P(holdout t>=1 | true ratio equals the dev crossing ratio)': float(stats.norm.sf(1 - (2 / math.sqrt(Y)) * math.sqrt(ho_years))),
    'P(holdout t>=1 | no effect)': float(stats.norm.sf(1.0))}
json.dump(res, open(OUT + 'power.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
