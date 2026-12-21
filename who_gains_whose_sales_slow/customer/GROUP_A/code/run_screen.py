import sys,csv,re; sys.path.insert(0,'/home/user/wgs/customer/GROUP_A/code')
from extract import *; from screenlist import *; from proceed_list import *; from screen_rules import *
def clean(q): return re.sub(r'\s+',' ',q).strip().replace('|','').strip()[:300]
def find(t,rx,n=1):
    if not rx: return None
    for s in sentences(t):
        m=re.search(rx,s,re.I)
        if m and 40<len(s)<2500:
            a=max(0,m.start()-60)
            return clean(s[a:a+300])
    return None
def default_reason(c):
    sic=int(float(c['sic_last']))
    if 4400<=sic<4500 or sic==4700 or sic==4512: return 'NOT_CONSUMER' if sic!=4512 else 'INDETERMINATE'
    if sic in (4832,4833,4841,4899,4813,4812,4822): return 'NOT_CONSUMER'
    if 4900<=sic<5000: return 'UTIL'
    return 'INDETERMINATE'
rows=[]
for c in cands:
    ck=int(c['cik']); s=screening(c['cik']); t=load(c['cik'],s['adsh']); url=open(f"{CACHE}/{ck}_{s['adsh']}.meta").read().strip()
    sic=int(float(s['sic'] if s['sic'] else c['sic_last']))
    if ck in PROCEED:
        dec,reason,rx='proceed','',None
        q=find(t,r'(operat|own)[^.]{0,200}(restaurant|store|dealership|supermarket|convenience|subscriber|customers)') or ' '.join(intro(t,1,300))
        reason='PROCEED'
    else:
        dec='reject'
        reason,rx=OV.get(ck,(default_reason(c),None))
        if reason=='UTIL':
            q=find(t,r'residential[^.]{0,160}(revenues?|sales)[^.]{0,80}\d+(\.\d+)?\s*(%|percent)|\d+(\.\d+)?\s*(%|percent)[^.]{0,120}(revenues?|sales)[^.]{0,80}residential|residential[^.]{0,60}\d+(\.\d+)?\s*(%|percent)[^.]{0,60}(revenues?|sales)|Residential\s+(water\s+)?\$?\s*[\d,]+\s+\$?[\d,]*\s*\d+(\.\d+)?\s*%')
            reason='RESID_LT70' if (q and re.search(r'(?i)revenue|Residential water',q)) else 'INDETERMINATE'
            if not q: q=find(t,r'(serve|provid|deliver|sell)[^.]{0,120}(residential|customers)[^.]{0,120}') 
        else:
            q=find(t,rx)
        if not q: q=clean(' '.join(intro(t,1,300)))
        if not q: q=clean(flat(business(t))[:250])
    rows.append(dict(cik=c['cik'],name=c['name'],sic=sic,adsh=s['adsh'],filed=s['filed'],url=url,decision=dec,reason_code=reason,evidence_quote=q))
w=csv.DictWriter(open('/home/user/wgs/customer/GROUP_A/screen.csv','w',newline='',encoding='utf-8'),fieldnames=list(rows[0].keys()))
w.writeheader(); w.writerows(rows)
import collections
print(collections.Counter((r['decision'],r['reason_code']) for r in rows))
