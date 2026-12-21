# Arithmetic checks, Target/Ensign rows, panel overlap, variance decomposition. python3 -I scripts/analysis.py
import sys, math, json, pickle, numpy as np, pandas as pd, itertools
W='/home/user/wgt/wage/'
g=pd.read_csv(W+'grid.csv',dtype={'industry':str},keep_default_na=False)
for c in ['P10','P50','D','tot_emp','mean_prse','emp_prse']: g[c]=pd.to_numeric(g[c],errors='coerce')
g['G_rec']=pd.to_numeric(g.G_recommended,errors='coerce'); g['G_perm']=pd.to_numeric(g.G_permissive,errors='coerce')
out={}
def row(code,v): 
    r=g[(g.industry==code)&(g.vintage==v)]; return None if r.empty else r.iloc[0]
lines=[]
# 1 restaurants
for v in ['M2016','M2017','M2018','M2019']:
    r=row('722500',v); lines.append(('restaurants_722500',v,r.release_date,r.P10,r.P50,round(math.log(r.P50/r.P10),6),r.source_zip+'/'+r.source_file+'!'+str(r.source_row)))
G2019=math.log(11.42/8.47)-np.mean([math.log(9.80/8.22),math.log(10.25/8.27),math.log(10.86/8.37)])
G2018=math.log(10.86/8.37)-np.mean([math.log(9.35/8.12),math.log(9.80/8.22),math.log(10.25/8.27)])
out['restaurants']={'D2018':math.log(10.86/8.37),'D2019':math.log(11.42/8.47),'G_M2019_manual':G2019,'G_M2018_manual':G2018,
  'G_M2019_grid':float(row('722500','M2019').G_rec),'G_M2018_grid':float(row('722500','M2018').G_rec),
  'first_usable_M2018':'2019-03-29 10:00 ET (Fri, NYSE open)','first_usable_M2019':'2020-03-31 10:00 ET (Tue, NYSE open)'}
# 2 Target availability
av=[]
n3=pd.read_csv(W+'work/csv/allocc_tagged.csv',dtype=str,keep_default_na=False)
for v in ['M2012','M2013','M2014','M2015','M2016','M2017','M2018','M2019','M2020','M2021','M2022']:
    sub=n3[(n3.vintage==v)]
    d={'vintage':v}
    for c in ['452100','452200','452300','452900','452000','455000']:
        k=sub[(sub.naics==c)&(sub.kind=='nat4d')]; k3=sub[(sub.naics==c)&(sub.kind=='nat3d')]
        d[c]='nat4d_row' if len(k) else ('nat3d_only' if len(k3) else 'absent')
    av.append(d)
out['target_availability']=av
tg=[]
for v in ['M2017','M2018','M2019','M2020']:
    r=row('452000',v); tg.append((v,r.release_date,r.P10,r.P50,round(r.D,6),r.source_zip+'/'+r.source_file+'!'+str(r.source_row)))
Dm=[t[4] for t in tg]; out['target_452']={'rows':tg,'G_M2020_452000':Dm[3]-np.mean(Dm[:3]),'level':'3-digit NAICS 452 published inside the 4-digit file (i_group says 4-digit; code 452000)'}
# 3 Ensign
en=[]
for v in ['M2015','M2016','M2017','M2018','M2019','M2020']:
    r=row('623100',v); en.append((v,r.release_date,r.P10,r.P50,round(r.D,6),r.source_zip+'/'+r.source_file+'!'+str(r.source_row)))
out['ensign_rows']=en
Dd={e[0]:e[4] for e in en}
out['ensign']={'G_M2019 (June 2020 decision; vintage released 2020-03-31)':Dd['M2019']-np.mean([Dd['M2016'],Dd['M2017'],Dd['M2018']]),
               'G_M2020 (June 2021 decision; vintage released 2021-03-31)':Dd['M2020']-np.mean([Dd['M2017'],Dd['M2018'],Dd['M2019']])}
# 4 panel overlap weights
def Gweights(n_prev=3):
    # panels indexed by half-year; vintage t (May) uses panels 2t-5..2t ; weights 1/6 each
    from collections import defaultdict
    w=defaultdict(float); t=0
    for k in range(2*t-5,2*t+1): w[k]+=1/6
    for j in range(1,n_prev+1):
        for k in range(2*(t-j)-5,2*(t-j)+1): w[k]-=1/6/n_prev
    return dict(w)
