# Compute G variants, grid.csv, intervals.csv, survival.csv, release_dates.csv. python3 -I scripts/build_outputs.py
import sys, datetime as dt, collections, math, json
sys.path.insert(0,'/home/user/wgt/wage/scripts')
import pandas as pd, numpy as np
import calendar_nyse as cal
exec(open('/home/user/wgt/wage/scripts/build_grid.py').read().split("# links for every row")[0])  # reuse loaders/linkers (no side effects)
import pickle
(LINK,)=pickle.load(open(W+'work/csv/links.pkl','rb'))
MAYI={v:i for i,v in enumerate(MAY)}
SEAL=dt.date(2024,1,1)
def rd(v): return dt.date.fromisoformat(REL[v])
SOC_H={'M2010','M2011','M2019','M2020'}
ESTIM={'M2021':'MB3 estimator first used (May 2021)','M2022':'MB3 + changed wage processing + NAICS 2022 (May 2022)'}
# ---------- variant link predicates ----------
def allowed(variant,va,vb,x,lk):
    y,s,t,e=lk
    if variant=='permissive': return s in ('same','unverified') and y!=''
    if variant in('recommended','rec_ext'): return s=='same' and t=='A'
    if variant=='lenient': return (x in codes_by_v[vb])
    if variant=='strict':
        return (x in codes_by_v[vb]) and VER[va]==VER[vb]
def chain(variant,t,x):
    """return list of codes [c_{t-3},...,c_t] or None, plus failing reason"""
    i=MAYI[t]; cur=x; codes=[x]
    for j in range(3):
        ip=i-1-j
        if ip<0: return None,'fewer_than_3_prior_annual_vintages'
        va,vb=MAY[ip],MAY[ip+1]
        # find predecessor code mapping to cur
        cands=[c for c in codes_by_v[va] if (va,c) in LINK and LINK[(va,c)][0]==cur]
        if variant in('lenient','strict') : cands=[c for c in [cur] if cur in codes_by_v[va]]
        if not cands: 
            # find reason: look at same-code link
            c=cur
            if (va,c) in LINK: return None,'link %s->%s %s: %s'%(va,vb,LINK[(va,c)][1],LINK[(va,c)][3])
            return None,'code %s not published in %s'%(cur,va)
        c=cands[0]; lk=LINK[(va,c)]
        if variant in('lenient','strict'): lk=(c,'same','A','')
        if not allowed(variant,va,vb,c,lk):
            return None,'link %s->%s %s: %s'%(va,vb,lk[1],lk[3])
        codes.insert(0,c); cur=c
    return codes,''
def Dval(v,c): 
    r=ROW.get((v,c)); return None if r is None or r.D!=r.D else r.D
def Gcalc(codes,t):
    vs=[MAY[MAYI[t]-3+j] for j in range(4)]
    ds=[Dval(v,c) for v,c in zip(vs,codes)]
    if any(x is None for x in ds): return None,ds
    return ds[3]-sum(ds[:3])/3,ds
def window_ok(variant,t):
    i=MAYI[t]; vs=[MAY[i-3+j] for j in range(4)] if i>=3 else []
    if not vs: return False,'fewer_than_3_prior_annual_vintages'
    if variant in('strict','lenient'):
        if not all(int(v[1:])>=2012 for v in vs): return False,'before May 2012 start of the audited eleven vintages'
    if variant=='strict':
        if len({VER[v] for v in vs})>1: return False,'window straddles a NAICS revision (global break rule)'
        if any(v=='M2021' for v in vs) and any(v!='M2021' and int(v[1:])<2021 for v in vs): return False,'window straddles MB3 (May 2021) (global break rule)'
        if any(v=='M2022' for v in vs): return False,'window includes May 2022 (MB3 + wage processing + NAICS 2022)'
    if variant in('recommended','rec_ext'):
        if variant=='recommended' and any(v in('M2003','M2004') for v in vs): return False,'window includes M2003/M2004, which pool pre-Nov-2002 annual samples counted as two panels each (BLS Survey Methods May 2003); frozen history starts at M2005'
        if any(v in ESTIM for v in vs) and any(v not in ESTIM for v in vs):
            return False,'window straddles estimator/wage-processing break (MB3 May 2021; wage processing + NAICS 2022 May 2022)'
        if sum(v in ESTIM for v in vs)>0: return False,'window includes May 2021/2022 vintage; fewer than 4 vintages under one estimator'
    return True,''
