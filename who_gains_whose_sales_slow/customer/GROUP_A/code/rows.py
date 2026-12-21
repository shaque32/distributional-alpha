import sys,re; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *; from revtab import parse_row
def rows(ck,adsh,rx=r'(?i)^(company|restaurant|franchise|net sales|sales|revenues?|total (net )?revenues?|distribution|rent|royalt|commissary|fresh dough|food|retail|bakery|net revenues?|operating revenues?|product|segment|total)',n=14,start=0.25,skip=0):
    t=load(ck,adsh); L=t.split('\n'); out=[]
    for i,l in enumerate(L):
        if i/len(L)<start: continue
        r=parse_row(l)
        if r and re.match(rx,r[0].strip()) and len(r[1])>=2 and r[1][0]>=1:
            out.append(f"{r[0][:34]}={r[1][0]:g}")
    return out[skip:skip+n]
if __name__=='__main__':
    ck=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 14; skip=int(sys.argv[3]) if len(sys.argv)>3 else 0
    for f in sorted(by[ck],key=lambda f:f['filed']):
        print(f['filed'],'; '.join(rows(ck,f['adsh'],n=n,skip=skip)))
