"""All 148: rows lacking a strict 'rights ... trade/list ... US exchange' sentence (either word order) go to hand review."""
import csv,re,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
EX=r"(NYSE|New York Stock Exchange|Nasdaq|American Stock Exchange|AMEX)"
pats=[r"\brights\b(?:(?!\bshares\b|\bstock\b|\bnot\b)[^.]){0,110}\b(trade|traded|listed|listing|quoted|admitted)\b(?:(?!\bnot\b)[^.]){0,110}"+EX,
      r"\b(trade|trading|listed|listing|list|admit|admitted)\b[^.]{0,30}\b(the )?(subscription |ADS )?rights\b[^.]{0,110}"+EX]
out=[]
for i,r in enumerate(rows):
    acc=r["accession"];raw=get(f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt");body=raw[raw.find("<DOCUMENT>"):];t=clean(body[:body.find("</DOCUMENT>")])
    if not any(re.search(p,t,re.I) for p in pats): out.append(i)
json.dump(out,open(P+"auditor_census_nostrict.json","w"))
print(out)
