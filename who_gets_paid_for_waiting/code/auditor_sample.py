"""Draw 20 of the 148 listed-rights rows (seed 20261221, random.Random.sample over 0-based data-row indices) and pull redacted evidence snippets from the full EDGAR submission."""
import csv,random,json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
D="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(D+"securities_listed_rights_events.csv")))
assert len(rows)==148 and max(r["filed"] for r in rows)<="2018-12-31"
idx=sorted(random.Random(20261221).sample(range(148),20))
out=[]
for i in idx:
    r=rows[i];acc=r["accession"]
    u=f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt"
    raw=get(u)
    m=re.search(r'<ACCEPTANCE-DATETIME>(\d{14})',raw); fd=re.search(r'FILED AS OF DATE:\s*(\d{8})',raw); form=re.search(r'CONFORMED SUBMISSION TYPE:\s*(\S+)',raw)
    body=raw[raw.find("<DOCUMENT>"):]
    first=body[:body.find("</DOCUMENT>")]
    t=clean(first)
    s=dict(row=i,url=u,len=len(t),accept=m.group(1) if m else None,filed_hdr=fd.group(1) if fd else None,form_hdr=form.group(1) if form else None,csv=r,
      transf=ctx(t,r'non-?\s?transferable|\btransferab(le|ility)',120,160,5),
      listing=ctx(t,r'rights[^.]{0,200}(trade|traded|trading|listed|listing)[^.]{0,160}(New York Stock Exchange|NYSE|Nasdaq|American Stock Exchange|AMEX)',150,200,4),
      record=ctx(t,r'record date',80,140,4),
      expiry=ctx(t,r'(expir(e|es|ation date|ation time))[^.]{0,100}('+MONTHS+')',100,160,3),
      tradeper=ctx(t,r'(rights[^.]{0,120}(begin|commenc)[^.]{0,40}trad|last (business |trading )?(day|date)[^.]{0,60}(trad|expir)|when[- ]issued)',120,220,3))
    out.append(s); print(i,r["name"],s["len"],s["accept"],s["filed_hdr"],s["form_hdr"],flush=True)
json.dump(out,open(D+"auditor_sample_snippets.json","w"),indent=1)
