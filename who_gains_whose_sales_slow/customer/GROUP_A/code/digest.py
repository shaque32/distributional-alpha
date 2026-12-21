import sys,re; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *
def digest(cik,adsh,n=330):
    t=load(cik,adsh); b=business(t); bf=flat(b)
    # skip heading
    bf=re.sub(r'(?i)^item\s*1\s*[\.\-–—:]?\s*(description\s+of\s+)?(the\s+)?business\.?\s*','',bf)
    return len(b),bf[:n]
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 330
    for c in cands[lo:hi]:
        s=screening(c['cik'])
        try: L,d=digest(c['cik'],s['adsh'],n)
        except Exception as e: L,d=0,'ERR '+str(e)
        print(f"[{c['cik']}] {c['name'][:30]} sic{int(float(c['sic_last']))} {s['filed']} L{L//1000}k: {d}\n")
