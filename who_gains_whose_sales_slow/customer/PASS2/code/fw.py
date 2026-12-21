import csv,re,os,glob,collections
ROOT='/home/user/wgs/customer'
rows={}   # (cik,adsh) -> original row
order=[]
for g in 'AB':
    for r in csv.DictReader(open(f'{ROOT}/GROUP_{g}/assignments.csv')):
        r['_g']=g; rows[(r['cik'],r['adsh'])]=r; order.append((r['cik'],r['adsh']))
byc=collections.defaultdict(list)
for k in order: byc[k[0]].append(k[1])
S={}
_txt={}
def txt(cik,adsh):
    k=(cik,adsh)
    if k not in _txt:
        _txt[k]=re.sub(r'\s+',' ',open(f'{ROOT}/PASS2/txt/{cik}_{adsh}.txt').read())
    return _txt[k]
def sel(cik,spec):
    """spec: 'all', suffix string like '-13-', list of suffixes, or 'rej'"""
    L=byc[cik]
    if spec=='all': return L
    if spec=='rej': return [a for a in L if rows[(cik,a)]['decision']=='reject' and rows[(cik,a)]['reason_code'] not in('bound_below_0.70','bound_lt_70')]
    if isinstance(spec,str): spec=[spec]
    out=[]
    for s in spec:
        m=[a for a in L if (('-'+s+'-' in a) if len(s)==2 else (s in a))]
        if len(m)!=1: raise SystemExit(f'sel {cik} {s} -> {m}')
        out+=m
    return out
def quote(cik,adsh,pats):
    t=txt(cik,adsh); qs=[]
    for p in pats:
        m=re.search(p,t)
        if not m: raise SystemExit(f'NO QUOTE {cik} {adsh} {p}')
        s=m.group(0).strip()
        if len(s)>150: s=s[:150]
        qs.append(s)
    q=' || '.join(qs)
    return q[:300]
def R(cik,spec,decision,reason,cat=None,a=None,b=None,c=None,flags='',q=(),note='',url=None):
    for adsh in sel(cik,spec):
        o=rows[(cik,adsh)]
        S[(cik,adsh)]=dict(decision=decision,reason=reason,cat=cat or o['category'],a=a,b=b,c=c,flags=flags,
                           quote=quote(cik,adsh,q) if q else '',note=note,url=url or o['evidence_url'])

def nums(cik,adsh,pat,flags=0):
    """first regex match on normalized text; returns list of floats from groups (None if no match)"""
    m=re.search(pat,txt(cik,adsh),flags)
    if not m: return None
    return [float(g.replace(',','')) for g in m.groups()]
def show(cik):
    for a in byc[cik]:
        o=rows[(cik,a)]; print(a,o['filed'],o['decision'],o['reason_code'],o['category'])
