"""Recall route C (same two years): issuer announcements (8-K, 6-K, FWP, 497AD) that say rights will trade; distinct filers compared with the 148-row list."""
import sys,os,re,json,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_efts import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
Q='"rights will trade" OR "rights will be traded" OR "rights will begin trading" OR "rights are expected to trade" OR "rights began trading" OR "rights will be listed"'
out={}
for y in (2007,2017):
    allh=[]
    for f in ("8-K","6-K","FWP","497AD"):
        h,t=search(Q,f"{y}-01-01",f"{y}-12-31",forms=f,maxn=1000);print(y,f,t,len(h));allh+=h
    fil={}
    for fd,form,fid,n in sorted(allh): fil.setdefault(n,[]).append((fd,form,fid))
    have={r["cik"].zfill(10) for r in rows if r["year"] in (str(y),str(y-1),str(y+1))}
    new={n:v for n,v in fil.items() if not any(c in n for c in have)}
    print(y,"distinct filers",len(fil),"matched to list",len(fil)-len(new),"unmatched",len(new))
    out[y]=dict(filers=fil,unmatched=new)
    for n,v in new.items(): print("   ",n[:70],v[0][0],v[0][1],len(v))
json.dump(out,open(P+"auditor_recall_announce.json","w"),indent=1)
