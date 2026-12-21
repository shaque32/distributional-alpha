"""All 148: is this an offering of subscription rights at all? counts of core phrases."""
import csv,re,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from auditor_common import *
P="/mnt/project-files/patient-buyer/data/"
rows=list(csv.DictReader(open(P+"securities_listed_rights_events.csv")))
out=[]
for i,r in enumerate(rows):
    acc=r["accession"];raw=get(f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{acc.replace('-','')}/{acc}.txt");body=raw[raw.find("<DOCUMENT>"):];t=clean(body[:body.find("</DOCUMENT>")])
    head=t[:4000]
    n=len(re.findall(r"rights offer|subscription rights?|\boffer of rights|\brights to (subscribe|purchase)|ADS rights",t,re.I))
    h=len(re.findall(r"rights offer|subscription rights?|\brights to (subscribe|purchase)|ADS rights|transferable rights",head,re.I))
    a=len(re.findall(r"ADS rights|ADR rights",t,re.I))
    out.append(dict(row=i,name=r["name"],core=n,cover=h,ads=a,merger=len(re.findall(r"\bmerger\b",head,re.I))))
json.dump(out,open(P+"auditor_census_core.json","w"),indent=1)
print("core<15 or nothing on cover:",[(o["row"],o["core"],o["cover"],o["merger"]) for o in out if o["core"]<15 or o["cover"]==0])
print("ADS rows:",[(o["row"],o["ads"]) for o in out if o["ads"]>3])
