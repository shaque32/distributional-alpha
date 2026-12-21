"""Second screen of all 148: counts of positive vs negative transferability statements; redacted negative snippets for rows with any."""
import csv,json,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
out=[]
NEG=r"non-?\s?transferab|not (be )?(freely )?transferable|not transfer (the|your|their|these) rights|may not (sell|transfer|be sold|be transferred)|cannot (be )?(sold|transferred|sell|transfer)"
POS=r"(?<!not )(?<!non-)(?<!non )(?<!non- )(?<!non)\btransferable\b(?! only)|rights (will|may) (be )?(trade|traded|sold)|admitted for trading|listed for trading|list the (subscription )?rights"
for i,r in enumerate(rows):
    acc=r["accession"];u=f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt"
    raw=get(u);body=raw[raw.find("<DOCUMENT>"):];t=clean(body[:body.find("</DOCUMENT>")])
    neg=[x for _,x in ctx(t,NEG,110,90,40)]
    rn=[x for x in neg if re.search("right",x,re.I)]
    out.append(dict(row=i,name=r["name"],year=r["year"],pos=len(re.findall(POS,t,re.I)),neg=len(rn),negs=rn[:6]))
json.dump(out,open(P+"auditor_census_transfer.json","w"),indent=1)
for o in out:
    if o["neg"]: print(o["row"],o["year"],o["name"][:34],"pos",o["pos"],"neg",o["neg"])
print("zero positive:",[o["row"] for o in out if o["pos"]==0])
