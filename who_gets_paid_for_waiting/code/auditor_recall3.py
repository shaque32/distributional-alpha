"""Redacted sentence for each unmatched announcer (SPAC unit rights skipped)."""
import sys,os,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
d=json.load(open("/mnt/project-files/patient-buyer/data/auditor_recall_announce.json"))
for y,o in d.items():
    for n,v in o["unmatched"].items():
        if re.search("Acquisition|Forum Merger",n): continue
        fd,form,fid=v[0];acc,fn=fid.split(":");cik=re.search(r"CIK (\d+)",n)[1]
        t=clean(get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-','')}/{fn}"))
        h=ctx(t,r"rights (will |are expected to )?(be )?(trade|traded|begin trading|began trading|listed)",170,170,2)
        print("##",y,n[:40],fd,form,"|"," || ".join(x for _,x in h)[:560])
