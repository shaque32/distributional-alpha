# Build the industry-by-vintage grid, links, G, eligibility variants. python3 -I scripts/build_grid.py
import sys, re, math, datetime as dt, collections
sys.path.insert(0,'/home/user/wgt/wage/scripts')
import pandas as pd, numpy as np
import concord as C
W='/home/user/wgt/wage/'
d=pd.read_csv(W+'work/csv/allocc_tagged.csv',dtype=str,keep_default_na=False)
n4=d[d.kind=='nat4d'].copy()
for c in ['tot_emp','emp_prse','h_mean','mean_prse','h_pct10','h_median','a_pct10','a_median','pct_rpt']:
    n4[c+'_n']=pd.to_numeric(n4[c],errors='coerce')
n4['D']=np.log(n4.h_median_n/n4.h_pct10_n); n4['W']=np.log(n4.h_median_n)
def lvl(c):
    if not (c[:4].isdigit() and c.endswith('00')): return 'agg'
    return '3d' if c[3]=='0' else '4d'
n4['level']=n4.naics.map(lvl)
n4['members']=n4.apply(lambda r: re.findall(r'\b(\d{4})\b',r.naics_title) if r.level=='agg' else ([r.naics[:3]] if r.level=='3d' else [r.naics[:4]]),axis=1)
MAY=['M%d'%y for y in range(2003,2023)]
NOV=['N2002','N2003','N2004']
VER={}; REL={}; REF={}
for _,r in n4.drop_duplicates('vintage').iterrows(): VER[r.vintage]=r.naics_version; REL[r.vintage]=r.release_date; REF[r.vintage]=r.ref
REV_AT={'M2008':'R07','M2012':'R12','M2017':'R17','M2022':'R22'}  # first vintage of a new NAICS version
ROW={(r.vintage,r.naics):r for r in n4.itertuples()}
codes_by_v={v:set(n4[n4.vintage==v].naics) for v in VER}
# BLS 2007 revision touched 6-digit codes -> 4-digit parents (partial list; QCEW naics-2007 page)
t07=open(W+'raw/docs/cew/naics2007_changes_text.txt').read()
touched07={x[:4] for x in re.findall(r'\b(\d{5,6})\b',t07)}
# documented OES scope changes (BLS methods statements)
DOC={ ('M2013','M2014','713200'):'BLS methods May 2014: local-government gambling establishments and casino hotels sampled with certainty from Nov 2011 sample (4-digit 7132); employment x1.98 between vintages',
      ('M2016','M2017','624100'):'BLS FAQ/methods May 2017: in-scope NAICS 624120 establishments previously coded 814110 included for first time (scope increase)'}
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def emp_ratio(a,b,x,y):
    ea=ROW[(a,x)].tot_emp_n; eb=ROW[(b,y)].tot_emp_n
    return (eb/ea) if ea and ea>0 else float('nan')
COVID_PAIRS={('M2019','M2020'),('M2020','M2021'),('M2021','M2022')}
cls={}  # (rev, a_code) -> (Y,status,evidence)
def classify_row(rev,r_a,vb):
    va,vbn,rows=C.REV[rev]; comp,root,typ=C.components(rows)
    byA=collections.defaultdict(set); byB=collections.defaultdict(set)
    for (side,c) in root: (byA if side=='a' else byB)[c].add((side,c))
    return comp,root,typ
CACHE={rv:C.components(C.REV[rv][2]) for rv in ['R12','R17','R22']}
def nodes_with_prefix(rev,side,prefixes):
    comp,root,typ=CACHE[rev]
    return {n for n in root if n[0]==side and any(n[1].startswith(p) for p in prefixes)}
