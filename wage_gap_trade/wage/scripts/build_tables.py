# intervals.csv, survival.csv, release_dates.csv. python3 -I scripts/build_tables.py
import sys, datetime as dt, pickle, zipfile, hashlib, collections, math, csv
sys.path.insert(0,'/home/user/wgt/wage/scripts')
import pandas as pd, numpy as np
import calendar_nyse as cal
W='/home/user/wgt/wage/'
g=pd.read_csv(W+'grid.csv',dtype={'industry':str},keep_default_na=False)
res=pickle.load(open(W+'work/csv/res.pkl','rb'))
MAY=['M%d'%y for y in range(2003,2023)]; MAYI={v:i for i,v in enumerate(MAY)}
REL=dict(g.drop_duplicates('vintage')[['vintage','release_date']].values)
rd=lambda v: dt.date.fromisoformat(REL[v])
SEAL=dt.date(2024,1,1)
VARS=['strict','lenient','permissive','recommended','rec_ext']
title={ (r.vintage,r.industry):r.industry_title for r in g.itertuples()}
rows=[]; unions={}
for var in VARS:
    el={(t,x):v for (vv,t,x),v in res.items() if vv==var and v['elig']}
    # successor map: (t,x)->(t+1,y) where chain[2]==x
    nxt={}; has_prev=set()
    for (t,x),v in el.items():
        i=MAYI[t]
        if i>0 and v['chain'] and (MAY[i-1],v['chain'][2]) in el:
            nxt[(MAY[i-1],v['chain'][2])]=(t,x); has_prev.add((t,x))
    starts=sorted([k for k in el if k not in has_prev],key=lambda k:(MAYI[k[0]],k[1]))
    cover=[]
    for s in starts:
        run=[s]
        while run[-1] in nxt: run.append(nxt[run[-1]])
        t0,x0=run[0]; t1,x1=run[-1]
        start=rd(t0); end=rd(MAY[MAYI[t1]+1]) if MAYI[t1]+1<len(MAY) else SEAL
        fs=cal.next_session(start); ls=cal.prev_session(end)
        nsess=len(cal.sessions(fs,ls))
        first_chain_vintage=MAY[MAYI[t0]-3]
        warm_start=rd(first_chain_vintage)
        warm_sessions=len(cal.sessions(cal.next_session(warm_start),cal.prev_session(start)))
        rows.append(dict(variant=var,industry_first=x0,industry_last=x1,title_last=title.get((t1,x1),''),
            first_G_vintage=t0,last_G_vintage=t1,n_annual_G=len(run),interval_start_release=start.isoformat(),interval_end_next_release=end.isoformat(),
            first_usable_session=fs.isoformat(),last_usable_session=ls.isoformat(),sessions=nsess,calendar_years=round((end-start).days/365.25,3),
            warmup_first_vintage=first_chain_vintage,warmup_sessions_before_first_G=warm_sessions))
        cover.append((start,end))
    # union of calendar coverage
    cover.sort(); tot=0; cur=None
    for a,b in cover:
        if cur is None: cur=[a,b]
        elif a<=cur[1]: cur[1]=max(cur[1],b)
        else: tot+=(cur[1]-cur[0]).days; cur=[a,b]
    if cur: tot+=(cur[1]-cur[0]).days
    unions[var]=tot/365.25
I=pd.DataFrame(rows); I.to_csv(W+'intervals.csv',index=False)
print('union calendar years with >=1 industry having G:',{k:round(v,2) for k,v in unions.items()})
print(I.groupby('variant').agg(n_intervals=('n_annual_G','size'),mean_years=('calendar_years','mean'),sum_years=('calendar_years','sum'),industries=('industry_last','nunique')))
# survival
sv=[]
for t in MAY:
    s=g[g.vintage==t]
    d=dict(vintage=t,release_date=REL[t],rows_in_file=len(s),n_4digit=int((s.level=='4d').sum()),n_3digit_in_4digit_file=int((s.level=='3d').sum()),n_oes_aggregate=int((s.level=='agg').sum()),n_with_D=int(s.D.astype(str).ne('').sum()))
    for var,col in [('strict','eligible_strict_original'),('lenient','eligible_lenient_codes'),('permissive','eligible_permissive_bridge'),('recommended','eligible_recommended'),('rec_ext','eligible_rec_extended_pre2008')]:
        d['n_G_'+var]=int(s[col].sum())
    sv.append(d)
S=pd.DataFrame(sv); 
S.loc[len(S)]=dict(vintage='TOTAL',release_date='',**{c:int(S[c].sum()) for c in S.columns if c not in('vintage','release_date')})
S.to_csv(W+'survival.csv',index=False); print(S.to_string())
pickle.dump(unions,open(W+'work/csv/unions.pkl','wb'))
