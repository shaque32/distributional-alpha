import sys, math, numpy as np, pandas as pd
from scipy import stats
root = sys.argv[1]
W = pd.read_csv(f"{root}/review/reviewer/paired_rows.csv", dtype={'adsh':str,'cik':str})
prim = sorted(W.quarter.unique())
f = lambda x: f"{x:.6g}"
def pe(df, col='d'): return df.groupby('quarter')[col].mean().reindex(prim).mean()
print("primary", f(pe(W)))
# medians
print("median |err| (mean over quarters of within-quarter medians): ", {k: f(W.groupby('quarter')['ae_'+k].median().mean()) for k in ['P','B','C','C0']})
print("pooled median |err|:", {k: f(W['ae_'+k].median()) for k in ['P','B','C','C0']})
print("mean over quarters of within-quarter median d", f(W.groupby('quarter').d.median().mean()), "pooled median d", f(W.d.median()),
      "share rows d>0", f((W.d>0).mean()), "quarters with median d>0", int((W.groupby('quarter').d.median()>0).sum()))
print("Y quantiles (raw):", W.Y.quantile([.01,.05,.25,.5,.75,.95,.99]).round(4).to_dict(), "max|Y|", f(W.Y.abs().max()))
# outliers
a = W.d.abs(); thr = a.quantile(.99); top = W[a >= thr]
print("top1% |d| rows:", len(top), "thr", f(thr), "sum d top", f(top.d.sum()), "sum d all", f(W.d.sum()),
      "share of pooled sum", f(top.d.sum()/W.d.sum()))
print("primary after dropping top 1% |d|:", f(pe(W[a < thr])))
for k in [1,5,10,25,50,100]:
    idx = a.nlargest(k).index; print(f" drop top {k} |d| rows -> primary", f(pe(W.drop(idx))))
# winsorized d at 1/99 pooled
lo, hi = W.d.quantile([.01,.99]); print("primary with d winsorized 1/99:", f(pe(W.assign(d=W.d.clip(lo,hi)))))
print("largest |d| rows:"); print(W.loc[a.nlargest(12).index, ['cik','quarter','industry','vintage','Y','B','C','C0','S','G','d']].to_string())
# quarters driving
qm = W.groupby('quarter').d.mean()
print("sum of quarter means", f(qm.sum()), "; 2016Q1+2016Q2 =", f(qm['2016Q1']+qm['2016Q2']))
for drop in [['2016Q1'],['2016Q1','2016Q2'],['2016Q1','2016Q2','2016Q3'],['2015Q4','2016Q1','2016Q2','2016Q3']]:
    print(" primary without", drop, f(qm.drop(drop).mean()))
print("leave-one-quarter-out range:", f(min((qm.sum()-qm)/(len(qm)-1))), f(max((qm.sum()-qm)/(len(qm)-1))))
# sign test on quarters
print("sign test p (7 of 19 positive):", f(stats.binomtest(7, 19).pvalue), " wilcoxon p:", f(stats.wilcoxon(qm.values).pvalue))
# leave-one-vintage-out (rows), top industry, issuer-clustered
for v in sorted(W.vintage.unique()):
    s = W[W.vintage != v]; print(" LOVO drop", v, "n", len(s), "primary(avail quarters)", f(s.groupby('quarter').d.mean().mean()))
ti = W.industry.value_counts(); print("top industry", ti.index[0], ti.iloc[0], "primary without:", f(pe(W[W.industry != ti.index[0]])))
ic = W.groupby('cik').d.mean(); se = ic.std(ddof=1)/math.sqrt(len(ic))
print("issuer-clustered mean (mean of issuer means):", f(ic.mean()), "n issuers", len(ic), "se", f(se), "share issuers mean d>0", f((ic>0).mean()))
# industries in the worst quarters
for q in ['2016Q1','2016Q2']:
    s = W[W.quarter==q]; g = s.groupby('industry').d.agg(['sum','size']).sort_values('sum')
    print(q, "n", len(s), "sum d", f(s.d.sum()), "worst industries (sum d, n):", [(i, f(r['sum']), int(r['size'])) for i, r in g.head(4).iterrows()],
          "share rows d<0", f((s.d<0).mean()), "top-5-|d| rows sum", f(s.loc[s.d.abs().nlargest(5).index].d.sum()))
ind = W.groupby('industry').d.agg(['sum','size']).sort_values('sum')
print("industries by pooled sum d: worst", [(i, f(r['sum']), int(r['size'])) for i, r in ind.head(5).iterrows()], "best", [(i, f(r['sum']), int(r['size'])) for i, r in ind.tail(3).iterrows()])
print("n industries", len(ind), "share industries with sum d<0", f((ind['sum']<0).mean()))
# missing labels by G tercile and 2016q3 gap (all primary C predictions)
p = pd.read_csv(f"{root}/out/model/predictions.csv", dtype={'adsh':str}); p = p[(p.model=='C') & p.quarter.isin(prim)]
lab = pd.read_csv(f"{root}/out/acct/labels.csv", dtype={'adsh':str}, low_memory=False, usecols=['adsh','label_status','gap_days_in_window','next_filed'])
m = p.merge(lab, on='adsh'); m['ns'] = m.label_status != 'scored'
m['Gt'] = pd.qcut(m.G, 3, labels=['low','mid','high'])
t = m.groupby('Gt', observed=True).ns.mean()*100; print("non-scored % by pooled G tercile:", t.round(4).to_dict(), "gap pp", f(t.max()-t.min()))
m['Gtq'] = m.groupby('quarter').G.transform(lambda s: pd.qcut(s.rank(method='first'), 3, labels=['low','mid','high']))
t = m.groupby('Gtq', observed=True).ns.mean()*100; print("non-scored % by within-quarter G tercile:", t.round(4).to_dict(), "gap pp", f(t.max()-t.min()))
print("non-scored % by quarter:", (m.groupby('quarter').ns.mean()*100).round(2).to_dict())
print("gap_days_in_window>0:", m.groupby(m.gap_days_in_window>0).agg(n=('ns','size'), nonscored=('ns','mean')).to_dict())
print(pd.crosstab(m.gap_days_in_window>0, m.label_status))
print("n_pred by quarter:", m.groupby('quarter').size().to_dict())
# bound: worst case for non-scored rows needed to flip sign? needed mean d on non-scored rows per quarter
ns = m.groupby('quarter').ns.sum(); n = W.groupby('quarter').size()
# if every non-scored row had d = x, primary = mean_q[(n*qm + ns*x)/(n+ns)]
A = ((n*qm)/(n+ns)).mean(); Bc = (ns/(n+ns)).mean(); print("non-scored rows would need mean d of", f(-A/Bc), "bps each to bring the primary to 0; scored |d| 99th pct", f(thr), "; scored mean |d|", f(a.mean()))
# normal / t reference for 'useful gain'
sq = qm.std(ddof=1)/math.sqrt(len(qm)); tc = stats.t.ppf(.975, len(qm)-1)
print("iid-quarter t interval (reference):", f(qm.mean()-tc*sq), f(qm.mean()+tc*sq))
