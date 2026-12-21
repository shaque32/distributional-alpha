# Build 4-digit continuity classification across NAICS revisions using BLS-hosted QCEW revision tables.
# python3 -I scripts/concord.py   -> work/csv/revision_edges.csv, work/csv/break_class.csv
import xlrd, pandas as pd, re, collections
D='/home/user/wgt/wage/raw/docs/cew/'
def s6(v):
    s=str(v).strip()
    if s.endswith('.0'): s=s[:-2]
    return s
def load(path,sheet,hdr,ca,cb,ct=0):
    sh=xlrd.open_workbook(path).sheet_by_name(sheet); out=[]
    for r in range(hdr,sh.nrows):
        v=sh.row_values(r); out.append((str(v[ct]).strip().lower(),s6(v[ca]),s6(v[cb])))
    return out
REV={ 'R12':('NAICS2007','NAICS2012',load(D+'naics-2012-revision-table.xls','NAICS 2012 changes',2,1,3)),
      'R17':('NAICS2012','NAICS2017',load(D+'naics2017.xls','NAICS Comparison Table ',2,1,3)),
      'R22':('NAICS2017','NAICS2022',load(D+'n22/naics2022.xls','NAICS Comparison Table ',2,1,3))}
def components(rows):
    # nodes: ('a',code6) / ('b',code6); only 6-digit
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    touchedA=set(); touchedB=set(); typ=collections.defaultdict(set); unmapped=set()
    for t,a,b in rows:
        a6=a if len(a)==6 else ''; b6=b if len(b)==6 else ''
        if a6: f(('a',a6)); touchedA.add(a6)
        if b6: f(('b',b6)); touchedB.add(b6)
        if a6 and b6:
            par[f(('a',a6))]=f(('b',b6)); typ[('a',a6)].add(t); typ[('b',b6)].add(t)
        elif a6: typ[('a',a6)].add(t)
        elif b6: typ[('b',b6)].add(t)
    comp=collections.defaultdict(set)
    for x in list(par): comp[f(x)].add(x)
    root={x:f(x) for x in par}
    return comp,root,typ
def classify(rev,a4codes,b4codes):
    va,vb,rows=REV[rev]; comp,root,typ=components(rows)
    # index nodes by 4-digit prefix
    byA=collections.defaultdict(set); byB=collections.defaultdict(set)
    for (side,c) in root:
        (byA if side=='a' else byB)[c[:4]].add((side,c))
    res={}
    for X in sorted(set(a4codes)):
        start=set(byA.get(X,set()))
        # candidate Y: same code if present in b, else derived
        roots={root[n] for n in start}
        Ys=set(); 
        nodes=set()
        for r in roots: nodes|=comp[r]
        PA={c[:4] for (s,c) in nodes if s=='a'}; PB={c[:4] for (s,c) in nodes if s=='b'}
        if not start:
            Y=X
            sb=set(byB.get(Y,set()))
            if not sb:
                res[X]=(Y,'same','no 6-digit code under %s touched in %s revision table'%(X,rev)); continue
            roots={root[n] for n in sb}; nodes=set()
            for r in roots: nodes|=comp[r]
            PA={c[:4] for (s,c) in nodes if s=='a'}; PB={c[:4] for (s,c) in nodes if s=='b'}
            res[X]=(Y,'changed','%s: code %s absorbs/receives 6-digit codes from other 4-digit groups %s'%(rev,Y,sorted(PA-{X}) or sorted(PA)))
            continue
        # closed?
        types=sorted({t for n in nodes for t in typ.get(n,())})
        if PA=={X} and len(PB)==1:
            Y=next(iter(PB)); 
            # also check Y not receiving from others (already in closure) 
            if any(t=='remove' for t in [tt for n in nodes if n[0]=='a' for tt in typ.get(n,())]) and not any(len(typ.get(n,()))>1 or 1 for n in nodes):
                pass
            res[X]=(Y,'same' ,'%s: 6-digit changes closed within group %s->%s; types=%s'%(rev,X,Y,','.join(types)))
        else:
            res[X]=(next(iter(PB)) if len(PB)==1 else '', 'changed','%s: 4-digit %s linked to a-groups %s and b-groups %s; types=%s'%(rev,X,sorted(PA),sorted(PB),','.join(types)))
    return res
if __name__=='__main__':
    import json
    d=pd.read_csv('/home/user/wgt/wage/work/csv/allocc_tagged.csv',dtype=str,keep_default_na=False)
    n4=d[d.kind=='nat4d']
    last={'R12':'M2011','R17':'M2016','R22':'M2021'}
    out=[]
    for rev,v in last.items():
        a4=[c[:4] for c in n4[(n4.vintage==v)&n4.naics.str.match(r'^\d{4}00$')].naics]
        r=classify(rev,a4,[])
        for X,(Y,s,e) in r.items(): out.append((rev,X,Y,s,e))
    o=pd.DataFrame(out,columns=['revision','a_code4','b_code4','status','evidence'])
    o.to_csv('/home/user/wgt/wage/work/csv/break_class_raw.csv',index=False)
    print(o.groupby(['revision','status']).size())
    print(o[o.status=='changed'].head(40).to_string())
