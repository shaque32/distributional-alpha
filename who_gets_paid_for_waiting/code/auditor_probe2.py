"""Redacted snippets for any of the 148 rows: auditor_probe2.py ROW::PATTERN::n::after ..."""
import sys,os,json,re,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
rows=list(csv.DictReader(open("/mnt/project-files/patient-buyer/data/securities_listed_rights_events.csv")))
C={}
for spec in sys.argv[1:]:
    row,pat,n,w=spec.split("::");row=int(row);r=rows[row];acc=r["accession"]
    if row not in C:
        raw=get(f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt");body=raw[raw.find("<DOCUMENT>"):];C[row]=clean(body[:body.find("</DOCUMENT>")])
    t=C[row];print(f"--- row {row} {r['name'][:30]} rec {r['record']} exp {r['expiry']}")
    for pos,x in ctx(t,pat,100,int(w),int(n)): print(f"  @{pos*100//len(t)}% {x}")
