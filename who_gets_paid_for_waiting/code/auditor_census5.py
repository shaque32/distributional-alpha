"""All 148: other non-listing phrasings and OTC-only statements."""
import csv,re,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
done={17,30,48,75,86,105,116,122,138,139}
out=[]
pats=r"rights[^.]{0,120}(will not (trade|be traded)|not be eligible for trading)|(do|does) not (intend|expect|plan) to (list|apply)[^.]{0,80}rights|no (public |trading )?market[^.]{0,40}for the (subscription )?rights (and|,) [^.]{0,60}(not|none)|rights[^.]{0,160}(OTC Bulletin Board|over-the-counter|pink sheets|OTCBB|OTCQB|OTCQX)"
for i,r in enumerate(rows):
    if i in done: continue
    acc=r["accession"];raw=get(f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt");body=raw[raw.find("<DOCUMENT>"):];t=clean(body[:body.find("</DOCUMENT>")])
    h=[x for _,x in ctx(t,pats,100,100,3)]
    if h: out.append(dict(row=i,name=r["name"],hits=h))
json.dump(out,open(P+"auditor_census_otc.json","w"),indent=1)
for o in out: print("##",o["row"],o["name"][:30],"|",o["hits"][0][:300])