VARS=['strict','lenient','permissive','recommended','rec_ext']
res={}  # (variant,t,x)-> dict
for t in MAY:
    for x in sorted(codes_by_v[t]):
        r=ROW[(t,x)]
        for var in VARS:
            ok,why=window_ok(var,t)
            entry={'elig':False,'G':None,'chain':None,'why':why}
            if ok:
                codes,why2=chain(var,t,x)
                if codes is None: entry['why']=why2
                else:
                    g,ds=Gcalc(codes,t)
                    if g is None: entry['why']='D missing in chain'
                    else:
                        entry.update(elig=True,G=g,chain=codes,why='')
                        if var in('recommended','rec_ext') and r.level!='4d' and entry['elig']:
                            entry.update(elig=False,why=('three_digit_row_published_in_four_digit_file_not_a_4digit_group' if r.level=='3d' else 'oes_specific_aggregate_not_a_naics_4digit_group'))
            elif var=='permissive' or True:
                pass
            res[(var,t,x)]=entry
# permissive G values also for diagnostics where window fails only for estimator? (leave)
# ---------- grid.csv ----------
def own_scope(r):
    if r.own_code in ('235',): return 'private+state+local (schools/hospitals)'
    if r.own_code=='57': return 'private+local government (casino/lodging)'
    if r.own_code in('1','2','3'): return {'1':'federal','2':'state','3':'local'}[r.own_code]
    if r.ownership.strip(): return r.ownership.strip()
    if r.naics[:4] in ('6111','6112','6113','6114','6115','6116','6117','6221','6222','6223'): return 'private+state+local (schools/hospitals; verified vs owner file sums)'
    if r.naics[:4]=='4911': return 'federal (Postal Service)'
    if r.naics[:3]=='999': return 'government (OES designation)'
    return 'private (default; no ownership field in this vintage file)'
rows=[]
for r in n4.itertuples():
    t=r.vintage; ann=t in MAYI
    flags=[]
    if t in SOC_H: flags.append('SOC_hybrid')
    if t in ESTIM: flags.append(ESTIM[t])
    if t in ('M2020','M2021','M2022'): flags.append('COVID_response_rate_caution')
    if r.level!='4d': flags.append('level='+r.level)
    prev=LINK.get((MAY[MAYI[t]-1],'')) if False else None
    link_ev=''
    if ann and MAYI[t]>0:
        va=MAY[MAYI[t]-1]
        c=[(k[1],v) for k,v in LINK.items() if k[0]==va and v[0]==r.naics]
        if c: link_ev='%s:%s:%s'%(c[0][0],c[0][1][1],c[0][1][3])
        else: link_ev='no predecessor code mapping into this code'
    e={v:(res.get((v,t,r.naics)) if ann else None) for v in VARS}
    def f(v,k):
        return '' if e[v] is None else e[v][k]
    rec=e['recommended']
    rows.append(dict(industry=r.naics,industry_title=r.naics_title,level=r.level,naics_version=r.naics_version,vintage=t,
        ref_period=r.ref,series='May annual' if ann else 'Nov semiannual (not an annual vintage)',release_date=r.release_date,release_time_et='10:00',
        P10=r.h_pct10_n,P50=r.h_median_n,D=round(r.D,6),W=round(r.W,6),tot_emp=r.tot_emp_n,emp_prse=r.emp_prse_n,mean_prse=r.mean_prse_n,
        ownership_scope=own_scope(r),source_zip=r.zip+'.zip',source_file=r.file,source_row=int(r.excel_row),source_cols='H_PCT10,H_MEDIAN (hourly), OCC_CODE=00-0000',
        G_recommended=('' if not(rec and rec['elig']) else round(rec['G'],6)),
        G_permissive=('' if not(e['permissive'] and e['permissive']['elig']) else round(e['permissive']['G'],6)),
        eligible_strict_original=bool(e['strict'] and e['strict']['elig']),eligible_lenient_codes=bool(e['lenient'] and e['lenient']['elig']),
        eligible_permissive_bridge=bool(e['permissive'] and e['permissive']['elig']),eligible_recommended=bool(rec and rec['elig']),eligible_rec_extended_pre2008=bool(e['rec_ext'] and e['rec_ext']['elig']),
        chain_codes_recommended='>'.join(rec['chain']) if rec and rec['elig'] else '',
        evidence_link_from_previous_vintage=link_ev,
        exclusion_reason_recommended=('Nov semiannual vintage; not an annual vintage' if not ann else ('' if rec['elig'] else rec['why'])),
        exclusion_reason_strict=('' if not ann else ('' if e['strict']['elig'] else e['strict']['why'])),
        flags=';'.join(flags)))
G=pd.DataFrame(rows)
G.to_csv(W+'grid.csv',index=False)
pickle.dump(res,open(W+'work/csv/res.pkl','wb'))
pd.set_option('display.width',200)
print(G.groupby('vintage')[['eligible_strict_original','eligible_lenient_codes','eligible_permissive_bridge','eligible_recommended','eligible_rec_extended_pre2008']].sum().loc[MAY])
print('totals',G[['eligible_strict_original','eligible_lenient_codes','eligible_permissive_bridge','eligible_recommended','eligible_rec_extended_pre2008']].sum().to_dict())
