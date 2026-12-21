"""All 148: does the CSV expiry date sit within 160 chars of an 'expir' word, and the CSV record date within 160 chars of 'record'? Non-matches go to hand review."""
import csv,re,sys,os,json,datetime as D
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
out=[]
for i,r in enumerate(rows):
    acc=r["accession"];raw=get(f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt");body=raw[raw.find("<DOCUMENT>"):];t=clean(body[:body.find("</DOCUMENT>")])
    def near(d,word):
        x=D.date.fromisoformat(d);pat=rf"{x.strftime('%B')}\s+{x.day}(?!\d)"
        return any(re.search(word,t[max(0,m.start()-160):m.end()+160],re.I) for m in re.finditer(pat,t,re.I))
    out.append(dict(row=i,name=r["name"],exp_ok=near(r["expiry"],r"expir"),rec_ok=near(r["record"],r"record")))
json.dump(out,open(P+"auditor_census_dates.json","w"),indent=1)
print("expiry not near 'expir':",[o["row"] for o in out if not o["exp_ok"]])
print("record not near 'record':",[o["row"] for o in out if not o["rec_ok"]])
