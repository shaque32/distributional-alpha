import sys,re,os,json; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *; from revsplit import revenue_split; from proceed_list import *
from multiprocessing import Pool
def alc_sents(t):
    hits=[]
    for s in sentences(t):
        if len(s)<2500 and re.search(r'(?i)alcohol|beer|wine|liquor|spirits',s) and re.search(r'(?i)(sales|revenue)',s) and re.search(r'\d+(\.\d+)?\s*(%|percent)',s):
            m=re.search(r'\d+(\.\d+)?\s*(%|percent)',s); a=max(0,m.start()-170)
            hits.append(re.sub(r'\s+',' ',s[a:a+330]).strip())
            if len(hits)>=4: break
    return hits
def one(args):
    ck,f=args
    try:
        t=load(ck,f['adsh'])
    except Exception as e: return (ck,f['adsh'],{'err':str(e)})
    r=revenue_split(t)
    na=re.search(r'(?i)[^.]{0,120}(do(es)? not|not) (currently )?(serve|sell|offer)[^.]{0,30}alcohol[^.]{0,80}',t)
    fl=flat(t)
    us=None
    for p in [r'(all|each) of (our|the company.s|its)[^.]{0,60}(restaurants?|stores?|units?|locations|supermarkets)[^.]{0,60}(are|is) (located )?in the United States',
          r'(operat\w+|owned)[^.]{0,120}(restaurants?|stores?|supermarkets|dealerships|convenience stores|locations|units)[^.]{0,60}(in|across|throughout) (\d+|[a-z\-]+) states',
          r'(all|substantially all)[^.]{0,80}(operations|revenues?|sales)[^.]{0,60}(United States|U\.S\.)']:
        m=re.search(p,fl,re.I)
        if m: us=fl[max(0,m.start()-30):m.end()+50][:300]; break
    ints=[fl[m.start():m.start()+200] for m in re.finditer(r'(?i)(company-?(owned|operated)|company restaurants?)[^.]{0,100}(Canada|Mexico|United Kingdom|Brazil|Puerto Rico|outside the United States|international|Japan|China)',fl)][:2]
    return (ck,f['adsh'],dict(rev=r,alc=alc_sents(t),noalc=(na.group(0).strip()[:250] if na else None),us=us,ints=ints,ex13=os.path.exists(f"{CACHE}/{ck}_{f['adsh']}.ex13.txt")))
if __name__=='__main__':
    jobs=[(ck,f) for ck in PROCEED for f in by[str(ck)]]
    with Pool(8) as p: res=p.map(one,jobs,chunksize=4)
    out={}
    for ck,adsh,d in res: out[f'{ck}_{adsh}']=d
    json.dump(out,open('/home/user/wgs/customer/GROUP_A/features.json','w'))
    print(len(out))
