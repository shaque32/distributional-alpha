import sys,re; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *
def mine(cik,adsh,pats,n=5,ml=240,ctx=False):
    t=load(cik,adsh)
    out=[]
    for s in sentences(t):
        if 40<len(s)<1500 and all(re.search(p,s,re.I) for p in pats):
            m=re.search(pats[0],s,re.I)
            a=max(0,m.start()-100) if len(s)>ml else 0
            out.append(s[a:a+ml])
            if len(out)>=n: break
    return out
if __name__=='__main__':
    ciks=sys.argv[1].split(','); pats=sys.argv[2].split('&&'); n=int(sys.argv[3]) if len(sys.argv)>3 else 3
    for ck in ciks:
        c=[x for x in cands if x['cik']==ck][0]; s=screening(ck)
        print(f"== {ck} {c['name'][:25]} {s['filed']}")
        for x in mine(ck,s['adsh'],pats,n): print('  -',x)