def concord_link(rev,ra,vb):
    """ra: row in last vintage of old version; returns (Y, status, tier, evidence)"""
    comp,root,typ=CACHE[rev]
    ma=ra.members
    startA=nodes_with_prefix(rev,'a',ma)
    Y=ra.naics
    # candidate Y: same code in vb, else derive from closure
    ymem=None
    if Y in codes_by_v[vb]: ymem=ROW[(vb,Y)].members
    roots={root[n] for n in startA}; nodes=set()
    for r in roots: nodes|=comp[r]
    PA={c[:4] for (s,c) in nodes if s=='a'}; PB={c[:4] for (s,c) in nodes if s=='b'}
    if not startA:
        # no 6-digit code under this industry is listed as changed; check b-side of same code
        if Y not in codes_by_v[vb]:
            return ('', 'absent', 'A', '%s: code %s not published in %s (OES 2017 aggregation notice / 2022 mapping); no 6-digit changes listed'%(rev,Y,vb))
        sb=nodes_with_prefix(rev,'b',ROW[(vb,Y)].members)
        if not sb: return (Y,'same','A','%s (BLS QCEW revision table %s): no 6-digit code under %s is listed as new/split/merged/redefined; code %s present in %s'%(rev,rev,ra.members,Y,vb))
        roots={root[n] for n in sb}; nodes=set()
        for r in roots: nodes|=comp[r]
        PA2={c[:4] for (s,c) in nodes if s=='a'}
        return (Y,'changed','A','%s: code %s receives 6-digit codes from other 4-digit groups %s'%(rev,Y,sorted(PA2-set(ra.members))))
    # closure exists
    mem_a=set(ma) if ra.level!='3d' else None
    if ra.level=='3d': okA=all(p[:3]==ra.naics[:3] for p in PA)
    else: okA=PA<=set(ma)
    if not okA: return ('', 'changed','A','%s: 6-digit codes of %s are tied to other 4-digit groups %s'%(rev,ra.members,sorted(PA-set(ma))))
    if not PB: return ('', 'changed','A','%s: 6-digit codes of %s have no mapped successor (removed)'%(rev,ra.members))
    # successor code: same code if present and closure b-parents within its members
    ycands=[y for y in codes_by_v[vb] if (ROW[(vb,y)].level==ra.level and set(PB)>=set() )]
    if Y in codes_by_v[vb]:
        okB=all(any(c.startswith(m) for m in ROW[(vb,Y)].members) for c in PB) if ROW[(vb,Y)].level!='3d' else all(c[:3]==Y[:3] for c in PB)
        # also all b-members' touched nodes must be inside closure (checked by closure construction) and no extra a-groups
        if okB:
            return (Y,'same','A','%s (BLS QCEW revision table): 6-digit changes under %s are closed within the group; types=%s'%(rev,ra.members,','.join(sorted({t for n in nodes for t in typ.get(n,())}))))
        return ('', 'changed','A','%s: successor 4-digit groups %s differ from published code %s'%(rev,sorted(PB),Y))
    return ('', 'absent','A','%s: successor groups %s but code %s not published in %s'%(rev,sorted(PB),Y,vb))
def link(va,vb,ra):
    """link industry row ra in vintage va to vintage vb (consecutive annual May vintages)."""
    x=ra.naics
    if va=='M2007' and vb=='M2008':
        if x not in codes_by_v[vb]: return ('', 'absent','B','R07: code %s ("%s") not published in M2008 (NAICS 2007)'%(x,ra.naics_title))
        rb=ROW[(vb,x)]; ratio=emp_ratio(va,vb,x,x)
        if ra.level=='agg': return (x,'absent','B','n/a')
        flags=[]
        if x[:4] in touched07: return (x,'changed','B','R07: 4-digit %s contains 6-digit codes listed by BLS as new/split in the 2007 revision (QCEW naics-2007 page); no 6-digit concordance retrievable (census.gov 403)'%x[:4])
        if ratio==ratio and not (0.5<=ratio<=2.0): return (x,'changed','B','R07: employment ratio %.2f outside [0.5,2.0]'%ratio)
        if norm(ra.naics_title)!=norm(rb.naics_title): return (x,'unverified','B','R07: title changed "%s" -> "%s"; no concordance'%(ra.naics_title,rb.naics_title))
        return (x,'unverified','B','R07: same code and title, employment ratio %.3f, not on BLS 2007 changed list; scope unverified (6-digit NAICS2002-2007 concordance not retrievable)'%ratio)
    if (va,vb) in [('M2011','M2012'),('M2016','M2017'),('M2021','M2022')]:
        rev=REV_AT[vb]
        Y,s,t,e=concord_link(rev,ra,vb)
        if s=='same':
            rb=ROW[(vb,Y)]; ratio=emp_ratio(va,vb,x,Y)
            if (va,vb) in COVID_PAIRS: pass
            elif ratio==ratio and not (0.5<=ratio<=2.0): return (Y,'changed',t,e+'; employment ratio %.2f outside [0.5,2.0]'%ratio)
            if (va,vb,x) in DOC: return (Y,'changed',t,DOC[(va,vb,x)])
            return (Y,s,t,e+'; employment ratio %.3f'%ratio)
        return (Y,s,t,e)
    # within NAICS version
    if x not in codes_by_v[vb]: return ('', 'absent','A','code %s not published in %s'%(x,vb))
    rb=ROW[(vb,x)]; ratio=emp_ratio(va,vb,x,x)
    if (va,vb,x) in DOC: return (x,'changed','A',DOC[(va,vb,x)]+'; employment ratio %.2f'%ratio)
    if (va,vb) not in COVID_PAIRS and ratio==ratio and not (0.5<=ratio<=2.0):
        return (x,'changed','A','undocumented employment ratio %.2f outside [0.5,2.0] between %s and %s: treated as scope change'%(ratio,va,vb))
    return (x,'same','A','same code within %s; employment ratio %.3f'%(VER[va],ratio))
# links for every row of every May vintage
LINK={}
for i,va in enumerate(MAY[:-1]):
    vb=MAY[i+1]
    for x in sorted(codes_by_v[va]):
        LINK[(va,x)]=link(va,vb,ROW[(va,x)])
import pickle
pickle.dump((LINK,),open(W+'work/csv/links.pkl','wb'))
rows=[]
for (va,x),(y,s,t,e) in LINK.items(): rows.append((va,MAY[MAY.index(va)+1],x,y,s,t,e))
L=pd.DataFrame(rows,columns=['from_vintage','to_vintage','from_code','to_code','status','evidence_tier','evidence'])
L.to_csv(W+'work/csv/links.csv',index=False)
print(L.groupby(['to_vintage','status']).size().unstack(fill_value=0))
