# Global per-vintage usable windows by variant; warm-up and lost sessions. python3 -I scripts/windows.py
import sys, datetime as dt, pandas as pd
sys.path.insert(0,'/home/user/wgt/wage/scripts'); import calendar_nyse as cal
W='/home/user/wgt/wage/'
g=pd.read_csv(W+'grid.csv',dtype={'industry':str},keep_default_na=False)
rel=dict(g.drop_duplicates('vintage')[['vintage','release_date']].values)
MAY=['M%d'%y for y in range(2003,2023)]
SEAL=dt.date(2024,1,1)
cols={'strict':'eligible_strict_original','lenient':'eligible_lenient_codes','permissive':'eligible_permissive_bridge','recommended':'eligible_recommended','rec_ext':'eligible_rec_extended_pre2008'}
rows=[]
for var,c in cols.items():
    for i,v in enumerate(MAY):
        n=int(g[(g.vintage==v)][c].sum())
        if n==0: continue
        s=dt.date.fromisoformat(rel[v]); e=dt.date.fromisoformat(rel[MAY[i+1]]) if i+1<len(MAY) else SEAL
        fs=cal.next_session(s); ls=cal.prev_session(e)
        rows.append(dict(variant=var,G_vintage=v,n_industries_with_G=n,release=s.isoformat(),first_usable_session=fs.isoformat(),last_usable_session=ls.isoformat(),sessions=len(cal.sessions(fs,ls)),calendar_years=round((e-s).days/365.25,3)))
Wn=pd.DataFrame(rows); Wn.to_csv(W+'vintage_windows.csv',index=False)
print(Wn.groupby('variant').agg(vintages=('G_vintage','size'),sessions=('sessions','sum'),years=('calendar_years','sum')))
# warm-up and loss for recommended: first vintage in chain M2008 released 2009-05-01; first G M2011 2012-03-27
def n(a,b): return len(cal.sessions(a,b))
d=dt.date.fromisoformat
print('rec warmup sessions 2009-05-01..2012-03-26:',n(cal.next_session(d('2009-05-01')),cal.prev_session(d('2012-03-27'))))
print('rec sessions after last interval end (2022-03-31)..2023-12-29:',n(d('2022-03-31'),cal.prev_session(SEAL)))
print('strict warmup (M2012 release 2013-03-29 -> first G 2016-03-30):',n(cal.next_session(d('2013-03-29')),cal.prev_session(d('2016-03-30'))))
print('strict: sessions 2016-03-30..2023-12-29 total',n(d('2016-03-30'),cal.prev_session(SEAL)),'; gap sessions 2018-03-30..2021-03-30:',n(d('2018-03-30'),d('2021-03-30')),' 2022-03-31..2023-12-29:',n(d('2022-03-31'),cal.prev_session(SEAL)))
print(Wn[Wn.variant.isin(['strict','lenient','recommended'])].to_string())