w=Gweights(); 
shared={j:len(set(range(-5,1))&set(range(2*(-j)-5,2*(-j)+1))) for j in (1,2,3)}
varG_units=sum(v*v for v in w.values())  # var of G / s^2 where s^2 is per-panel noise variance
varD_units=6*(1/6)**2
out['overlap']={'shared_panels_of_6':shared,'weights_on_panels':{int(k):round(v,4) for k,v in sorted(w.items())},
  'Var(G)/Var(D)_if_independent_panel_noise':varG_units/varD_units,
  'Var(G)/Var(D)_if_no_panel_overlap_between_vintages':(1+1/3),
  'effective_panels_G_sum_abs_w':sum(abs(v) for v in w.values())}
# 5 variance decomposition on frozen history
rec=g[(g.eligible_recommended)]
# D cells belonging to recommended chains: collect (vintage,code) from chains
cells=set()
for r in rec.itertuples():
    codes=r.chain_codes_recommended.split('>'); i=int(r.vintage[1:])
    for j,c in enumerate(codes): cells.add(('M%d'%(i-3+j),c))
D=g[g.series=='May annual'].set_index(['vintage','industry'])
dd=pd.DataFrame([(v,c,D.loc[(v,c)].D,D.loc[(v,c)].mean_prse) for v,c in cells if (v,c) in D.index],columns=['vintage','industry','D','mean_prse'])
# lineage id = chain root: use industry code (codes constant except none renumbered) 
dd['t']=dd.vintage.str[1:].astype(int)
def twoway(df,col):
    x=df.copy()
    x['y']=x[col]
    # industry FE then year FE via alternating projections (balanced-ish)
    r=x.y.copy()
    for _ in range(200):
        r=r-r.groupby(x.industry).transform('mean'); r=r-r.groupby(x.t).transform('mean')
    return r
tot=dd.D.var()
ind_mean=dd.groupby('industry').D.transform('mean'); between=ind_mean.var()
within=dd.D-ind_mean
yr=within.groupby(dd.t).transform('mean')
res=twoway(dd,'D')
out['D_variance']={'n_cells':len(dd),'n_industries':dd.industry.nunique(),'vintages':sorted(dd.t.unique().tolist()),'var_total':tot,'share_between_industry':between/tot,
   'share_within_industry':within.var()/tot,'share_of_within_variance_explained_by_common_year_effects':1-res.var()/within.var(),
   'share_total_var_residual_after_industry_and_year':res.var()/tot,'sd_residual':res.std()}
# first differences
dd=dd.sort_values(['industry','t']); dd['dD']=dd.groupby('industry').D.diff(); dd['gap']=dd.groupby('industry').t.diff()
d1=dd[dd.gap==1].dropna(subset=['dD']).copy()
yrm=d1.groupby('t').dD.transform('mean'); r1=d1.dD-yrm
out['dD']={'n':len(d1),'var_dD':d1.dD.var(),'share_dD_var_from_year_effects':1-r1.var()/d1.dD.var(),'sd_dD_after_year_effects':r1.std(),'median_abs_dD_after_year_effects':float(r1.abs().median())}
# G variance
Gr=g[g.eligible_recommended].copy(); Gr['t']=Gr.vintage.str[1:].astype(int)
gy=Gr.groupby('t').G_rec.transform('mean'); gres=Gr.G_rec-gy
out['G_variance']={'n':len(Gr),'var_G':Gr.G_rec.var(),'share_G_var_from_year_effects':1-gres.var()/Gr.G_rec.var(),'sd_G_after_year_effects':gres.std(),'mean_G_by_vintage':{int(k):round(v,4) for k,v in Gr.groupby('t').G_rec.mean().items()}}
# sampling-error proxy: mean RSE (%) of all-occupation mean wage for the same cells
rs=Gr.mean_prse.dropna()
out['rse_proxy']={'median_mean_prse_pct':float(rs.median()),'p90_mean_prse_pct':float(rs.quantile(.9)),
   'implied_sd_D_if_P10_and_P50_have_rse_equal_to_mean_rse_(independent)':float(np.sqrt(2)*rs.median()/100),
   'implied_sd_G_noise_(x1.037)':float(1.037**.5*np.sqrt(2)*rs.median()/100),
   'ratio_sd_G_after_year_effects_to_implied_noise':float(out['G_variance']['sd_G_after_year_effects']/(1.037**.5*np.sqrt(2)*rs.median()/100)),
   'note':'BLS publishes emp_prse and mean_prse only; no percentile-wage standard errors (field_descriptions.xls in each zip).'}
json.dump(out,open(W+'work/analysis.json','w'),indent=1,default=str)
print(json.dumps(out,indent=1,default=str)[:6000])
pd.DataFrame(lines,columns=['check','vintage','release_date','P10','P50','D','source']).to_csv(W+'work/restaurant_rows.csv',index=False)
