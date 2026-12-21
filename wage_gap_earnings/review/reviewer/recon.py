import sys, math, json
import numpy as np, pandas as pd
from scipy import stats
root = sys.argv[1]
def g6(x): return f"{x:.6g}"
p = pd.read_csv(f"{root}/out/model/predictions.csv", dtype={'adsh':str,'cik':str})
lab = pd.read_csv(f"{root}/out/acct/labels.csv", dtype={'adsh':str,'cik':str}, low_memory=False)
log = pd.read_csv(f"{root}/out/model/forecast_log.csv")
inp = pd.read_csv(f"{root}/out/acct/inputs.csv", dtype={'adsh':str,'cik':str}, low_memory=False,
                  usecols=['adsh','cik','filed','T','S','R_qm4','R_qm3','O_qm3','input_status'])
out = {}
# ---------- timing integrity ----------
for c in ['T','latest_train_label_date','refit_date']: p[c] = pd.to_datetime(p[c])
chk = {}
chk['n_pred_rows'] = len(p)
chk['dup_adsh_model'] = int(p.duplicated(['adsh','model']).sum())
chk['models_per_adsh_not4'] = int((p.groupby('adsh').model.nunique() != 4).sum())
chk['latest_train_label_ge_refit'] = int((p.latest_train_label_date >= p.refit_date).sum())
per = pd.PeriodIndex(p.quarter, freq='Q')
chk['T_before_quarter_start'] = int((p['T'] < per.start_time).sum())
chk['T_after_quarter_end'] = int((p['T'] > per.end_time).sum())
chk['refit_ne_quarter_start'] = int((p.refit_date != per.start_time).sum())
chk['T_ge_2019-03-29'] = int((p['T'] >= '2019-03-29').sum())
chk['T_gt_E-180'] = int((p['T'] > '2018-07-04').sum())
chk['T_min'] = str(p['T'].min().date()); chk['T_max'] = str(p['T'].max().date())
chk['model_id_mismatch'] = int((p.model_id != p.model + '_' + p.refit_date.dt.strftime('%Y-%m-%d')).sum())
chk['vintage_M2018plus'] = int((p.vintage.str[1:].astype(int) >= 2018).sum())
m = p.merge(lab[['adsh','cik','T','next_filed','Y','label_status','O_next','O_qm3','R_qm3','window_censored']],
            on='adsh', how='left', suffixes=('','_lab'), validate='m:1')
chk['pred_without_label_row'] = int(m.label_status.isna().sum())
chk['cik_mismatch'] = int((m.cik != m.cik_lab).sum())
m['T_lab'] = pd.to_datetime(m.T_lab); m['next_filed'] = pd.to_datetime(m.next_filed)
chk['T_mismatch_vs_labels'] = int((m['T'] != m.T_lab).sum())
sc = m[m.label_status == 'scored'].copy()
chk['scored_next_filed_le_T'] = int((sc.next_filed <= sc['T']).sum())
chk['scored_next_filed_gt_T+180'] = int((sc.next_filed > sc['T'] + pd.Timedelta(days=180)).sum())
chk['scored_next_filed_gt_E'] = int((sc.next_filed > '2018-12-31').sum())
chk['scored_next_filed_max'] = str(sc.next_filed.max().date())
chk['scored_Y_null'] = int(sc.Y.isna().sum())
Yre = (sc.O_next - sc.O_qm3) / sc.R_qm3
chk['Y_recompute_max_abs_diff'] = float((Yre - sc.Y).abs().max())
chk['nonscored_any_label_next_filed_le_T'] = int(((m.label_status!='scored') & (m.next_filed <= m['T'])).sum())
# training cutoff vs labels: any scored label filed before refit date but after latest_train_label_date is fine;
# latest_train_label_date should equal max next_filed < refit among earlier scored rows (approx check per refit)
mi = p[p.model=='P'].merge(inp, on='adsh', how='left', suffixes=('','_in'))
chk['inputs_T_mismatch'] = int((pd.to_datetime(mi.T_in) != mi['T']).sum())
chk['T_ne_filed_plus1'] = int((pd.to_datetime(mi.filed) + pd.Timedelta(days=1) != mi['T']).sum())
chk['P_yhat_ne_S_inputs'] = int((~np.isclose(mi.yhat, mi.S_in, rtol=1e-12, atol=0)).sum())
chk['R_qm4_lt_10m'] = int((mi.R_qm4 < 1e7).sum()); chk['R_qm3_lt_10m'] = int((mi.R_qm3 < 1e7).sum())
chk['input_status_values'] = mi.input_status.value_counts().to_dict()
# log consistency
pl = p[p.model=='C'].groupby('quarter').agg(n=('adsh','size'), ntr=('n_train','first'), ntru=('n_train','nunique'))
lg = log.set_index('quarter')
chk['log_n_pred_mismatch'] = int((pl.n != lg.n_pred.reindex(pl.index)).sum())
chk['log_n_train_mismatch'] = int((pl.ntr != lg.n_train.reindex(pl.index)).sum())
# own recomputation of 'identified'
def ident(s): return sum(int(x.split(':')[1]) >= 500 for x in s.split(';')) >= 2
chk['identified_flag_mismatch'] = int((log.train_vintages.map(ident) != log.identified).sum())
out['checks'] = chk
# ---------- primary quarters ----------
qend = pd.PeriodIndex(log.quarter, freq='Q').end_time.normalize()
prim = log[(qend <= pd.Timestamp('2018-07-04')) & log.train_vintages.map(ident).values].quarter.tolist()
out['primary_quarters'] = prim
# ---------- paired rows ----------
w = sc.pivot(index='adsh', columns='model', values='yhat')
meta = sc[sc.model=='C'].set_index('adsh')[['cik','quarter','Y','vintage','industry','G','S','R_qm3','T']]
w = w.join(meta)
assert w[['P','B','C','C0']].notna().all().all()
for k in ['P','B','C','C0']: w['ae_'+k] = (w.Y - w[k]).abs() * 1e4
w['d'] = w.ae_B - w.ae_C
w['d0'] = w.ae_C0 - w.ae_C     # C vs C0: positive favours C
w['dB0'] = w.ae_B - w.ae_C0
W = w[w.quarter.isin(prim)].copy()
W.to_csv(f"{root}/review/reviewer/paired_rows.csv")
allC = m[(m.model=='C') & m.quarter.isin(prim)]
out['n_pred_primary'] = len(allC); out['n_scored_primary'] = len(W)
out['label_status_primary'] = allC.label_status.value_counts().to_dict()
out['nonscored_share'] = 1 - len(W)/len(allC)
def prim_est(df, col): return df.groupby('quarter')[col].mean().reindex(prim).mean()
qm = W.groupby('quarter')[['d','d0','dB0','ae_P','ae_B','ae_C','ae_C0']].mean().reindex(prim)
qm['n'] = W.groupby('quarter').size().reindex(prim)
qm['med_d'] = W.groupby('quarter').d.median().reindex(prim)
qm['modal_vintage'] = W.groupby('quarter').vintage.agg(lambda s: s.value_counts().idxmax()).reindex(prim)
est = qm.d.mean()
out['primary'] = est
for k in ['P','B','C','C0']: out['MAE_'+k] = qm['ae_'+k].mean()
out['rel_reduction_pct'] = 100*(out['MAE_B']-out['MAE_C'])/out['MAE_B']
out['C_vs_C0 (MAE_C0-MAE_C)'] = qm.d0.mean()
out['B_vs_C0 (MAE_B-MAE_C0)'] = qm.dB0.mean()
out['pooled_row_mean_d'] = W.d.mean()
out['quarters_positive'] = int((qm.d > 0).sum()); out['nq'] = len(qm)
# ---------- block bootstrap ----------
def boot(vals, draws=10000, seed=20261221, L=4):
    nq = len(vals); rng = np.random.default_rng(seed)
    starts = rng.integers(0, nq-L+1, size=(draws, math.ceil(nq/L)))
    idx = (starts[:,:,None] + np.arange(L)[None,None,:]).reshape(draws, -1)[:, :nq]
    bs = vals[idx].mean(axis=1)
    return np.percentile(bs, [2.5, 97.5]), bs
