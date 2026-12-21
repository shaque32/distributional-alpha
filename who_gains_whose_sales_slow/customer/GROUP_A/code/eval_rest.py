import sys,re,csv; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *; from revsplit import revenue_split
import os
NONCAT=re.compile(r'(?i)(retail|gift|amusement|package|merchandise|vending|culinary|contract|game|entertainment|liquor|bakery products|manufactur|bakery-caf.* dough|dough)')
def alcohol(t):
    hits=[]
    for s in sentences(t):
        if re.search(r'(?i)alcohol|beer|wine|liquor',s) and re.search(r'(?i)(sales|revenue)',s):
            for m in re.finditer(r'(\d+(\.\d+)?)\s*(%|percent)',s):
                hits.append((float(m.group(1)),s[:300]));break
    return hits
def noalc(t):
    m=re.search(r'(?i)[^.]{0,120}(do(es)? not|not) (currently )?(serve|sell|offer)[^.]{0,30}alcohol[^.]{0,80}',t)
    return m.group(0).strip() if m else None
def usq(t):
    # evidence of US-only
    pats=[r'(all|each) of (our|the company.s|its)[^.]{0,60}(restaurants?|stores?|units?|locations)[^.]{0,60}(are|is) (located )?in the United States',
          r'(restaurants?|stores?|units?|locations)[^.]{0,80}(in|across) (\d+|[a-z\-]+) states',
          r'(operate|operated|owned and operated)[^.]{0,100}in the United States',
          r'(all|substantially all)[^.]{0,80}(operations|revenues?|sales)[^.]{0,60}(United States|U\.S\.)']
    for p in pats:
        m=re.search(p,flat(t),re.I)
        if m: 
            s=flat(t); return s[max(0,m.start()-40):m.end()+60][:300]
    return None
def intl(t):
    n=len(re.findall(r'(?i)(company-?(owned|operated)|company restaurants?)[^.]{0,100}(Canada|Mexico|United Kingdom|Brazil|Puerto Rico|outside the United States|international|Japan|China)',t))
    return n
if __name__=='__main__':
    ids=[int(x) for x in sys.argv[1].split(',')]
    for ck in ids:
        for f in sorted(by[str(ck)],key=lambda f:f['filed']):
            p=f"{CACHE}/{ck}_{f['adsh']}.txt"
            if not os.path.exists(p): print(ck,f['filed'],'pending'); continue
            t=open(p).read(); r=revenue_split(t); al=alcohol(t); na=noalc(t); u=usq(t)
            print(ck,f['filed'],'rev',(round(r['share'],2),[c for c in r['comp']][:4]) if r else None,'alc',[a[0] for a in al][:3],'noalc' if na else '','us' if u else 'US?','intl',intl(t))