ci, bs = boot(qm.d.values)
out['boot_ci'] = ci.tolist(); out['boot_share_le0'] = float((bs <= 0).mean()); out['boot_sd'] = float(bs.std(ddof=1))
out['boot_full_blocks'] = len(qm)//4; out['boot_n_starts'] = len(qm)-4+1
pidx = pd.PeriodIndex(prim, freq='Q'); out['quarter_gaps'] = int((np.diff(pidx.astype('int64')) != 1).sum())
# ---------- vintage-year t interval ----------
groups = []   # consecutive runs of the modal vintage
for q, v in qm.modal_vintage.items():
    if groups and groups[-1][0] == v: groups[-1][1].append(q)
    else: groups.append([v, [q]])
merged = []
for v, qs in groups:
    if len(qs) < 3 and merged: merged[-1][1].extend(qs); merged[-1][0] += '+' + v
    else: merged.append([v, list(qs)])
gm = np.array([qm.d.loc[qs].mean() for _, qs in merged]); k = len(gm)
se = gm.std(ddof=1)/math.sqrt(k); tc = stats.t.ppf(0.975, k-1)
out['vint_groups'] = [(v, qs[0], qs[-1], len(qs), float(x)) for (v, qs), x in zip(merged, gm)]
out['vint_mean_of_group_means'] = float(gm.mean()); out['vint_se'] = se; out['vint_df'] = k-1
out['vint_t_ci_centred_group_mean'] = [gm.mean()-tc*se, gm.mean()+tc*se]
out['vint_t_ci_centred_primary'] = [est-tc*se, est+tc*se]
out['first_group_lt3_unmerged'] = bool(len(merged[0][1]) < 3)
pos = np.array([max(len(qs)*x, 0) for (_, qs), x in zip(merged, gm)])
out['max_group_share_of_positive'] = float(pos.max()/pos.sum()) if pos.sum() > 0 else float('nan')
# naive iid-quarter t (reference only)
sq = qm.d.std(ddof=1)/math.sqrt(len(qm)); out['naive_quarter_t'] = float(est/sq)
out['quarter_d_lag1_autocorr'] = float(np.corrcoef(qm.d.values[:-1], qm.d.values[1:])[0,1])
pd.set_option('display.width', 250); pd.set_option('display.float_format', lambda x: f"{x:.6g}")
print(json.dumps(out, indent=1, default=str)); print(qm.to_string())
qm.to_csv(f"{root}/review/reviewer/quarter_means.csv")
json.dump(out, open(f"{root}/review/reviewer/recon.json", 'w'), indent=1, default=str)
